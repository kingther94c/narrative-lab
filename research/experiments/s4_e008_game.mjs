// S4-E008, the game side: made-up characters, fights, features, and three ways to look for a better set-up.
//
//   node s4_e008_game.mjs bundle <snapshot of the game>     one file with the game's own rules, kept on the drive
//   node s4_e008_game.mjs fights <out> <seed> <groups> [model.json]   training fights; with a model, half the set-ups are ones it likes
//   node s4_e008_game.mjs cases <who> <out> <seed> <n>      who: saves:<name,name> or made; opponents the character loses to
//   node s4_e008_game.mjs search <cases> <out> <method> [model.json] [key=value ...]   method: game, cut, model, blind
//   node s4_e008_game.mjs truth <cases> <out> <results ...>     every set-up found is fought again with new seeds
//
// The game is read-only: nothing here writes to it or to a player's saves.
import { appendFileSync, closeSync, existsSync, mkdirSync, openSync, readFileSync, readdirSync, writeFileSync, writeSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';

export const OUT = '/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab/s4/e008';
const SNAP = `${OUT}/saves.json`, LIB = `${OUT}/game.mjs`;
const [cmd, ...arg] = process.argv.slice(2);
globalThis.localStorage ??= { getItem: () => null, setItem() {}, removeItem() {} };
globalThis.window ??= globalThis;

if (cmd === 'bundle') {
  const root = arg[0], { build } = await import(pathToFileURL(`${root}/node_modules/vite/dist/node/index.js`).href), names = { L: 'logic', D: 'data', V: 'advise', G: 'guide', J: 'lunjian', B: 'combat', BS: 'baishan', JJ: 'juejing', R: 'run' };
  writeFileSync(`${root}/_entry.ts`, Object.entries(names).map(([k, f]) => `export * as ${k} from './src/worlds/youyou/${f}';`).join('\n') + `\nexport { mulberry32 } from './src/core/rng';\n`);
  await build({ root, configFile: false, logLevel: 'error', ssr: { noExternal: true }, build: { ssr: `${root}/_entry.ts`, outDir: `${root}/_out`, minify: false, rollupOptions: { output: { entryFileNames: 'game.mjs', codeSplitting: false } } } });
  mkdirSync(OUT, { recursive: true });
  writeFileSync(LIB, readFileSync(`${root}/_out/game.mjs`));
  const dig = (x, n = 0) => (!x || typeof x !== 'object' || n > 6 ? null : x.ruleset && x.combo ? x : Object.values(x).reduce((r, v) => r ?? dig(v, n + 1), null));
  const all = Object.fromEntries(readdirSync(`${root}/dev/playtest/saves`).map((f) => [decodeURIComponent(f).replace('.json', ''), dig(JSON.parse(readFileSync(`${root}/dev/playtest/saves/${f}`, 'utf8')))]).filter(([, s]) => s && s.combo.length === 4 && (s.lv ?? 0) >= 25));
  writeFileSync(SNAP, JSON.stringify({ saves: all, old: JSON.parse(readFileSync(`${root}/dev/gapcase.json`, 'utf8')) }));
  console.log('bundle', createHash('sha256').update(readFileSync(LIB)).digest('hex'), 'saves', Object.keys(all).join());
  process.exit(0);
}

const { L, D, V, G, J, B, BS, JJ, R, mulberry32 } = await import(pathToFileURL(LIB).href);
// BALANCE=1: two schools' skills are made a third stronger and a quarter weaker, as a balance patch would, to see how an old model copes
if (process.env.BALANCE) for (const k of D.XI_SKILLS) { const x = { kuai: 4 / 3, yi: 0.75 }[k.school]; if (x && k.mult) k.mult *= x; }
const seeded = (n) => void (Math.random = mulberry32(n >>> 0));
const U = (a = 1, b) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a)), I = (a, b) => Math.floor(U(a, b + 1)), P = (a) => a[Math.floor(Math.random() * a.length)];
const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), avg = (a) => a.reduce((x, y) => x + y, 0) / (a.length || 1);
const shuffle = (a) => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const k = I(0, i); [b[i], b[k]] = [b[k], b[i]]; } return b; };
const isTop = (id) => !!D.SKILL[id] && D.isTop(D.SKILL[id]);
const TOPS = D.XI_SKILLS.filter((k) => D.isTop(k) && !k.passive).map((k) => k.id), REST = D.XI_SKILLS.filter((k) => !D.isTop(k) && !k.pin && !k.passive).map((k) => k.id);

// =============================== characters and opponents ===============================

const clean = (s0) => { const s = structuredClone(s0); for (const k of ['lz', 'swapTip', 'swapLog', 'tipSeen', 'lent']) delete s[k]; L.fixNewSave(s); J.wjEnsure(s); G.tipInit(s); return s; };
/** A made-up character: level, progress, one favoured school. None of the saved characters is used. */
export function made() {
  const s = R.youyouRun.genStart(0.5, 3, undefined, 0, 'short', { mode: 'new' }).state, p = U(), lv = U() < 0.55 ? 60 : I(25, 59), home = P(D.SCHOOL_IDS);
  Object.assign(s, { lv, coin: 1e9, stone: 1e9, trips: 30, bossWon: true, stay: true, boss: P(D.BOSSES).id });
  for (const a of ['wx', 'xue']) s.attrs[a] = I(8, 250);
  const own = new Set(shuffle([...TOPS, ...TOPS.filter((id) => D.SKILL[id].school === home), ...TOPS.filter((id) => D.SKILL[id].school === home)]).slice(0, Math.round(4 + U(0.15, 1) * (8 + 70 * p))));
  const set = U() < 0.55 ? L.xiFoeSet(home, 4) : null;
  for (const id of set?.skills ?? []) own.add(id);
  const pool = [...own], mine = pool.filter((id) => D.SKILL[id].school === home);
  let combo = set && set.skills.length === 4 ? [...set.skills] : [];
  for (const id of shuffle(mine)) if (combo.length < 4 && !combo.includes(id) && U() < 0.7) combo.push(id);
  for (const id of shuffle(pool)) if (combo.length < 4 && !combo.includes(id)) combo.push(id);
  if (set && U() < 0.3) combo[I(0, 3)] = P(pool.filter((id) => !combo.includes(id)) ?? pool) ?? combo[0];
  if (U() < 0.3) combo = shuffle(combo);
  s.skills = [...new Set([...combo, ...pool, ...shuffle(REST).slice(0, I(0, 20))])], s.combo = combo;
  s.jie = Object.fromEntries(s.skills.map((id) => [id, clamp(Math.round(1 + 5 * p + U(-2.2, 1.6) + (combo.includes(id) ? 0.8 : 0)), 1, 6)]));
  s.seqOn = false, delete s.seq, delete s.seqFirst;
  if (set?.seq && U() < 0.6) { const q = set.seq.map((i) => set.skills[i]).filter((id) => combo.includes(id)); if (combo.every((id) => q.includes(id) || D.SKILL[id].passive)) (s.seq = q), (s.seqOn = true); }
  s.slv = combo.map(() => Math.max(1, lv - (U() < 0.5 ? 0 : I(0, 8))));
  const ids = shuffle(D.SHEN_IDS).slice(0, clamp(Math.round(1 + U(0.5, 1.1) * 7 * p), 1, 7));
  s.weapons = ids.map((id, i) => {
    const w = L.newShenqi(id), K = D.SHENQI[id].kf;
    Object.assign(w, { id: `m${i}`, lv: Math.max(1, lv - (i ? I(0, 30) : U() < 0.5 ? 0 : I(0, 8))), forge: clamp(Math.round(30 * p * U(i ? 0 : 0.6, 1.3)), 0, 30), kfLv: lv >= 30 ? clamp(Math.round(1 + 4 * p * U(i ? 0 : 0.5, 1.4)), 1, 5) : 1 });
    w.kfOwn = [...new Set([K[0], ...K.filter(() => U() < 0.4)])], w.kf = P(w.kfOwn);
    return w;
  });
  for (let i = 0; i < ids.length; i++) { s.weapon = i; for (let h = 0; h < L.clHoles(s); h++) if (U() < (i ? 0.3 + 0.5 * p : 0.85)) L.quenchCl(s, h); }
  s.weapon = 0;
  const full = [0, 1, 2, 3].map(() => clamp(Math.round(3 * p + U(-0.5, 1.5)), 0, 3)), on = full.every((x) => x === 3);
  s.jm = D.JM_POINTS.map((_, i) => ({ o: I(0, 1), lv: i < 4 ? full[i] : on ? I(0, 3) : 0 })), s.yuanqi = I(0, 200);
  s.jds = lv >= L.UNLOCK_LV.jd ? Array.from({ length: I(0, Math.round(90 * p)) }, () => L.newJianshi(clamp(Math.round(1 + 4 * p + U(-1.6, 1.2)), 1, 5))) : [];
  const fav = I(0, 5);
  s.jdOn = [0, 1, 2, 3, 4, 5].map((q) => s.jds.filter((x) => x.p === q).sort((a, b) => b.q + (b.t === fav ? 1.5 : 0) - a.q - (a.t === fav ? 1.5 : 0))[0]?.id).filter(Boolean);
  s.parries = [...new Set(['tiebu', ...Object.keys(L.XI_PARRY ?? PARRY).filter(() => U() < 0.5)])], s.parry = P(s.parries);
  Object.assign(s, { coin: Math.round(10 ** U(2.5, 6)), stone: I(0, 3000), lifeng: I(0, 60) * (U() < 0.5 ? 1 : 0), mojian: I(0, 3000) * (U() < 0.5 ? 1 : 0), pages: Object.fromEntries([...D.SCHOOL_IDS, 'jh'].map((k) => [k, Math.round(400 * p * U() ** 2)])) });
  return clean(s);
}
const PARRY = Object.fromEntries(['tiebu', 'jinzhong', 'taiji', 'anming'].map((x) => [x, 1]));
/** Every opponent outside the ladder, by key and place; the character is allowed to meet all of them. */
const MOUNTS = [...BS.BS_SECTS.flatMap((S) => S.men.map((_, i) => [S.id, i])), ...BS.BS_SECTS.flatMap((S) => JJ.TIERS.flatMap((t) => [0, 1, 2].map((i) => [`${S.id}.${t}`, i]))), ...D.BOSSES.map((b) => [b.id, 0])];
const open = (s) => { s.bs = { ...Object.fromEntries(MOUNTS.map(([k]) => [k, k.includes('.') ? 3 : 5])), ...s.bs }; for (const [k] of MOUNTS) s.bs[k] = Math.max(s.bs[k] ?? 0, k.includes('.') ? 2 : D.BOSSES.some((b) => b.id === k) ? 1 : 4); return s; };
/** An opponent as plain data, so that a case can be written down, and as the game's own object. */
const foeOf = (s, f) => (f.wj ? { foe: V.wjKey({ ...s, lj: f.wj }), name: '问剑', mk: (c, seed) => G.wjBattle({ ...c, lj: f.wj }, seed) } : G.mountFoe(s, f.id, f.i));
let FIGHTS = 0;
const marginOf = (b) => (b.winner === 0 ? Math.max(0, b.f[0].hp) / b.f[0].maxHp : b.f[1].hp > 0 ? -(b.f[1].hp + Math.max(0, b.f[1].shield)) / b.f[1].maxHp : 0);
const fight = (F, c, i) => (FIGHTS++, marginOf(B.runOut(F.mk(c, V.seedOf(F.foe, i)))));
/** Ladder round near the character's limit. */
function wall(s) {
  let lo = 1, hi = 90;
  while (hi - lo > 2) { const r = (lo + hi) >> 1, wj = { ...s.lj, round: r, over: false, foe: J.rollFoe(r, true, null, Math.random) }, F = foeOf(s, { wj }); if (fight(F, s, I(0, 999)) > 0) lo = r; else hi = r; }
  return lo;
}
function meet(s, w, lo, hi) {
  if (U() < 0.55) { const r = clamp(w + I(lo, hi), 1, 95); return { wj: { ...s.lj, round: r, over: false, foe: J.rollFoe(r, true, null, Math.random) } }; }
  const [id, i] = P(MOUNTS);
  return { id, i };
}

// =============================== features ===============================

const ATT = Object.keys(D.ATTR), SK = [...new Set([...D.XI_SKILLS.map((k) => k.id)])], KF = Object.keys(D.KAIFENG), EL = Object.keys(D.ELEMS), TY = Object.keys(D.WTYPES), TR = Object.keys(D.TRAITS), PA = [...Object.keys(PARRY)], SC = D.SCHOOL_IDS, MC = Object.keys(J.MECHS), MT = MOUNTS.map(([k, i]) => `${k}:${i}`);
const at = new Map();
const ix = (k) => { let v = at.get(k); if (v === undefined) at.set(k, (v = at.size)); return v; };
for (const side of ['a', 'b']) {
  for (const k of ['hp', 'atk', 'def', 'ref', 'ding', 'dingHurt', 'hitK', 'limit', 'wx', 'xue', 'lvl', 'fin', 'forge', 'weight', 'xw', 'kfLv', 'seq', 'ex', 'boss', 'up', 'down', 'nei', 'top']) ix(`${side}.${k}`);
  for (const [p, l] of [['at', ATT], ['sk', SK], ['kf', KF], ['el', EL], ['ty', TY], ['tr', TR], ['pa', PA], ['main', SC], ['mc', MC], ['n', SC], ['sect', SC], ['s0', SK], ['s1', SK], ['s2', SK], ['s3', SK]]) for (const x of l) ix(`${side}.${p}.${x}`);
  for (let i = 0; i < 6; i++) ix(`${side}.two${i}`), ix(`${side}.four${i}`);
  for (let i = 1; i <= 16; i++) ix(`${side}.jm${i}`);
  for (let i = 0; i < 4; i++) ix(`${side}.q${i}`), ix(`${side}.w${i}`), ix(`${side}.f${i}`);
}
for (const x of MT) ix(`m.${x}`);
for (const k of ['ab', 'aH', 'ba', 'bH', 'beat', 'lose', 'hp']) ix(`j.${k}`);
export const WIDTH = at.size;
/** One side of a fight as [place, value, ...]. */
function side(f, S) {
  const o = [], put = (k, v) => { const i = at.get(`${S}.${k}`); if (i !== undefined && v) o.push(i, v); };
  put('hp', Math.log(f.maxHp / 2e4)), put('atk', Math.log(f.atk / 2500)), put('def', Math.log((f.def ?? 1000) / 1000)), put('ref', Math.log((f.ref ?? 2000) / 2000)), put('ding', f.maxDing / 1000), put('dingHurt', (f.dingHurt ?? 1) - 1), put('hitK', f.hitK ?? 1);
  put('limit', (f.limit ?? 30) / 100), put('wx', (f.wx ?? 0) / 30), put('xue', (f.xue ?? 0) / 30), put('lvl', (f.lvl ?? 60) / 60), put('fin', (f.fin ?? 0) / 10), put('up', f.jue ? f.jue.up : 0), put('down', f.jue ? f.jue.down : 0), put('nei', f.jue?.nei === undefined ? 0 : f.jue.nei ? 1 : -1);
  if (f.jue?.sect) put(`sect.${f.jue.sect}`, 1);
  for (const k in f.at ?? {}) put(`at.${k}`, f.at[k] * 3);
  const w = f.weapon ?? {};
  put('forge', (w.forge ?? 0) / 30), put('weight', (w.weight ?? 0) / 5), put('xw', (w.xw ?? 0) / 15), put('kfLv', (w.kfLv ?? 0) / 5), put(`el.${w.elem}`, 1), put(`ty.${w.type}`, 1), put(`tr.${w.trait}`, 1);
  if (w.kf) put(`kf.${w.kf}`, 0.5 + (w.kfLv ?? 1) / 10);
  const n = {};
  f.skills.forEach((id, i) => { const j = (f.jie?.[id] ?? 1) / 6; put(`sk.${id}`, 0.4 + 0.6 * j), put(`s${i}.${id}`, 1), put(`w${i}`, f.lvl && f.wlv ? f.wlv[id] / f.lvl - 1 : 0); const k = D.SKILL[id]?.school; if (k) n[k] = (n[k] ?? 0) + 1; if (isTop(id)) n.top = (n.top ?? 0) + 1; });
  for (const k in n) put(k === 'top' ? 'top' : `n.${k}`, n[k] / 4);
  put(`pa.${f.parry}`, 1), put(`main.${f.main}`, 1);
  for (const m of [...(f.mechs ?? []), f.boss].filter(Boolean)) put(`mc.${m}`, 1);
  if (f.boss) put('boss', 1);
  for (const k in f.jm ?? {}) put(`jm${k}`, f.jm[k] / 3);
  for (const x of f.jd?.two ?? []) put(`two${x.t}`, x.q / 5);
  if (f.jd?.four) put(`four${f.jd.four.t}`, f.jd.four.q / 5), put('ex', f.jd.four.ex ? 1 : 0);
  if (f.seq) { put('seq', 1); for (const i of f.seq) put(`q${i}`, 1 / f.seq.length); }
  if (f.first !== undefined) put(`f${f.first}`, 1);
  return o;
}
/** The opponent, averaged over a few of the ways it can turn up. */
function foeSide(l, key) {
  const m = new Map(), n = l.length;
  for (const f of l) { const o = side(f, 'b'); for (let i = 0; i < o.length; i += 2) m.set(o[i], (m.get(o[i]) ?? 0) + o[i + 1] / n); }
  const k = at.get(`m.${key}`);
  if (k !== undefined) m.set(k, 1);
  return [...m].flat();
}
const sum = (l) => ({ atk: avg(l.map((f) => Math.log(f.atk))), hp: avg(l.map((f) => Math.log(f.maxHp))), def: avg(l.map((f) => Math.log(f.def ?? 1000))), el: l.map((f) => f.weapon?.elem) });
function joint(a, T) {
  const o = [], put = (k, v) => v && o.push(at.get(`j.${k}`), v), e = a.weapon?.elem, n = T.el.length;
  put('ab', Math.log(a.atk) - T.def - 1), put('aH', Math.log(a.atk) - T.hp + 3.5), put('ba', T.atk - Math.log(a.def ?? 1000) - 1), put('bH', T.atk - Math.log(a.maxHp) + 1.5), put('hp', Math.log(a.maxHp) - T.hp + 1.5);
  put('beat', T.el.filter((x) => D.ELEMS[e]?.beats === x).length / n), put('lose', T.el.filter((x) => D.ELEMS[x]?.beats === e).length / n);
  return o;
}
const LOOK = 4;
const view = (F, c, key, from) => { const l = Array.from({ length: LOOK }, (_, i) => F.mk(c, V.seedOf(F.foe, from + i)).init); return { foe: foeSide(l.map((x) => x[1]), key), T: sum(l.map((x) => x[1])), jue: l[0][0].jue }; };
const meOf = (c, jue) => { const f = L.heroFighter(L.withLd(c, 'boss'), '', false); return jue ? { ...f, jue } : f; };
const keyOf = (f) => (f.wj ? 'wj' : `${f.id}:${f.i}`);

// =============================== the network, in plain JavaScript ===============================

export function load(m) {
  const H = m.h, H2 = m.h2, un = (x) => { const raw = Buffer.from(x.data, 'base64'), q = new Int8Array(raw.buffer, raw.byteOffset, raw.length), c = raw.length / x.scale.length, a = new Float32Array(raw.length); for (let i = 0; i < a.length; i++) a[i] = q[i] * x.scale[Math.floor(i / c)]; return a; };
  const E = un(m.E), W = m.linear ? null : un(m.W), W3 = m.linear ? null : m.W3.raw, b0 = m.b0, b1 = m.b1, b3 = m.b3;
  if (m.names.length !== WIDTH || m.names.some((k, i) => at.get(k) !== i)) throw new Error('the features have changed');
  const add = (h, o) => { for (let i = 0; i < o.length; i += 2) { const e = o[i] * H, v = o[i + 1]; for (let k = 0; k < H; k++) h[k] += E[e + k] * v; } return h; };
  const h = new Float32Array(H), y = new Float32Array(H2);
  return { start: (foe) => add(Float32Array.from(b0), foe), score(base, ...parts) {
    h.set(base); for (const o of parts) add(h, o);
    if (m.linear) return Math.tanh(h[0]);
    for (let k = 0; k < H; k++) if (h[k] < 0) h[k] *= 0.05;
    for (let r = 0; r < H2; r++) { let s = b1[r]; for (let k = 0, e = r * H; k < H; k++) s += W[e + k] * h[k]; y[r] = s < 0 ? 0.05 * s : s; }
    let z = b3[0];
    for (let r = 0; r < H2; r++) z += W3[r] * y[r];
    return Math.tanh(z);
  } };
}

// =============================== changing a set-up ===============================

/** The same kinds of change as the game's own search: a later one replaces an earlier one of its kind. */
const kind = (k) => (/^(ld|back)/.test(k) ? 'ld' : k.startsWith('move:') ? k.slice(0, 6) : k.replace(/^(swap|jd4|kft).*/, '$1'));
const putOn = (c, k) => { if (k.startsWith('move:')) { const i = +k[5], id = k.slice(7); if (c.combo.includes(id) || !c.combo[i]) return false; V.moveOf(c, i, id).put(c); return true; } const x = V.cands(c).find((y) => y.key === k); if (!x?.now) return false; x.put(c); return true; };
function plan(was, k) { const g = kind(k); if (g === 'ld') return [k]; const l = was.filter((y) => kind(y) !== g && !(g === 'swap' && kind(y) === 'kft')); return [...l, k]; }
/** Only what the changes and the fight read: the rest of a save is large and would be copied again and again. */
const KEEP = new Set(['weapons', 'skills', 'jie', 'jds', 'jdOn', 'combo', 'lds', 'ldUse', 'bs', 'pages', 'slv', 'seq', 'jm', 'attrs', 'lj']);
const slim = (s) => Object.fromEntries(Object.entries(s).filter(([k, v]) => KEEP.has(k) || typeof v !== 'object' || v === null || JSON.stringify(v).length < 200));
/** Applies a list of changes; the states on the way, and the changes possible from each, are kept in `memo`. */
function make(me, list, memo = new Map()) {
  const id = list.join('|'), had = memo.get(id);
  if (had !== undefined) return had.c;
  let c = null;
  if (!list.length) c = G.fork(me);
  else {
    const k = list[list.length - 1], was = make(me, list.slice(0, -1), memo), from = memo.get(list.slice(0, -1).join('|'));
    if (was) {
      c = G.fork(was);
      if (k.startsWith('move:')) { if (!putOn(c, k)) c = null; }
      else { const x = can(from).find((y) => y.key === k); if (x) x.put(c); else c = null; }
    }
  }
  memo.set(id, { c });
  return c;
}
const can = (x) => (x.can ??= V.cands(x.c).filter((y) => y.now && y.key !== 'empty'));
const swappable = (me) => { const t = me.skills.filter(isTop); return (t.length >= 6 ? t : me.skills).filter((id) => D.SKILL[id] && !D.SKILL[id].passive); };
const movesOf = (me) => swappable(me).flatMap((id) => [0, 1, 2, 3].map((i) => `move:${i}:${id}`));
const sig = (c) => JSON.stringify(meOf(c));

/** The model reads every set-up within a few changes, keeping the best at each depth; nothing is fought. */
function dream(me, V0, net, o) {
  me = slim(me);
  const base = net ? net.start(V0.foe) : null, seen = new Set(), all = [], memo = new Map(), T = V0.T, ids = movesOf(me);
  const mk = (list) => { const c = make(me, list, memo); if (!c) return; const f = meOf(c, V0.jue), k = JSON.stringify(f); if (seen.has(k)) return; seen.add(k); const x = { list, c, v: (net ? net.score(base, side(f, 'a'), joint(f, T)) : Math.random()) - o.step * list.length }; all.push(x); return x; };
  const self = mk([]), val = new Map();
  let top = [self];
  for (let d = 0; d < o.depth; d++) {
    const next = [];
    for (const x of top) {
      const now = can(memo.get(x.list.join('|'))).map((y) => y.key);
      const hot = d ? [...val].sort((a, b) => b[1] - a[1]).slice(0, o.hot).map(([k]) => k) : ids;
      for (const k of [...now, ...hot]) { const l = plan(x.list, k); if (l.length <= x.list.length && !kind(k).startsWith('ld') && d === 0) continue; if (l.length > o.depth) continue; const y = mk(l); if (!y) continue; next.push(y); if (!d && k.startsWith('move:')) val.set(k, y.v - self.v); }
    }
    next.sort((a, b) => b.v - a.v);
    const by = new Map(), keep = [];
    for (const x of next) { const k = x.list.find((y) => !y.startsWith('move')) ?? ''; if ((by.get(k) ?? 0) >= o.beam / 2) continue; by.set(k, (by.get(k) ?? 0) + 1); keep.push(x); if (keep.length >= o.beam) break; }
    if (!keep.length) break;
    top = keep;
  }
  return { self, all: all.sort((a, b) => b.v - a.v), mk: (list) => { const c = make(me, list, memo); return c && { list, c }; } };
}
/** Real fights settle it: a few each, the better half gets more; the last ones are fought as often as the game fights to write a win rate. */
function settle(F, self, L0, o, mk) {
  const d = (x, n) => { x.d ??= []; while (x.d.length < n) x.d.push(fight(F, x.c, x.d.length)); x.m = avg(x.d); return x; };
  const spread = (l, n) => { const by = new Map(), out = []; for (const x of l) { const k = x.list.filter((y) => y.startsWith('move')).slice(0, 2).join(); if ((by.get(k) ?? 0) >= 3) continue; by.set(k, (by.get(k) ?? 0) + 1); out.push(x); if (out.length >= n) break; } return out; };
  let l = spread(L0.filter((x) => x !== self), o.rounds[0][1]);
  for (const [n, keep] of o.rounds) { l = l.slice(0, keep).map((x) => d(x, n)).sort((a, b) => b.m - a.m); }
  d(self, 24);
  let best = l[0];
  // a change that adds nothing is taken out again, by the game's own rule for "no worse"
  if (best && o.prune) { d(best, 24); for (let k = best.list.length; k-- > 0 && best.list.length > 1; ) { const y = mk(best.list.filter((_, i) => i !== k)); if (!y) continue; d(y, 8); if (y.m < avg(best.d.slice(0, 8)) - 0.1) continue; d(y, 24); const won = (x) => x.d.slice(0, 24).filter((v) => v > 0).length / 24; if (won(y) >= won(best) - 0.04 && y.m >= avg(best.d.slice(0, 24)) - 0.04) best = y; } }
  const odds = (x) => { d(x, 24); const w = x.d.filter((v) => v > 0).length; if (w && w < 24 || Math.abs(x.m) < 0.25) d(x, 48); return x.d.filter((v) => v > 0).length / x.d.length; };
  const w0 = odds(self), w1 = best ? odds(best) : 0;
  return best && (w1 > w0 + 0.03 || (w1 >= w0 && best.m > self.m + 0.03)) ? { list: best.list, c: best.c, w: [w0, w1] } : { list: [], c: self.c, w: [w0, w0] };
}

const DEF = { depth: 4, beam: 12, hot: 40, step: 0.01, rounds: [[2, 24], [6, 10], [14, 4]], prune: 1 };
function find(s, f, method, net, o) {
  const F = foeOf(s, f), me = V.onCtx(G.fork(s), 'boss'), key = keyOf(f);
  FIGHTS = 0;
  const t0 = performance.now();
  let r;
  if (method === 'model' || method === 'blind') {
    const q = dream(me, view(F, me, key, 0), method === 'model' ? net : null, method === 'model' ? o : { ...o, beam: 4 }), t1 = performance.now();
    r = { ...settle(F, q.self, q.all, o, q.mk), read: q.all.length, think: t1 - t0 };
  } else {
    // the game's own search, with no time limit, or stopped after `fights` fights
    const cap = o.fights, purse = cap ? { ms: 0, cap: V.WIDE.ms } : undefined;
    let end = null, n = 0, w, tips = [];
    V.foundClear();
    const g = V.gapRun(G.fork(s), 'boss', structuredClone(F.mk(me, 1).init), { foe: F.foe, name: F.name, again: undefined, purse, mk: (c, seed) => (FIGHTS++, F.mk(c, seed)), trace: (c) => { end = G.fork(c); n = FIGHTS; } });
    for (;;) { if (purse) purse.ms = (FIGHTS * (V.WIDE.ms + V.WIDE.tail)) / cap; const x = g.next(); if (x.value?.w) (w = x.value.w), (tips = x.value.tips); if (end || x.done) { w = x.value?.w ?? w; if (end) for (let k = 0; k < 1e5 && !x.done; k++) { const y = g.next(); if (y.value?.w) { (w = y.value.w), (tips = y.value.tips); break; } if (y.done) break; } break; } if (x.value?.paused) break; }
    FIGHTS = n || FIGHTS;
    r = { c: end ?? me, w, list: tips.filter((x) => x.fix).map((x) => x.fix.key) };
  }
  const c = r.c;
  return { key, w: r.w, list: r.list, fights: FIGHTS, ms: performance.now() - t0, think: r.think, read: r.read, coin: me.coin - (c.coin ?? me.coin), build: { weapons: c.weapons, weapon: c.weapon, jie: c.jie, combo: c.combo, seq: c.seq, seqOn: c.seqOn, seqFirst: c.seqFirst, slv: c.slv, jm: c.jm, jdOn: c.jdOn, parry: c.parry } };
}

// =============================== commands ===============================

const J1 = (p) => JSON.parse(readFileSync(p, 'utf8')), lines = (p) => readFileSync(p, 'utf8').split('\n').filter(Boolean).map((x) => JSON.parse(x));
const net = (p) => (p && existsSync(p) ? load(J1(p)) : null), opts = (l) => Object.fromEntries(l.filter((x) => x.includes('=')).map((x) => { const [k, v] = x.split('='); return [k, JSON.parse(v)]; }));

if (cmd === 'names') writeFileSync(`${OUT}/names.json`, JSON.stringify([...at.keys()]));

if (cmd === 'fights') {
  // one record: group, fights, mean margin, wins, then the features; opponents are repeated in each row
  const [out, seed, groups, mp] = arg, N = net(mp), fd = openSync(out, 'w'), SEEDS = 4, VAR = 12;
  const row = (g, m, w, o) => { const b = Buffer.alloc(12 + o.length / 2 * 6); b.writeUInt32LE(g, 0), b.writeFloatLE(m, 4), b.writeUInt16LE(w, 8), b.writeUInt16LE(o.length / 2, 10); for (let i = 0; i < o.length; i += 2) b.writeUInt16LE(o[i], 12 + i * 3), b.writeFloatLE(o[i + 1], 14 + i * 3); writeSync(fd, b); };
  let done = 0, bad = 0;
  for (let g = 0; done < +groups; g++) {
    seeded(+seed * 1e6 + g);
    try {
      const s = open(made()), me = V.onCtx(G.fork(s), 'boss'), w = wall(me);
      for (let k = 0; k < 4 && done < +groups; k++) {
        const f = meet(s, w, -3, 14), F = foeOf(s, f);
        if (!F || !F.mk(me, 1)) { bad++; continue; }
        const from = I(0, 1e5), q = (fight(F, me, from) + fight(F, me, from + 1)) / 2;
        if (q < -0.985 || q > 0.75) continue;
        const X = view(F, me, keyOf(f), from), now = V.cands(me).filter((y) => y.now && y.key !== 'empty').map((y) => y.key), mv = movesOf(me), sets = [[]], rnd = () => (now.length && U() < 0.45 ? P(now) : P(mv));
        if (N) { const l = dream(me, X, N, { ...DEF, depth: I(1, 4), beam: 6, hot: 30 }).all; for (const x of l.slice(0, 40)) if (U() < 0.15 || sets.length < 3) sets.push(x.list); sets.splice(8); }
        for (let t = 0; sets.length < VAR && t < 60; t++) { let l = []; for (let n = I(1, 4); n--; ) l = plan(l, rnd()); sets.push(l); }
        const had = new Set();
        for (const l of sets) {
          const c = make(me, l); if (!c) continue;
          const a = meOf(c, X.jue), h = JSON.stringify(a); if (had.has(h)) continue; had.add(h);
          const r = Array.from({ length: SEEDS }, (_, i) => fight(F, c, from + i));
          row(+seed * 1e5 + done, avg(r), r.filter((v) => v > 0).length, [...side(a, 'a'), ...joint(a, X.T), ...X.foe]);
        }
        done++;
      }
    } catch (e) { if (bad++ > 50) throw e; }
  }
  closeSync(fd);
  console.log(JSON.stringify({ out, groups: done, fights: FIGHTS, skipped: bad }));
}

if (cmd === 'cases') {
  const [who, out, seed, n] = arg, { saves, old } = J1(SNAP), l = [];
  seeded(+seed);
  const ppl = who === 'made' ? Array.from({ length: Math.ceil(+n / 2) }, (_, i) => [`made${i}`, made()]) : who.slice(6).split(',').map((k) => [k, clean(k.startsWith('old:') ? { ...R.youyouRun.genStart(0.5, 3, undefined, 0, 'short', { mode: 'new' }).state, seq: undefined, seqOn: undefined, seqFirst: undefined, lds: undefined, ...old[k.slice(4)] } : saves[k])]);
  const each = who === 'made' ? 2 : +n;
  for (const [name, s] of ppl) {
    open(s);
    const me = V.onCtx(G.fork(s), 'boss'), w = wall(me), had = new Set();
    for (let k = 0, t = 0; k < each && t < 400; t++) {
      const f = meet(s, w, -2, 12), F = foeOf(s, f), h = f.wj ? JSON.stringify(f.wj.foe) + f.wj.round : keyOf(f);
      if (!F || had.has(h) || !F.mk(me, 1)) continue;
      had.add(h);
      // lost to, but not hopeless: wins fewer than half of 24 and takes at least a tenth of the opponent's blood
      const d = Array.from({ length: 24 }, (_, i) => fight(F, me, 3e5 + i));
      if (d.filter((v) => v > 0).length >= 12 || avg(d) < -0.9) continue;
      l.push({ name, s, f, w0: d.filter((v) => v > 0).length / 24 }), k++;
    }
  }
  writeFileSync(out, l.map((x) => JSON.stringify(x)).join('\n') + '\n');
  console.log(JSON.stringify({ out, cases: l.length, people: new Set(l.map((x) => x.name)).size, sha256: createHash('sha256').update(readFileSync(out)).digest('hex') }));
}

if (cmd === 'search') {
  const [inp, out, method] = arg, N = net(arg[3]), o = { ...DEF, ...opts(arg.slice(3)) };
  const l = lines(inp), part = o.part ?? [0, 1];
  writeFileSync(out, '');
  // one throw-away case first, so that the first time is not the compiler's
  if (o.warm) { seeded(1); find(structuredClone(l[0].s), l[0].f, method, N, o); }
  for (const [i, x] of l.entries()) { if (i % part[1] !== part[0]) continue; seeded(7e6 + i); appendFileSync(out, JSON.stringify({ i, name: x.name, method, ...find(x.s, x.f, method, N, o) }) + '\n'); }
}

if (cmd === 'truth') {
  const [inp, out, ...res] = arg, C = lines(inp), T = 200;
  writeFileSync(out, '');
  for (const [p, r] of res.flatMap((p) => lines(p).map((r) => [p, r])).concat(C.map((_, i) => ['none', { i, method: 'none', build: {} }]))) {
    const x = C[r.i], F = foeOf(x.s, x.f), me = V.onCtx(G.fork(x.s), 'boss'), c = { ...me, ...r.build };
    const d = Array.from({ length: T }, (_, i) => fight(F, c, 9e5 + i));
    appendFileSync(out, JSON.stringify({ i: r.i, from: p.split('/').pop(), method: r.method, win: d.filter((v) => v > 0).length / T, margin: avg(d) }) + '\n');
  }
}
