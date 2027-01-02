// S4-E008, export: one network and worked examples, so that a port into the game can be checked against the original.
//
//   node research/experiments/s4_e008_export.mjs
//
// Writes `advice.json` (network 0, which gives up the least on validation) and `cases.json` (both fighters as the game describes them, and the
// network's answer) to `s4/e008/export/` on the drive. The examples come from development characters, not from the exam.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';

const src = new URL('./s4_e008_game.mjs', import.meta.url), OUT = '/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab/s4/e008', DIR = `${OUT}/export`;
mkdirSync(DIR, { recursive: true });
// the experiment's script is frozen and keeps these functions to itself
writeFileSync(`${DIR}/_all.mjs`, readFileSync(src, 'utf8') + '\nexport { side, foeSide, joint, view, meOf, keyOf, foeOf, sum, dream, slim, V, G, DEF };\n');
process.argv.length = 2;
const g = await import(pathToFileURL(`${DIR}/_all.mjs`).href);
const model = JSON.parse(readFileSync(`${OUT}/net0.json`, 'utf8')), net = g.load(model), cases = [];
for (const set of ['saves', 'made']) for (const [i, x] of readFileSync(`${OUT}/dev_${set}.jsonl`, 'utf8').trim().split('\n').map((l) => JSON.parse(l)).entries()) {
  if (i % (set === 'saves' ? 4 : 6)) continue;
  const F = g.foeOf(x.s, x.f), me = g.V.onCtx(g.G.fork(x.s), 'boss'), key = g.keyOf(x.f), W = g.view(F, me, key, 0);
  const foes = Array.from({ length: 4 }, (_, k) => F.mk(me, g.V.seedOf(F.foe, k)).init[1]), all = g.dream(me, W, net, g.DEF).all;
  for (const y of [all[0], all[Math.floor(all.length / 2)], all[all.length - 1]]) {
    const a = g.meOf(y.c, W.jue), want = net.score(net.start(W.foe), g.side(a, 'a'), g.joint(a, W.T));
    const again = net.score(net.start(g.foeSide(JSON.parse(JSON.stringify(foes)), key)), g.side(JSON.parse(JSON.stringify(a)), 'a'), g.joint(JSON.parse(JSON.stringify(a)), g.sum(foes)));
    if (Math.abs(want - again) > 1e-6) throw new Error('an example does not reproduce');
    cases.push({ key, me: a, foes, want: +want.toFixed(6) });
  }
}
writeFileSync(`${DIR}/advice.json`, JSON.stringify({ from: 'narrative-lab S4-E008, network 0, game 514dc2ce', ...model }));
writeFileSync(`${DIR}/cases.json`, JSON.stringify(cases));
for (const f of ['advice.json', 'cases.json']) { const b = readFileSync(`${DIR}/${f}`); console.log(f, b.length, createHash('sha256').update(b).digest('hex')); }
console.log('examples', cases.length, 'from', Math.min(...cases.map((c) => c.want)), 'to', Math.max(...cases.map((c) => c.want)));
