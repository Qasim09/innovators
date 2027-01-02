# The Souk: 3D walkthrough

An interactive website model of The Souk. Visitors turn the tower at dusk on its real plot, choose a floor, and the building opens
at that level to show the architect's V7 floor plan in 3D or flat 2D. They pick an apartment or shop for its number and area,
then step inside and walk from room to room.

Every floor is built in full, from Basement 2 to the rooftop:

- **3 to 8**: every apartment and penthouse with its own rooms, doors, windows and furniture, and the passages, lifts, stairs and courtyard. Visitors walk the floor, read the number and live status beside each front door, and go in.
- **G, M and 1**: every shop on the plan. Visitors walk the passages and into any shop, where its status, price and payment plan show.
- **2 and LG**: food court, gym, kids' play and prayer area; market halls around the foot of the atrium.
- **B1 and B2**: every parking bay on the sheet, the ramps, lifts and stairs.
- **Rooftop**: pool, sky lounge, event lawn, BBQ pods and garden.

**Getting around.** Small glowing arrows stand at every doorway, shop and way ahead: tap one to walk there. On a phone, hold the forward button to walk (a short tap keeps walking), turn with the side buttons or by dragging, and press the middle one to stop. With a keyboard: arrow keys or WASD, Space to stop.

Open `index.html` (double-click works, no server needed) or put this folder on the website.

## Add it to the website

Upload the whole folder except `build/`, for example to `/walkthrough/`, then either link to `/walkthrough/` or embed it:

```html
<iframe src="/walkthrough/" title="The Souk 3D walkthrough" loading="lazy" allow="fullscreen"
        style="width:100%;height:min(86vh,900px);border:0;border-radius:20px"></iframe>
```

WordPress / Elementor: upload the folder to the site root over FTP or the hosting file manager, then paste the iframe code into an HTML widget.

Links can open a floor directly: `index.html?floor=3` (floors `R 8 7 6 5 4 3 2 1 M G LG B1 B2`), or go straight into a show home
and room: `index.html?floor=4&unit=bed2&room=kitchen` (homes `bed2 bed1 studio`, rooms `living kitchen bed1 bed2 bath1 bath2 balcony`).
`index.html?floor=3&apt=12` opens the floor with apartment 12 chosen, its price and payment plan showing.

## Change text, links and floors

Edit `config.js`: the "Book a visit" and "Ask about this home" links, floor names and descriptions, apartment numbers, types and areas. Shop numbers and areas sit in `data/f_g.js`, `f_m.js` and `f_1.js` and come from `build/units.json`.

## What is in the folder

| Path | What it is |
| --- | --- |
| `index.html`, `style.css`, `viewer.js`, `config.js` | The page. Plain files, nothing to compile |
| `vendor/three.bundle.js` | three.js 0.188.0 (MIT) |
| `data/` | 3D models, baked light, textures, and one `f_*.js` per floor plan sheet |
| `img/` | Room thumbnails and project renders |
| `build/` | Scripts that generate `data/`. Only needed to change the 3D model |

## Rebuild the models

Needs Python with `bpy numpy scipy pillow opencv-python-headless shapely mapbox_earcut pyoidn`, and Node with Playwright for thumbnails and checks.

```sh
cd build
python sky.py && python textures.py && python city.py && python pack.py city
./bake_all.sh                # tower and three homes, about 25 minutes on 4 cores
python plans.py <dir>        # floor plans; first: pdfimages -png The_Souk_Layout_Plans_V7.pdf <dir>/im
./thumbs.sh                  # room thumbnails
python rooms.py <dir> && python layout.py      # floors 3 and 4: read walls, doors and rooms from the sheet, then place the furniture
./bake34.sh                  # the whole storey, then its 22 apartments, about 1.5 hours on 4 cores
sh thumbs34.sh               # their thumbnails
# the other floors: 67, 5 and 8 have apartments; g, m, 1, 2, lg, b1, b2 and r (rooftop) are one storey each
python prep_shops.py         # walls, shops and bays of g, m, 1, 2, lg, b1 and b2
FLOOR=67 ./bake34.sh; FLOOR=67 sh thumbs34.sh
FLOOR=g UNITS=floor ./bake34.sh; FLOOR=g sh thumbs34.sh hall
node walktest.js hall 1 2 3  # the same for the passages and apartments 1, 2 and 3
node walktest.js             # walks between every pair of rooms and checks nobody passes through a wall
node guide.js                # where the walking arrows stand (writes data/guide.js); run again when a plan changes
node uitest.js               # uses the page like a visitor and counts the units on every floor
```

`floor34.py` builds one storey or apartment; `shops.py` (shop floors), `halls.py` (2 and LG), `park.py` (basements) and `roof.py` (rooftop) are its parts.
`full` and `inside` in `config.js` say which storeys and apartments the page opens.

`geo.py` holds the plot, road, fields and houses traced from a map view, and the turn that places the building on the plot.

`apartment.py bed2 0 0 --meta` updates room names, cameras and the walkable floor without baking again (then run `pack.py bed2`).
`tower.py` uses the Marcellus typeface for the sign if `marcellus.ttf` is in the work folder.

## Live inventory

Each unit on the plan is coloured by its status (available, on demand, on hold, sold) and shows its price and payment plan when chosen.
`stock.js` reads the same published Google Sheet as thesoukpk.com/inventory, once a minute while the page is open. Change a status in the sheet and it
changes here; Google can take about five minutes to update a published sheet. The link and the payment plan percentages are in `config.js` under `stock`.

If the sheet cannot be reached, the page uses `data/stock.js`, a saved copy, and says which day it is from.
To refresh it, download the sheet as CSV and run `python build/stock.py inventory.csv`. It copies only unit, area, category, rate, price and status.

Units are matched by number: `G-01`, `M-1`, `1F-1`, `3F-01`. Keep that pattern, and keep the column headings `Unit #`, `Final Area(SFT)`, `Disc 1`,
`Disc 2`, `Rate`, `Total Price` and `Status`. An empty status counts as available, as on the inventory page.

## Dam and airport views

The land 9 km each way is real: heights from the public elevation tiles (Mapzen/AWS Terrain Tiles, SRTM), colours and the outline of the lake from a satellite picture of 1 October 2026
(contains modified Copernicus Sentinel data 2026; that credit must stay on the page). The lake lies at its measured level and the airport terminal stands at its real place with an estimated height.
Houses stand where the picture shows buildings, but their shape and height are guesses. New buildings could change the view.

`config.js` lists under `views` the homes that see the dam or the airport, and where to stand. `node build/views.js 3 4 5 6 7 8 R > views.json` tests every balcony against the building,
`python build/addviews.py views.json` writes the result. On the plan, the "Dam view" label follows the category in the inventory sheet; the button inside the home follows the test.
To rebuild the land: `python build/survey.py <folder with rasterio>`, `python build/city.py`, `python build/pack.py city`.

## Accuracy

This is an artist's impression. Floor plans, unit numbers and areas are read from the V7 layout sheets.
The building's outline, courtyard and atrium follow those sheets; facades follow the project renders.
The road, fields, walls and houses around the plot were traced from a map view, so positions are approximate and heights are estimated;
beyond that the land is real (see below). On every floor but the rooftop, walls, doors, windows, shop fronts and parking bays are read from the sheets;
heights, furniture, finishes and the look of the passages are our own design. Shop fittings, food stalls, market stalls, gym and play equipment and the parked cars are examples.
No sheet was drawn for the rooftop, so its layout is our own, over the lifts and stairs of the floors below. The sheets draw 57 parking bays on B1 and 67 on B2, and the model follows the drawing.
The glass roof over the atrium is an assumption.
