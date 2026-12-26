// Loads the game, reports errors, and takes pictures. Run from the game folder: node tools/drive.mjs test/look.mjs OUT
const U = process.env.URL || 'http://127.0.0.1:8830';
export default async p => {
  await p.goto(`${U}/index.html?seed=7&fast=3`); await p.until('document.body.dataset.ready', 40000).catch(async e => { console.log(await p.eval('document.body.innerText'), p.errors); throw e; }); await p.wait(3500); await p.shot('a-title');
  await p.clickSel('#start'); await p.until('document.querySelector("#roll")', 20000); await p.wait(1200); await p.shot('b-turn'); await p.clickSel('#roll'); await p.wait(700); await p.shot('c-dice'); await p.until('window.__game.g.phase==="move"&&!window.__game.busy', 9000); await p.wait(1500); await p.shot('d-move');
  console.log('frame ms', await p.eval('window.__game.world.frameMs'), 'errors', p.errors);
};
