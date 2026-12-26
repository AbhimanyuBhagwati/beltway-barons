// Frame rate over the finished city at night, the heaviest scene. DPR=2 draws like a Retina screen. SEASON=winter by default.
export default async p => {
  const season = process.env.SEASON || 'winter';
  await p.goto(`${process.env.URL || 'http://127.0.0.1:8830'}/index.html?seed=3`); await p.until('document.body.dataset.ready', 40000); await p.clickSel('#start'); await p.wait(9000);
  await p.eval(`(()=>{const w=window.__game;w.G.PLACES.forEach((q,i)=>q.price&&w.world.setPlace(q.id,['#e2303a','#2f7bf0','#1fb866','#f0a020'][i%4],4));w.world.setTime('${season}',2,0);w.world.home()})()`); await p.wait(2500);
  const f = await p.eval(`new Promise(r=>{const a=[];let l=performance.now();const f=t=>{a.push(t-l);l=t;a.length<360?requestAnimationFrame(f):r(a.slice(5).sort((x,y)=>x-y))};requestAnimationFrame(f)})`);
  console.log(`DPR ${process.env.DPR || 1}, drawn at ${await p.eval('window.__game.world.ratio().toFixed(2)')}x: median ${f[177].toFixed(1)} ms (${(1000 / f[177]).toFixed(0)} frames a second), slowest 1% ${f[351].toFixed(1)} ms`); await p.shot('night-' + season);
  await p.eval(`window.__game.world.focus('tysons',30,1.05)`); await p.wait(3500); await p.shot('night-tysons'); await p.eval(`window.__game.world.focus('capitol',38,1.1)`); await p.wait(3000); await p.shot('night-dc');
};
