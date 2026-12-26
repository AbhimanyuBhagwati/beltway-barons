// The computer player: tries every move and every action one turn ahead and keeps the one that leaves it best off.
import { R, AT, PLACES, mine, worth, rentFor, season, SEASONS, moves, buildCost, buyCost, cap, buyoutCost, busStops, cur, headline, rent, inDistrict } from './rules.js';
const paydays = g => 4 - Math.floor((g.round - 1) / 3);
// money a set of places should still bring in: season paydays plus a guess at visitors
export function prospects(g, p, own = g.own) {
  const n = {}, ks = Object.keys(own).filter(k => own[k].p === p); ks.forEach(k => n[AT[k].d] = (n[AT[k].d] || 0) + 1);
  const left = paydays(g), visits = (R.rounds - g.round) * (g.players.length - 1) * .05 + (R.rounds - g.round) * .15 * R.bus, s0 = 4 - left, bus = busStops(g); let s = 0;
  for (const k of ks) { const b = rentFor(g, k, own[k].lv, n[AT[k].d], true); let w = 0; for (let i = s0; i < 4; i++) w += SEASONS[i].hot.includes(AT[k].d) ? R.season : 1; s += b * (w * R.payday + visits * 1.15 + (bus.includes(k) ? R.bus : 0)); } return s;
}
const total = (g, p, own, cash) => cash + Object.keys(own).filter(k => own[k].p === p).reduce((s, k) => s + AT[k].price + AT[k].price * R.buildRate * own[k].lv, 0) + prospects(g, p, own);
const withOwn = (g, ch) => { const o = {}; for (const k in g.own) o[k] = { ...g.own[k] }; for (const k in ch) o[k] = { ...o[k], ...ch[k] }; return o; };
const score = (g, p, own, cash) => { const low = cash < 90 ? (90 - cash) * .5 : 0; let best = 0; g.players.forEach((q, i) => { if (i !== p) best = Math.max(best, total(g, i, own, q.cash)); }); return total(g, p, own, cash) - low - best * .25; };
function useCrew(g, p, power, own0, cash, base) {     // the best of working and building, on top of what is owned
  let out = { v: score(g, p, own0, cash + R.work * power) - base, plan: [{ a: 'work' }] }, own = {}, money = cash, plan = [], v0 = score(g, p, own0, cash); for (const k in own0) own[k] = { ...own0[k] };
  const n = d => Object.keys(own).filter(k => own[k].p === p && AT[k].d === d).length;
  for (let i = 0; i < Math.ceil(power / R.crew); i++) {
    let b = null; for (const k in own) if (own[k].p === p && own[k].lv < cap(n(AT[k].d))) { const c = buildCost(g, k); if (c > money) continue; own[k].lv++; const v = score(g, p, own, money - c); own[k].lv--; if (!b || v > b.v) b = { v, k, c }; }
    if (!b || b.v <= v0) break; own[b.k].lv++; money -= b.c; v0 = b.v; plan.push({ a: 'build', id: b.k });
  }
  if (plan.length && v0 - base > out.v) out = { v: v0 - base, plan }; return out;
}
function bestAct(g, p, at, power, cash) {
  const base = score(g, p, g.own, cash), o = g.own[at], out = [useCrew(g, p, power, g.own, cash, base)];
  const take = (a, c, ch) => { const b = useCrew(g, p, power, withOwn(g, { [at]: ch }), cash - c, base); out.push({ v: b.v, plan: [{ a }, ...b.plan] }); };
  if (AT[at].price && !o) { const c = buyCost(g, at, power); if (c <= cash) take('buy', c, { p, lv: 0 }); }
  if (o && o.p !== p && o.lv < R.maxLv) { const c = buyoutCost(g, at); if (c <= cash) take('buyout', c, { p }); }
  return out.sort((a, b) => b.v - a.v)[0];
}
export function chooseMove(g, noise = 0, rand = Math.random) {
  const i = g.turn, p = cur(g); let best = null;
  for (const m of moves(g)) {
    const out = m.fare + (m.toll || 0); let cash = p.cash - out, v = -m.fare - 1.2 * (m.toll || 0); const o = g.own[m.to];
    if (o && o.p !== i) { const r = rent(g, m.to); v -= r * 1.2; cash -= r; }
    if (m.to === 'capitol') { v += 120; cash += 120; } if (m.to === 'monument') { const n = Math.max(50, 25 * mine(g, i).length); v += n; cash += n; } if (m.to === 'lincoln' && !g.again) v += 130; if (m.to === 'union' && g.round < R.rounds) v += 70;
    if (cash < 0) v += cash; const a = bestAct(g, i, m.to, m.power, Math.max(0, cash)); v += a.v + (noise ? (rand() - .5) * noise : 0); if (!best || v > best.v) best = { v, m };
  }
  return best.m;
}
export function chooseActs(g) { const p = cur(g), b = bestAct(g, g.turn, p.at, g.power, p.cash); return b.plan; }
// How much better off player p would be after a deal (positive = good)
export function dealGain(g, p, other, d) {   // seen from p, who gives d.give and d.cash and receives d.get
  const ch = {}; d.give.forEach(k => ch[k] = { p: other }); d.get.forEach(k => ch[k] = { p }); const own = withOwn(g, ch), s = (o, a, b) => total(g, p, o, a) - .55 * total(g, other, o, b);
  return s(own, g.players[p].cash - d.cash, g.players[other].cash + d.cash) - s(g.own, g.players[p].cash, g.players[other].cash);
}
export const accepts = (g, p, other, d) => dealGain(g, p, other, d) > 15;
// A deal worth offering: a place that helps finish a district, for cash and perhaps a spare place
export function proposeDeal(g, p) {
  if (g.round < 3) return null; let best = null;
  for (const k of Object.keys(g.own)) {
    const o = g.own[k].p; if (o === p || inDistrict(g, p, AT[k].d) < 1) continue;
    for (const gv of [null, ...mine(g, p).filter(x => AT[x].d !== AT[k].d)]) for (const f of [0, .25, .5, .8, 1.1, 1.5]) {
      const d = { give: gv ? [gv] : [], get: [k], cash: Math.round(AT[k].price * f / 10) * 10 }; if (d.cash > g.players[p].cash - 80 || (!gv && !d.cash)) continue;
      const me = dealGain(g, p, o, d), you = dealGain(g, o, p, { give: d.get, get: d.give, cash: -d.cash }); if (me > 25 && you > 15 && (!best || me + you > best.s)) best = { s: me + you, to: o, d };
    }
  }
  return best;
}
