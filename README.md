# Beltway Barons (working title)

An original property-trading game on a living miniature of the Washington, DC area.

**Status:** playable. 2 to 4 people or computer players share one screen. Online play is not built.

![The city in spring](docs/spring.jpg)

| | |
|---|---|
| ![Title screen](docs/title.jpg) The title screen | ![Choosing a move](docs/route.jpg) Point at a place to see the route and count the steps |
| ![Driving](docs/drive.jpg) The piece stops at every town | ![Autumn](docs/autumn.jpg) Autumn in Tysons |
| ![Winter night](docs/winter-night.jpg) A winter night | ![Whole board](docs/board.jpg) The whole board |

All of these are taken from the running game. In the four pictures without panels, every town was set to full height for the picture.

## Play

Double-click **Play Beltway Barons.command**. It serves the game to this Mac only and opens it in the browser. Close the Terminal window to stop.

The rules are in the game under "Rules". The game saves itself; "Continue" is on the title screen.

## How it is put together

| File | Job |
|---|---|
| `game/js/rules.js` | The rules and every number in them (`R`, prices, roads, headlines). No drawing |
| `game/js/ai.js` | The computer players |
| `game/js/world.js` | The 3D board (three.js) |
| `game/js/main.js` | Turn flow, buttons and panels |
| `game/js/sound.js` | Sound effects and music, made in code |
| `data/routes.py` | Real driving routes and board files for the browser |
| `blender/export_game.py` | Towns in five growth stages, and the die |
| `blender/export_vehicles.py` | The four player pieces, the tour bus and the Metro car |

## Tests

    cd game
    node test/sim.mjs 300                                        # whole games, computer against computer
    python3 tools/serve.py --no-open                             # then, in another window:
    node tools/drive.mjs test/play.mjs ../renders/t/play         # one whole game with real mouse clicks
    node tools/drive.mjs test/extras.mjs ../renders/t/extras     # saving, deals, sound, keyboard
    node tools/drive.mjs test/motion.mjs ../renders/t/motion     # films a car move and a Metro ride, measures how smooth they are
    node tools/drive.mjs test/shots.mjs ../docs                  # the README pictures (saved as PNG)
    DPR=2 node tools/drive.mjs test/speed.mjs ../renders/t/speed # frames a second at Retina size

## Look test pictures

Made in Blender before the game. The 4K originals and the raw map data are not in the repo; "Make it again" below rebuilds them.

| Picture | What it shows |
|---|---|
| [Whole board](docs/look-board.jpg) | The whole board |
| [DC](docs/look-dc.jpg) | The middle of DC on that board |
| [Old Town Fairfax](docs/look-fairfax.jpg) | Old Town Fairfax at street level |

## Real and invented

- **Real map data:** coastlines, motorways, the Beltway, Metro lines, woods, parks, terrain, and in Fairfax the streets and building footprints.
- **Changed on purpose:** hills are about 17 times taller than life; DC and Fairfax are magnified so neighbouring places fit; some places are nudged apart.
- **Invented:** building heights in Fairfax (unless the map lists floors), all facades and colours, the buildings standing on each place, the houses and trees, and which player owns what.

## Make it again

    python3 data/fetch.py                       # download map data (skips files already there)
    python3 -m venv .venv && .venv/bin/pip install numpy scipy shapely pillow
    .venv/bin/python data/prep.py               # turn it into board data
    blender/shot.sh board.py hero 3840 160 renders/1_board.png
    blender/shot.sh board.py dc 3840 160 renders/2_dc_closeup.png
    blender/shot.sh town.py hero 3840 160 renders/3_old_town_fairfax.png

Made with Blender 5.3.1. For a quick draft use `1400 48` in place of `3840 160`.

## Sources to credit

- Map data © OpenStreetMap contributors, Open Database License. The credit must appear in the game.
- Elevation: AWS Terrain Tiles (Terrarium). Its source credits still need to be added before release.
- The game's font is Jost (SIL Open Font License, `game/assets/fonts`). The look test pictures use Futura from macOS.
- three.js (MIT, `game/vendor/three`).
- No Google Maps imagery is used.
