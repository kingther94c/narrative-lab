// S4-E007's 118 KB judge in plain JavaScript: no library, no network. Weights and characters come from `s4_e007_export.py`.
//
//   const judge = load(JSON.parse(text))       // text: judge48.json
//   judge('say', '下周五黄金比今天高')            // { obj, dir, settle }: the chance of "yes" for each rule, or null if the text is too long or empty
//   judge('change', '核心CPI环比超过0.4%')        // { change }

const sig = (x) => 1 / (1 + Math.exp(-x));
export const norm = (t) => t.trim().replace(/\s+/g, ' ');            // as in training, and nothing more

export function load(m) {
  const d = m.width, w = {};
  for (const [name, { shape, scale, data }] of Object.entries(m.weights)) {
    const raw = atob(data), rows = shape.length > 1 ? shape[0] : 1, cols = raw.length / rows, a = new Float32Array(raw.length);
    for (let i = 0; i < a.length; i++) a[i] = ((raw.charCodeAt(i) << 24) >> 24) * scale[Math.floor(i / cols)];
    w[name] = a;
  }
  const id = new Map(m.chars.map((c, i) => [c, i + 4]));

  function pass(ids, tag) {
    const wi = w['body.weight_ih_l0' + tag], wh = w['body.weight_hh_l0' + tag], bi = w['body.bias_ih_l0' + tag], bh = w['body.bias_hh_l0' + tag];
    const out = new Array(ids.length);
    let h = new Float64Array(d);
    for (let s = 0; s < ids.length; s++) {
      const t = tag ? ids.length - 1 - s : s, e = ids[t] * d, x = new Float64Array(3 * d), y = new Float64Array(3 * d), n = new Float64Array(d);
      for (let r = 0; r < 3 * d; r++) {
        let a = bi[r], b = bh[r];
        for (let c = 0; c < d; c++) { a += wi[r * d + c] * w['emb.weight'][e + c]; b += wh[r * d + c] * h[c]; }
        x[r] = a; y[r] = b;
      }
      for (let c = 0; c < d; c++) {                       // reset gate, update gate, new content
        const r = sig(x[c] + y[c]), z = sig(x[d + c] + y[d + c]);
        n[c] = (1 - z) * Math.tanh(x[2 * d + c] + r * y[2 * d + c]) + z * h[c];
      }
      out[t] = h = n;
    }
    return out;
  }

  return (field, text) => {
    const cs = [...norm(text)];
    if (!cs.length || cs.length > m.maxlen) return null;
    const ids = [field === 'say' ? 1 : 2, ...cs.map((c) => id.get(c) ?? 3)];
    const f = pass(ids, ''), b = pass(ids, '_reverse'), top = new Float64Array(2 * d).fill(-Infinity);
    for (let t = 0; t < ids.length; t++) for (let c = 0; c < d; c++) { top[c] = Math.max(top[c], f[t][c]); top[d + c] = Math.max(top[d + c], b[t][c]); }
    const p = {};
    m.rules.forEach((q, k) => {
      if ((q === 'change') !== (field === 'change')) return;
      let s = w['head.bias'][k];
      for (let c = 0; c < 2 * d; c++) s += w['head.weight'][k * 2 * d + c] * top[c];
      p[q] = sig(s);
    });
    return p;
  };
}
