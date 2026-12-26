// The things a full game does not touch: rules page, a deal, leaving and continuing, sound, keyboard, and the loading speed.
const U = process.env.URL || 'http://127.0.0.1:8830';
export default async p => {
  const ok = (c, t) => { if (!c) throw new Error('FAILED: ' + t); console.log('ok  ' + t); }, ready = () => p.until('document.querySelector("#roll")&&!window.__game.busy', 25000);
  const t0 = Date.now(); await p.goto(`${U}/index.html?seed=3&fast=6`); await p.until('document.body.dataset.ready', 40000); console.log('loaded in', Date.now() - t0, 'ms');
  await p.clickSel('#how'); await p.wait(400); await p.shot('rules'); await p.clickSel('#ok'); await p.wait(300); await p.shot('title'); await p.clickSel('#start'); await ready();
  await p.eval(`(()=>{const w=window.__game,g=w.g;g.own={bethesda:{p:0,lv:1},silver:{p:1,lv:2},college:{p:0,lv:0},tysons:{p:0,lv:0},reston:{p:1,lv:1},mclean:{p:1,lv:2}};g.players[0].cash=900;localStorage.setItem('beltway-barons-1',JSON.stringify(g))})()`);
  await p.clickSel('#t-quit'); await p.wait(200); await p.clickSel('#q1'); await p.wait(400); ok(await p.eval('!!document.querySelector("#resume")'), 'the title offers to continue'); await p.clickSel('#resume'); await ready();
  ok(await p.eval('window.__game.g.players[0].cash===900&&window.__game.g.own.silver.p===1'), 'a saved game comes back exactly'); await p.wait(800);
  await p.clickSel('#deal'); await p.wait(300); await p.clickSel('[data-g="tysons"]'); await p.clickSel('[data-t="silver"]'); await p.wait(200); await p.shot('deal'); await p.clickSel('#offer'); await p.wait(300);
  const refused = await p.eval('!!document.querySelector("#offer")'); console.log('    swap of Tysons for Silver Spring:', refused ? 'refused' : 'accepted');
  if (refused) { await p.eval(`(()=>{const c=document.querySelector('#cash');c.value=300;c.dispatchEvent(new Event('input'))})()`); await p.clickSel('#offer'); await p.wait(300); }
  ok(await p.eval('window.__game.g.own.silver.p===0&&window.__game.g.own.tysons.p===1'), 'a deal moves both places'); await ready();
  await p.clickSel('#t-snd'); ok(await p.eval('document.querySelector("#t-snd").textContent==="Sound off"'), 'sound can be turned off');
  await p.eval('document.activeElement.blur()'); await p.key('Enter'); await p.until('window.__game.g.phase==="move"&&!window.__game.busy', 9000); ok(true, 'Enter rolls the dice'); await p.wait(700); await p.shot('after');
  ok(!(await p.eval('document.documentElement.scrollWidth>innerWidth')), 'nothing is wider than the window');
};
