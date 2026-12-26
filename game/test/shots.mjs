// Takes the README pictures from the running game.   node tools/drive.mjs test/shots.mjs ../docs
export default async p => {
  const G = 'window.__game', url = process.env.URL || 'http://127.0.0.1:8830';
  await p.goto(`${url}/index.html?seed=11`); await p.until('document.body.dataset.ready', 40000); await p.wait(2500); await p.shot('title');
  await p.clickSel('#start'); await p.until('document.querySelector("#roll")&&!window.__game.busy', 30000);
  await p.clickSel('#roll'); await p.until('window.__game.g.phase==="move"&&!window.__game.busy', 9000); await p.wait(1500);
  await p.eval(`document.querySelector('.lb.go[data-id="rosslyn"]').dispatchEvent(new PointerEvent('pointerenter'))`); await p.wait(700); await p.shot('route');
  await p.eval(`document.querySelector('.lb.go[data-id="rosslyn"]').click()`); await p.wait(4500); await p.shot("drive"); await p.until('window.__game.g.phase==="act"&&!window.__game.busy', 30000);
  // a finished city for the season pictures: the towns below are set by hand, not reached by play
  const scene = async (name, season, hour, id, r, pol) => { await p.eval(`(()=>{const w=${G};w.world.setTime('${season}',${hour},0);${id ? `w.world.focus('${id}',${r},${pol})` : 'w.world.home()'}})()`); await p.wait(3200); await p.shot(name); };
  await p.eval(`(()=>{const w=${G};document.querySelector('#hud').hidden=true;document.querySelector('#labels').className='off';w.world.turn=-1;w.G.PLACES.forEach((q,i)=>q.price&&w.world.setPlace(q.id,['#e2303a','#2f7bf0','#1fb866','#f0a020'][i%4],4))})()`);
  await scene('spring', 'spring', 0, 'monument', 40, 1.05); await scene('autumn', 'autumn', 1, 'tysons', 44, 1.05); await scene('winter-night', 'winter', 2, 'tysons', 32, 1.12); await scene('board', 'summer', 0);
};
