#!/usr/bin/env python3
"""Export the student model for the browser translator.

  python export_onnx.py --model DIR            DIR holds mst_student.pt and config.json; writes encoder.onnx and decoder.onnx into DIR
  python export_onnx.py --model DIR --int8     also writes 8-bit versions (encoder.int8.onnx, decoder.int8.onnx), four times smaller

encoder.onnx   src (1,S) character ids                    -> ck, cv (L,1,H,S,dh): keys and values of the encoded sentence for every decoder layer
decoder.onnx   tok (1,1), pos (1), ck, cv, sk, sv (L,1,H,T,dh: keys and values of the characters written so far)
               -> logits (1,V) for the next character, nk, nv (L,1,H,T+1,dh)
The decoder is called once per output character and reuses what it computed before, so the cost of a step does not grow with the
length of the sentence. The script checks that this decoding gives exactly the same text as model.translate()."""
import argparse, json, math, os, sys, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import load, translate, ids, BOS, EOS, UNK
def qkv(a):
    d = a.embed_dim; W, b = a.in_proj_weight, a.in_proj_bias; return (W[:d], b[:d]), (W[d:2 * d], b[d:2 * d]), (W[2 * d:], b[2 * d:])
class Base(nn.Module):
    def __init__(s, m): super().__init__(); s.m = m; s.H = m.enc.layers[0].self_attn.num_heads; s.dh = m.d // s.H
    def heads(s, x): return x.view(1, -1, s.H, s.dh).transpose(1, 2)                                   # (1,T,d) -> (1,H,T,dh)
    def attn(s, a, q, k, v):
        q = s.heads(F.linear(q, *qkv(a)[0])); w = torch.softmax(q @ k.transpose(-1, -2) / math.sqrt(s.dh), -1)
        return a.out_proj((w @ v).transpose(1, 2).reshape(1, -1, s.m.d))
class Enc(Base):
    def forward(s, src):
        m = s.m; x = m.emb(src) * math.sqrt(m.d) + m.pos(torch.arange(src.shape[1]))[None]
        for l in m.enc.layers:
            h = l.norm1(x); x = x + s.attn(l.self_attn, h, s.heads(F.linear(h, *qkv(l.self_attn)[1])), s.heads(F.linear(h, *qkv(l.self_attn)[2])))
            x = x + l.linear2(F.relu(l.linear1(l.norm2(x))))
        mem = m.enc.norm(x)
        return (torch.stack([s.heads(F.linear(mem, *qkv(l.multihead_attn)[1])) for l in m.dec.layers]), torch.stack([s.heads(F.linear(mem, *qkv(l.multihead_attn)[2])) for l in m.dec.layers]))
class Dec(Base):
    def forward(s, tok, pos, ck, cv, sk, sv):
        m = s.m; x = m.emb(tok) * math.sqrt(m.d) + m.pos(pos)[None]; nk, nv = [], []
        for i, l in enumerate(m.dec.layers):
            h = l.norm1(x); k = torch.cat([sk[i], s.heads(F.linear(h, *qkv(l.self_attn)[1]))], 2); v = torch.cat([sv[i], s.heads(F.linear(h, *qkv(l.self_attn)[2]))], 2); nk.append(k); nv.append(v)
            x = x + s.attn(l.self_attn, h, k, v); x = x + s.attn(l.multihead_attn, l.norm2(x), ck[i], cv[i]); x = x + l.linear2(F.relu(l.linear1(l.norm3(x))))
        return m.dec.norm(x)[:, -1] @ m.emb.weight.t(), torch.stack(nk), torch.stack(nv)
def decode(enc, dec, text, stoi, itos, cfg, L, H, dh):
    """Greedy decoding with ONNX Runtime sessions; the browser page does the same in JavaScript."""
    x = np.array([ids(text, stoi, cfg['max_len']) or [UNK]], dtype=np.int64); ck, cv = enc.run(None, {'src': x})
    sk = np.zeros((L, 1, H, 0, dh), np.float32); sv = sk.copy(); tok = BOS; out = []
    for t in range(min(int(x.shape[1] * 1.4) + 12, cfg['maxpos'] - 2)):
        lg, sk, sv = dec.run(None, {'tok': np.array([[tok]], np.int64), 'pos': np.array([t], np.int64), 'ck': ck, 'cv': cv, 'sk': sk, 'sv': sv}); tok = int(lg[0].argmax())
        if tok == EOS: break
        if tok > UNK: out.append(itos[tok])
    return ''.join(out)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--model', required=True); ap.add_argument('--int8', action='store_true'); a = ap.parse_args()
    import onnxruntime as ort
    m, stoi, itos = load(a.model); cfg = json.load(open(os.path.join(a.model, 'config.json'), encoding='utf-8')); L = cfg['layers']; H = cfg['heads']; dh = cfg['d'] // H; P = lambda n: os.path.join(a.model, n)
    src = torch.randint(4, len(itos), (1, 9)); E, D = Enc(m).eval(), Dec(m).eval(); ck, cv = E(src); z = torch.zeros(L, 1, H, 2, dh)
    kw = dict(opset_version=17, dynamo=False)
    torch.onnx.export(E, (src,), P('encoder.onnx'), input_names=['src'], output_names=['ck', 'cv'], dynamic_axes={'src': {1: 'S'}, 'ck': {3: 'S'}, 'cv': {3: 'S'}}, **kw)
    torch.onnx.export(D, (torch.tensor([[BOS]]), torch.tensor([0]), ck, cv, z, z), P('decoder.onnx'), input_names=['tok', 'pos', 'ck', 'cv', 'sk', 'sv'], output_names=['logits', 'nk', 'nv'],
                      dynamic_axes={'ck': {3: 'S'}, 'cv': {3: 'S'}, 'sk': {3: 'T'}, 'sv': {3: 'T'}, 'nk': {3: 'T1'}, 'nv': {3: 'T1'}}, **kw)
    names = [('encoder.onnx', 'decoder.onnx')]
    if a.int8:
        from onnxruntime.quantization import quantize_dynamic, QuantType
        for n in ('encoder', 'decoder'): quantize_dynamic(P(n + '.onnx'), P(n + '.int8.onnx'), weight_type=QuantType.QInt8, per_channel=True)      # signed, per channel: closer to the full model than unsigned (66 against 64 of 70 sentences identical for student v1)
        names.append(('encoder.int8.onnx', 'decoder.int8.onnx'))
    tests = ["Kitob — bilim bulog'i.", 'Bugün hava çok güzel, dışarı çıkalım mı?', 'Мен бүгін кітапханаға бардым.', 'Бүгүн аба ырайы абдан жакшы.', 'بۈگۈن ھاۋا بەك ياخشى.', 'Син кайда яшисең?', 'Salam, necəsən?']
    f = os.path.join(a.model, 'samples.txt')
    if os.path.exists(f): tests += [l[6:].strip() for l in open(f, encoding='utf-8') if l.startswith('SRC ')][:60]
    ref = [translate(m, [t], stoi, itos)[0] for t in tests]; so = ort.SessionOptions(); so.intra_op_num_threads = 1
    xs = torch.randint(4, len(itos), (1, 23)); ys = torch.cat([torch.tensor([[BOS]]), torch.randint(4, len(itos), (1, 15))], 1)       # numerical check with a forced output
    with torch.no_grad(): want = m.decode(m.encode(xs), xs, ys)[0].numpy()
    for en, dn in names:
        enc = ort.InferenceSession(P(en), so, providers=['CPUExecutionProvider']); dec = ort.InferenceSession(P(dn), so, providers=['CPUExecutionProvider']); t0 = time.time()
        ck_, cv_ = enc.run(None, {'src': xs.numpy()}); sk = np.zeros((L, 1, H, 0, dh), np.float32); sv = sk.copy(); err = 0.0
        for t in range(ys.shape[1]):
            lg, sk, sv = dec.run(None, {'tok': ys[:, t:t + 1].numpy(), 'pos': np.array([t], np.int64), 'ck': ck_, 'cv': cv_, 'sk': sk, 'sv': sv}); err = max(err, float(np.abs(lg[0] - want[t]).max()))
        print(f'{en}: largest difference from PyTorch logits {err:.5f}', flush=True); t0 = time.time()
        out = [decode(enc, dec, t, stoi, itos, cfg, L, H, dh) for t in tests]; dt = time.time() - t0; same = sum(o == r for o, r in zip(out, ref)); nch = sum(len(o) for o in out)
        print(f'{en}+{dn}: {(os.path.getsize(P(en)) + os.path.getsize(P(dn))) / 1e6:.1f} MB | same output as PyTorch {same}/{len(tests)} | {1000 * dt / max(nch, 1):.1f} ms per character, one thread', flush=True)
        for t, o, r in list(zip(tests, out, ref))[:3]: print('   ', t[:50], '->', o[:60], '' if o == r else '| PyTorch: ' + r[:60])
