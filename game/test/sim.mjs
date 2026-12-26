// Plays whole games computer against computer and reports whether the rules hold and the game is fair.
//   node game/test/sim.mjs [games per player count]
import * as G from '../js/rules.js'; import * as AI from '../js/ai.js';
const N = +(process.argv[2] || 300), pct = (a, b) => (100 * a / b).toFixed(0) + '%';
const stuck = G.PLACES.filter(p => G.NEAR[p.id].length < 2).map(p => p.id); if (stuck.length) throw new Error('dead ends: ' + stuck);
let bad = 0; const check = (g, seed) => { for (const p of g.players) if (!(p.cash >= 0) || !Number.isInteger(p.cash)) { bad++; console.log('BAD cash', seed, p.cash); } for (const k in g.own) if (g.own[k].lv > 4 || g.own[k].lv < 0 || !G.AT[k].price) { bad++; console.log('BAD own', seed, k); } };
for (const n of process.argv[3] ? [+process.argv[3]] : [2, 3, 4]) {
  const seat = Array(n).fill(0), acts = {}, how = {}, dist = {}, wd = {}; let lead = 0, close = 0, owned = 0, lv = 0, turns = 0, rents = 0, rentN = 0, w1 = 0, w2 = 0, sells = 0, deals = 0, opts = 0, optN = 0, cashEnd = 0;
  for (let s = 0; s < N; s++) {
    const g = G.newGame({ players: Array.from({ length: n }, (_, i) => ({ name: 'P' + i, ai: true })), seed: 1000 * n + s }); let mid = null; const log = e => { for (const x of e) { if (x.t === 'pay' && (x.why === 'rent' || x.why === 'toll')) { rents += x.amt; rentN++; } if (x.t === 'sell') sells++; } }; log(G.startRound(g));
    for (let t = 0; g.phase !== 'over'; t++) {
      if (t > 200) throw new Error('game never ends, seed ' + s); turns++;
      const pd = AI.proposeDeal(g, g.turn); if (pd && AI.accepts(g, pd.to, g.turn, { give: pd.d.get, get: pd.d.give, cash: -pd.d.cash })) { G.swap(g, g.turn, pd.to, pd.d); deals++; }
      G.roll(g); opts += G.moves(g).length; optN++; const m = AI.chooseMove(g); how[m.how] = (how[m.how] || 0) + 1; log(G.move(g, m)); check(g, s);
      for (const a of AI.chooseActs(g)) { if (g.phase !== 'act') break; acts[a.a] = (acts[a.a] || 0) + 1; G.act(g, a); check(g, s); }
      if (g.phase === 'act') G.act(g, { a: 'pass' }); log(G.endTurn(g)); if (g.round === 7 && mid == null) mid = g.players.map((_, i) => i).sort((a, b) => G.worth(g, b) - G.worth(g, a))[0];
    }
    const w = g.players.map((_, i) => G.worth(g, i)), o = w.map((_, i) => i).sort((a, b) => w[b] - w[a]); seat[o[0]]++; if (mid === o[0]) lead++; if (w[o[1]] > w[o[0]] * .85) close++; w1 += w[o[0]]; w2 += w[o.at(-1)]; cashEnd += g.players[o[0]].cash;
    owned += Object.keys(g.own).length; lv += Object.values(g.own).reduce((a, x) => a + x.lv, 0);
    for (const k in g.own) { const d = G.AT[k].d; dist[d] = (dist[d] || 0) + 1; if (g.own[k].p === o[0]) wd[d] = (wd[d] || 0) + 1; }
  }
  console.log(`\n${n} players, ${N} games | first place ${Math.round(w1 / N)} last ${Math.round(w2 / N)} winner's cash ${Math.round(cashEnd / N)} | seat wins ${seat.map(x => pct(x, N)).join(' ')} | halfway leader wins ${pct(lead, N)} | close finish ${pct(close, N)}`);
  console.log(`  owned ${(owned / N).toFixed(1)}/20, levels ${(lv / N).toFixed(1)} | rent paid ${(rentN / N).toFixed(1)}x, average $${Math.round(rents / rentN)} | forced sales ${(sells / N).toFixed(2)} | deals ${(deals / N).toFixed(2)} | choices per turn ${(opts / optN).toFixed(1)}`);
  console.log('  travel', Object.entries(how).map(([k, v]) => k + ' ' + pct(v, turns)).join(', '), '| actions per turn', Object.entries(acts).map(([k, v]) => k + ' ' + pct(v, turns)).join(', ')); console.log('  winner share of owned places by district', Object.keys(dist).map(k => k + ' ' + pct(wd[k] || 0, dist[k])).join(', '));
}
console.log(bad ? `\nFAILED: ${bad} broken states` : '\nPASS: every game finished with legal states'); process.exit(bad ? 1 : 0);
