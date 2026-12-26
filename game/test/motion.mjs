// Films one car move and one Metro ride at normal speed and measures how smooth they are.
// Jerk = how unevenly the piece (or the camera) moves on the screen from frame to frame, in pixels. Lower is smoother.
export default async p => {
  await p.goto(`${process.env.URL || 'http://127.0.0.1:8830'}/index.html?seed=11`); await p.until('document.body.dataset.ready', 40000); await p.clickSel('#start'); await p.until('document.querySelector("#roll")&&!window.__game.busy', 30000); await p.wait(1500);
  const go = async (name, mv, from) => {
    await p.eval(`(()=>{const w=window.__game;w.g.players[0].at='${from}';w.world.setTokens(w.g.players);w.world.home()})()`); await p.wait(2500);
    await p.eval(`(()=>{const w=window.__game.world,F=window.__F=[];window.__on=1;let l=performance.now();const f=t=>{const q=w.probe?w.probe(0):null;F.push([t-l,...(q||[])]);l=t;if(window.__on)requestAnimationFrame(f)};requestAnimationFrame(f);window.__done=0;w.moveToken(0,${JSON.stringify(mv)}).then(()=>window.__done=1)})()`);
    if (!process.env.NOSHOTS) for (let i = 0; i < 7; i++) { await p.wait(500); await p.shot(name + i); }
    await p.until('window.__done', 30000); const F = await p.eval('(window.__on=0,window.__F)'), ms = F.slice(3).map(f => f[0]).sort((a, b) => a - b), at = k => ms[Math.floor(ms.length * k)].toFixed(1);
    const jerk = i => { let s = 0, n = 0; for (let k = 5; k < F.length; k++) { const v = j => [F[j][i] - F[j - 1][i], F[j][i + 1] - F[j - 1][i + 1]], a = v(k), b = v(k - 1); s += Math.hypot(a[0] - b[0], a[1] - b[1]); n++; } return (s / n).toFixed(2); };
    console.log(`${name}: ${(F.reduce((a, f) => a + f[0], 0) / 1000).toFixed(1)} s, frame median ${at(.5)} ms, slowest 5% ${at(.95)} ms, worst ${at(.999)} ms, missed frames ${(100 * ms.filter(x => x > 20).length / ms.length).toFixed(0)}% | piece jerk ${jerk(1)} px, map jerk ${jerk(3)} px`);
  };
  await go('car', { how: 'drive', to: 'mclean', path: ['lincoln', 'rosslyn', 'clarendon', 'merrifield', 'tysons', 'mclean'] }, 'lincoln'); await go('metro', { how: 'metro', to: 'tysons', line: 'S', path: ['caphill', 'tysons'] }, 'caphill');
};
