// Beltway Barons: the rules, with no drawing in them. Every function changes the game `g` (plain data, so it can be
// saved) and returns a list of events that the screen plays back as animation.
export const DISTRICTS = {
  FX: { name: 'Fairfax', color: '#c8763a' }, TC: { name: 'Tech Corridor', color: '#4f8fd0' }, RV: { name: 'Riverside', color: '#3fa58c' },
  DC: { name: 'The District', color: '#c9a03c' }, MD: { name: 'Maryland', color: '#a96bb8' } };
// prices are game numbers, not housing data. `m` = Metro lines that stop there
const P = (id, name, d, price, m = '') => ({ id, name, d, price, m });
export const PLACES = [
  P('fairfax', 'Old Town Fairfax', 'FX', 180), P('burke', 'Burke', 'FX', 130), P('merrifield', 'Merrifield', 'FX', 160, 'O'), P('vienna', 'Vienna', 'FX', 170, 'O'),
  P('tysons', 'Tysons', 'TC', 280, 'S'), P('reston', 'Reston', 'TC', 210, 'S'), P('mclean', 'McLean', 'TC', 290, 'S'), P('greatfalls', 'Great Falls', 'TC', 230),
  P('rosslyn', 'Rosslyn', 'RV', 220, 'OSB'), P('clarendon', 'Clarendon', 'RV', 210, 'OS'), P('delray', 'Del Ray', 'RV', 180, 'BY'), P('alexandria', 'Old Town Alexandria', 'RV', 240, 'BY'),
  P('georgetown', 'Georgetown', 'DC', 320), P('dupont', 'Dupont Circle', 'DC', 280, 'R'), P('caphill', 'Capitol Hill', 'DC', 270, 'OSB'), P('waterfront', 'Southwest Waterfront', 'DC', 250, 'G'),
  P('bethesda', 'Bethesda', 'MD', 230, 'R'), P('silver', 'Silver Spring', 'MD', 180, 'R'), P('college', 'College Park', 'MD', 140, 'GY'), P('oxon', 'Oxon Hill', 'MD', 130),
  P('capitol', 'U.S. Capitol', 'LM', 0, 'OSB'), P('monument', 'Washington Monument', 'LM', 0, 'OSB'), P('lincoln', 'Lincoln Memorial', 'LM', 0), P('union', 'Union Station', 'LM', 0, 'R')];
export const AT = Object.fromEntries(PLACES.map(p => [p.id, p]));
export const LANDMARK = {
  capitol: { t: 'Federal grant', d: 'Collect $120.' }, monument: { t: 'Tourist season', d: 'Collect $25 for every place you own, at least $50.' },
  lincoln: { t: 'Inspired', d: 'Take another turn straight away.' }, union: { t: 'Express ticket', d: 'Next turn, travel to any place on the map.' } };
export const EDGES = ['greatfalls reston', 'greatfalls mclean', 'greatfalls tysons', 'reston tysons', 'reston vienna', 'reston fairfax', 'vienna tysons', 'vienna fairfax', 'vienna merrifield',
  'fairfax burke', 'fairfax merrifield', 'burke merrifield', 'burke alexandria', 'merrifield tysons', 'merrifield clarendon', 'tysons mclean', 'mclean rosslyn', 'mclean bethesda',
  'clarendon rosslyn', 'clarendon delray', 'rosslyn georgetown', 'rosslyn lincoln', 'delray alexandria', 'delray waterfront', 'alexandria oxon', 'oxon caphill', 'oxon waterfront',
  'georgetown dupont', 'georgetown bethesda', 'lincoln monument', 'monument dupont', 'monument waterfront', 'monument capitol', 'waterfront capitol', 'capitol caphill', 'capitol union',
  'caphill college', 'union dupont', 'union college', 'dupont silver', 'bethesda silver', 'silver college'].map(e => e.split(' '));
export const NEAR = Object.fromEntries(PLACES.map(p => [p.id, []])); EDGES.forEach(([a, b], i) => { NEAR[a].push([b, i]); NEAR[b].push([a, i]); });
export const SEASONS = [
  { id: 'spring', name: 'Spring', hot: ['DC'], jams: 3, note: 'Cherry blossoms: rents in The District are up by half.' },
  { id: 'summer', name: 'Summer', hot: ['RV'], jams: 3, note: 'River season: rents in Riverside are up by half.' },
  { id: 'autumn', name: 'Autumn', hot: ['FX'], jams: 4, note: 'Leaves and festivals: rents in Fairfax are up by half.' },
  { id: 'winter', name: 'Winter', hot: ['MD', 'TC'], jams: 7, note: 'Snow jams the roads. Rents in Maryland and the Tech Corridor are up by half.' }];
export const HEADLINES = [
  { id: 'quiet', t: 'A quiet news day', d: 'Nothing unusual happens this round.' },
  { id: 'boom', t: 'Data centers are booming', d: 'Tech Corridor rents double this round.', x: { TC: 2 } },
  { id: 'gridlock', t: 'Beltway gridlock', d: 'Four more roads are jammed this round.', jams: 4 },
  { id: 'clear', t: 'Everyone works from home', d: 'No traffic jams at all this round.', jams: -99 },
  { id: 'students', t: 'Students move back in', d: 'Maryland and Fairfax rents are up by half this round.', x: { MD: 1.5, FX: 1.5 } },
  { id: 'farefree', t: 'Free Metro day', d: 'Metro rides cost nothing this round.', fare: 0 },
  { id: 'crews', t: 'Building permits fast-tracked', d: 'Building costs a third less this round.', build: 2 / 3 },
  { id: 'refund', t: 'Tax refund week', d: 'Every player receives $60.', cash: 60 },
  { id: 'tourists', t: 'Museum weekend', d: 'Rents in The District double this round.', x: { DC: 2 } },
  { id: 'regatta', t: 'Regatta on the Potomac', d: 'Riverside rents double this round.', x: { RV: 2 } },
  { id: 'potholes', t: 'Pothole bill', d: 'Every owner pays $10 for each building level.', upkeep: 10 }];
export const R = { rounds: 12, cash: 620, salary: 40, fare: 40, rentBase: 24, rentRate: .115, mult: [1, 1.7, 2.6, 3.8, 5.4], toll: .5, crew: 3, buildRate: .5, maxLv: 4, set: [0, 1, 1.3, 1.6, 2], season: 1.5, payday: .3, bus: .6, work: 15, disc: .05, buyout: 1.5, seatCash: 20 };
export const LEVEL = ['Lot', 'Shops', 'Main street', 'Midtown', 'Skyline'];
const r5 = x => Math.round(x / 5) * 5;
export function rnd(g) { g.rs = (g.rs + 0x6D2B79F5) | 0; let t = Math.imul(g.rs ^ g.rs >>> 15, 1 | g.rs); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
const pick = (g, a) => a[Math.floor(rnd(g) * a.length)];
const shuffle = (g, a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd(g) * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
export const season = g => SEASONS[Math.min(3, Math.floor((g.round - 1) / 3))];
export const headline = g => HEADLINES.find(h => h.id === g.head);
export const cur = g => g.players[g.turn];
export const mine = (g, p) => Object.keys(g.own).filter(k => g.own[k].p === p);
export const inDistrict = (g, p, d) => mine(g, p).filter(k => AT[k].d === d).length;
// you can build one level higher than the number of places you own in that district
export const cap = n => Math.min(R.maxLv, n + 1);
export const capOf = (g, id) => cap(inDistrict(g, g.own[id].p, AT[id].d));
export const toll = (g, id, p) => g.own[id] && g.own[id].p !== p ? r5(rent(g, id) * R.toll) : 0;
export const buildCost = (g, id) => r5(AT[id].price * R.buildRate * (headline(g)?.build ?? 1));
export const buyCost = (g, id, power) => r5(AT[id].price * (1 - R.disc * power));
export const value = (g, id) => AT[id].price + r5(AT[id].price * R.buildRate) * g.own[id].lv;
export const buyoutCost = (g, id) => r5(value(g, id) * R.buyout);
export const fare = g => headline(g)?.fare ?? R.fare;
export const worth = (g, p) => g.players[p].cash + mine(g, p).reduce((s, k) => s + value(g, k), 0);
export function rentFor(g, id, lv, n, plain) { const d = AT[id].d; return r5((R.rentBase + AT[id].price * R.rentRate) * R.mult[lv] * R.set[n] * (!plain && season(g).hot.includes(d) ? R.season : 1) * (plain ? 1 : headline(g)?.x?.[d] ?? 1)); }
export const rent = (g, id, plain) => { const o = g.own[id]; return o ? rentFor(g, id, o.lv, inDistrict(g, o.p, AT[id].d), plain) : rentFor(g, id, 0, 1, plain); };
export function newGame({ players, seed = Date.now() % 1e9 }) {
  const g = { v: 1, seed, rs: seed | 0, round: 0, turn: 0, phase: 'roll', own: {}, jams: [], head: 'quiet', deck: [], dice: [0, 0], power: 0, crews: 0, players: [] };
  const starts = shuffle(g, ['capitol', 'monument', 'lincoln', 'union']);
  g.players = players.map((p, i) => ({ name: p.name, ai: !!p.ai, color: p.color, token: p.token, cash: R.cash + R.seatCash * i, at: starts[i], express: false, rentIn: 0, rentOut: 0 }));
  g.bus = { at: 'monument', next: [] }; planBus(g);
  g.deck = shuffle(g, HEADLINES.filter(h => h.id !== 'quiet').map(h => h.id));
  return g;
}
// The tour bus: shows its next three stops a round ahead, then drives them and pays each owner part of the rent.
function planBus(g) { let at = g.bus.at, was = null; g.bus.next = []; while (g.bus.next.filter(k => AT[k].price).length < 3) { const o = NEAR[at].map(n => n[0]).filter(k => k !== was && !g.bus.next.includes(k)); const to = pick(g, o.length ? o : NEAR[at].map(n => n[0])); was = at; at = to; g.bus.next.push(to); } }
export const busStops = g => g.bus.next.filter(k => AT[k].price);
function driveBus(g) {
  const ev = [{ t: 'bus', path: [g.bus.at, ...g.bus.next] }]; for (const k of g.bus.next) { const o = g.own[k]; if (!AT[k].price) continue; const amt = o ? r5(rent(g, k) * R.bus) : 0; if (o) { g.players[o.p].cash += amt; g.players[o.p].rentIn += amt; } ev.push({ t: 'busStop', id: k, p: o ? o.p : null, amt }); }
  g.bus.at = g.bus.next.at(-1); planBus(g); return ev;
}
export function startRound(g) {
  const ev = []; g.round++; g.turn = 0; g.phase = 'roll'; const first = (g.round - 1) % 3 === 0;
  g.head = g.round === 1 ? 'quiet' : g.deck[(g.round - 2) % g.deck.length]; const h = headline(g), s = season(g);
  g.jams = shuffle(g, EDGES.map((_, i) => i)).slice(0, Math.max(0, s.jams + (h.jams || 0)));
  ev.push({ t: 'round', round: g.round, season: s.id, newSeason: first, head: h.id });
  g.players.forEach((p, i) => { let c = R.salary + (h.cash || 0); p.cash += c; ev.push({ t: 'cash', p: i, amt: c, why: h.cash ? 'salary and refund' : 'salary' }); });
  if (h.upkeep) g.players.forEach((p, i) => { const n = mine(g, i).reduce((a, k) => a + g.own[k].lv, 0) * h.upkeep; if (n) ev.push(...pay(g, i, null, n, 'pothole bill')); });
  return ev;
}
// Money owed. Someone who is short sells building levels, then places, at half value. Nobody is ever knocked out.
function pay(g, from, to, amt, why, at) {
  const ev = [], a = g.players[from];
  while (a.cash < amt) {
    const own = mine(g, from); if (!own.length) break;
    const b = own.filter(k => g.own[k].lv > 0).sort((x, y) => AT[x].price - AT[y].price)[0];
    if (b) { const v = r5(AT[b].price * R.buildRate / 2); g.own[b].lv--; a.cash += v; ev.push({ t: 'sell', p: from, id: b, lv: g.own[b].lv, amt: v }); }
    else { const c = own.sort((x, y) => AT[x].price - AT[y].price)[0], v = r5(AT[c].price / 2); delete g.own[c]; a.cash += v; ev.push({ t: 'sell', p: from, id: c, lv: -1, amt: v }); }
  }
  const n = Math.min(amt, a.cash); a.cash -= n; if (to != null) { g.players[to].cash += n; g.players[to].rentIn += n; a.rentOut += n; }
  ev.push({ t: 'pay', from, to, amt: n, owed: amt, why, at }); return ev;
}
export function roll(g) { g.dice = [1 + Math.floor(rnd(g) * 6), 1 + Math.floor(rnd(g) * 6)]; g.phase = 'move'; return [{ t: 'roll', p: g.turn, dice: g.dice.slice() }]; }
// Everywhere you can drive with exactly n steps. No U-turns; a jammed road takes two steps.
export function drives(g, from, n) {
  // Of several routes to one place it returns the one with the lowest tolls.
  const out = {}; const go = (at, left, prev, path, t) => {
    if (!left) { if (at !== from && (!out[at] || out[at].toll > t || (out[at].toll === t && out[at].path.length > path.length))) out[at] = { path, toll: t }; return; }
    const here = path.length > 1 ? toll(g, at, g.turn) : 0;
    for (const [b, e] of NEAR[at]) { if (e === prev) continue; const c = g.jams.includes(e) ? 2 : 1; if (c <= left) go(b, left - c, e, [...path, b], t + here); }
  };
  go(from, n, -1, [from], 0); return out;
}
export function moves(g) {   // every legal move this turn
  const p = cur(g), out = [], [a, b] = g.dice, hi = Math.max(a, b);
  if (p.express) { for (const q of PLACES) if (q.id !== p.at) out.push({ how: 'express', to: q.id, power: hi, fare: 0, path: [p.at, q.id] }); return out; }
  for (const [m, w] of a === b ? [[a, b]] : [[a, b], [b, a]]) for (const [to, d] of Object.entries(drives(g, p.at, m))) out.push({ how: 'drive', to, path: d.path, toll: d.toll, die: m, power: w, fare: 0 });
  const f = fare(g); if (p.cash >= f) for (const l of AT[p.at].m) for (const q of PLACES) if (q.id !== p.at && q.m.includes(l) && !out.some(o => o.how === 'metro' && o.to === q.id)) out.push({ how: 'metro', to: q.id, line: l, power: hi, fare: f, path: [p.at, q.id] });
  if (!out.length) out.push({ how: 'stay', to: p.at, power: hi, fare: 0, path: [p.at] });
  return out;
}
export function move(g, m) {
  if (g.phase !== 'move' || !moves(g).some(o => o.how === m.how && o.to === m.to && o.power === m.power)) throw new Error('That move is not allowed');
  m = moves(g).find(o => o.how === m.how && o.to === m.to && o.power === m.power);
  const p = cur(g), i = g.turn, ev = [{ t: 'move', p: i, ...m }]; p.cash -= m.fare; if (m.how === 'express') p.express = false; p.at = m.to; g.power = m.power; g.crews = Math.ceil(m.power / R.crew); g.built = g.bought = false; g.phase = 'act';
  if (m.how === 'drive') for (const k of m.path.slice(1, -1)) { const c = toll(g, k, i); if (c) ev.push(...pay(g, i, g.own[k].p, c, 'toll', k)); }
  const o = g.own[m.to];
  if (o && o.p !== i) ev.push(...pay(g, i, o.p, rent(g, m.to), 'rent', m.to));
  if (AT[m.to].d === 'LM') {
    let amt = 0; if (m.to === 'capitol') amt = 120; if (m.to === 'monument') amt = Math.max(50, 25 * mine(g, i).length); if (m.to === 'union') p.express = true;
    if (m.to === 'lincoln' && !g.again) g.again = 1; p.cash += amt; ev.push({ t: 'landmark', p: i, id: m.to, amt });
  }
  return ev;
}
export function can(g) {      // what the player may do now
  const p = cur(g), i = g.turn, o = g.own[p.at], a = { work: 0, buy: 0, buyout: 0, build: [] }; if (g.phase !== 'act') return a;
  if (!g.built) a.work = R.work * g.power; if (!g.bought) { if (AT[p.at].price && !o) { a.buy = buyCost(g, p.at, g.power); a.canBuy = p.cash >= a.buy; } if (o && o.p !== i && o.lv < R.maxLv) { a.buyout = buyoutCost(g, p.at); a.canBuyout = p.cash >= a.buyout; } }
  if (g.crews > 0) a.build = mine(g, i).filter(k => g.own[k].lv < capOf(g, k) && p.cash >= buildCost(g, k)); return a;
}
export function act(g, x) {
  const a = can(g), p = cur(g), i = g.turn, bad = () => { throw new Error('That action is not allowed'); };
  if (x.a === 'work') { if (!a.work) bad(); p.cash += a.work; g.phase = 'end'; return [{ t: 'cash', p: i, amt: a.work, why: 'work', at: p.at }]; }
  if (x.a === 'buy') { if (!a.canBuy) bad(); p.cash -= a.buy; g.own[p.at] = { p: i, lv: 0 }; g.bought = true; return [{ t: 'buy', p: i, id: p.at, amt: a.buy, set: inDistrict(g, i, AT[p.at].d) }]; }
  if (x.a === 'buyout') { if (!a.canBuyout) bad(); const o = g.own[p.at], was = o.p; p.cash -= a.buyout; g.players[was].cash += a.buyout; o.p = i; g.bought = true; return [{ t: 'buyout', p: i, from: was, id: p.at, amt: a.buyout, lv: o.lv, set: inDistrict(g, i, AT[p.at].d) }]; }
  if (x.a === 'build') { if (!a.build.includes(x.id)) bad(); const c = buildCost(g, x.id); p.cash -= c; const lv = ++g.own[x.id].lv; g.crews--; g.built = true; { const c = can(g); if (!c.build.length && !c.canBuy && !c.canBuyout) g.phase = 'end'; } return [{ t: 'build', p: i, id: x.id, lv, amt: c }]; }
  if (x.a === 'pass') { g.phase = 'end'; return []; }
  bad();
}
export function swap(g, a, b, d) {   // d = {give:[ids a gives], get:[ids a receives], cash: money a pays b (may be negative)}
  if (d.give.some(k => g.own[k]?.p !== a) || d.get.some(k => g.own[k]?.p !== b) || g.players[a].cash < d.cash || g.players[b].cash < -d.cash) throw new Error('That deal is not possible');
  g.players[a].cash -= d.cash; g.players[b].cash += d.cash; d.give.forEach(k => g.own[k].p = b); d.get.forEach(k => g.own[k].p = a); return [{ t: 'deal', a, b, ...d }];
}
export function endTurn(g) {   // ends the turn, and the round, season or game with it
  const ev = []; g.phase = 'roll'; g.dice = [0, 0]; g.power = 0; g.crews = 0; g.built = g.bought = false;
  if (g.again === 1) { g.again = 2; return [{ t: 'again', p: g.turn }]; }
  g.again = 0; if (++g.turn < g.players.length) return [{ t: 'turn', p: g.turn }];
  g.turn = 0; ev.push(...driveBus(g));
  if (g.round % 3 === 0) { const got = g.players.map((p, i) => { const n = r5(mine(g, i).reduce((s, k) => s + rent(g, k), 0) * R.payday); p.cash += n; return n; }); ev.push({ t: 'payday', season: season(g).id, got }); }
  if (g.round >= R.rounds) { g.phase = 'over'; ev.push({ t: 'over', rank: g.players.map((_, i) => i).sort((a, b) => worth(g, b) - worth(g, a)) }); return ev; }
  return [...ev, ...startRound(g)];
}
