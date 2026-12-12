"""MST translator, student model: a character-level Transformer encoder-decoder (pre-norm, tied embeddings). No language tag in the input."""
import math, torch, torch.nn as nn, torch.nn.functional as F
PAD, BOS, EOS, UNK = 0, 1, 2, 3
class Net(nn.Module):
    def __init__(s, vocab, d=384, layers=6, heads=6, maxpos=320, drop=0.1):
        super().__init__(); s.V, s.d = vocab, d; s.emb = nn.Embedding(vocab, d, padding_idx=PAD); s.pos = nn.Embedding(maxpos, d)
        el = nn.TransformerEncoderLayer(d, heads, 4 * d, drop, batch_first=True, norm_first=True); dl = nn.TransformerDecoderLayer(d, heads, 4 * d, drop, batch_first=True, norm_first=True)
        s.enc = nn.TransformerEncoder(el, layers, norm=nn.LayerNorm(d), enable_nested_tensor=False); s.dec = nn.TransformerDecoder(dl, layers, norm=nn.LayerNorm(d))
        nn.init.normal_(s.emb.weight, 0, d ** -0.5); nn.init.normal_(s.pos.weight, 0, d ** -0.5)
        with torch.no_grad(): s.emb.weight[PAD].zero_()
    def embed(s, x): return s.emb(x) * math.sqrt(s.d) + s.pos(torch.arange(x.shape[1], device=x.device))[None]
    def encode(s, src): return s.enc(s.embed(src), src_key_padding_mask=(src == PAD))
    def decode(s, mem, src, tin):
        n = tin.shape[1]; cm = torch.triu(torch.ones(n, n, dtype=torch.bool, device=tin.device), 1)
        h = s.dec(s.embed(tin), mem, tgt_mask=cm, tgt_key_padding_mask=(tin == PAD), memory_key_padding_mask=(src == PAD))
        return h @ s.emb.weight.t()
    def forward(s, src, tgt):
        tin, tout = tgt[:, :-1], tgt[:, 1:]; lg = s.decode(s.encode(src), src, tin)
        loss = F.cross_entropy(lg.reshape(-1, s.V).float(), tout.reshape(-1), ignore_index=PAD, label_smoothing=0.1, reduction='sum')
        return loss.unsqueeze(0), (tout != PAD).sum().unsqueeze(0)
import re as _re
_APOS = _re.compile("(?<=[oOgG])['’‘`ʼ]")
def normalise(text):
    """Input clean-up shared by every way of running the model: Uzbek oʻ and gʻ typed with a plain apostrophe are written with U+02BB, as in the training text."""
    return _APOS.sub('ʻ', text)
def ids(text, stoi, maxlen=256): return [stoi.get(ch, UNK) for ch in normalise(text)[:maxlen]]
def batch(seqs, bos_eos=False):
    n = max(len(x) for x in seqs) + (2 if bos_eos else 0); out = torch.zeros((len(seqs), n), dtype=torch.long)
    for i, x in enumerate(seqs):
        x = torch.as_tensor(x, dtype=torch.long)
        if bos_eos: out[i, 0] = BOS; out[i, 1:len(x) + 1] = x; out[i, len(x) + 1] = EOS
        else: out[i, :len(x)] = x
    return out
@torch.no_grad()
def translate(model, texts, stoi, itos, dev='cpu', bs=96, maxlen=256):
    """Greedy decoding. texts: list of sentences in any Turkic language and script -> list of MST sentences."""
    model.eval(); res = [''] * len(texts); order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    for k in range(0, len(order), bs):
        ix = order[k:k + bs]; src = batch([ids(texts[i], stoi, maxlen) or [UNK] for i in ix]).to(dev); mem = model.encode(src)
        out = torch.full((len(ix), 1), BOS, device=dev); done = torch.zeros(len(ix), dtype=torch.bool, device=dev)
        for _ in range(min(int(src.shape[1] * 1.4) + 12, model.pos.num_embeddings - 2)):
            with torch.autocast(dev if dev != 'cpu' else 'cpu', enabled=(dev != 'cpu')): nxt = model.decode(mem, src, out)[:, -1].argmax(-1)
            nxt = torch.where(done, torch.full_like(nxt, PAD), nxt); out = torch.cat([out, nxt[:, None]], 1); done |= (nxt == EOS)
            if done.all(): break
        for j, i in enumerate(ix): res[i] = ''.join(itos[t] for t in out[j, 1:].tolist() if t > UNK)
    return res
def load(path, dev='cpu'):
    """path: folder with mst_student.pt and config.json -> (model, stoi, itos)"""
    import json, os
    cfg = json.load(open(os.path.join(path, 'config.json'), encoding='utf-8')); itos = ['', '', '', ''] + cfg['chars']; stoi = {c: i for i, c in enumerate(itos) if i > UNK}
    m = Net(len(itos), cfg['d'], cfg['layers'], cfg['heads'], cfg['maxpos']); m.load_state_dict({k: v.float() for k, v in torch.load(os.path.join(path, 'mst_student.pt'), map_location='cpu').items()}); return m.to(dev).eval(), stoi, itos
