# The Souk: 3D walkthrough

An interactive website model of The Souk. Visitors turn the tower at dusk, choose a floor, fly in through the window,
see the home as a roofless floor plan, then walk from room to room.

Open `index.html` (double-click works, no server needed) or put this folder on the website.

## Add it to the website

Upload the whole folder except `build/`, for example to `/walkthrough/`, then either link to `/walkthrough/` or embed it:

```html
<iframe src="/walkthrough/" title="The Souk 3D walkthrough" loading="lazy" allow="fullscreen"
        style="width:100%;height:min(86vh,900px);border:0;border-radius:20px"></iframe>
```

WordPress / Elementor: upload the folder to the site root over FTP or the hosting file manager, then paste the iframe code into an HTML widget.

Links can open a floor, home or room directly: `index.html?floor=4&unit=bed2&room=kitchen`
(floors `R 8 7 6 5 4 3 2 1 M G`, homes `bed2 bed1 studio`, rooms `living kitchen bed1 bed2 bath1 bath2 balcony`).

## Change text, links and floors

Edit `config.js`: the "Book a visit" and "Ask about this home" links, floor names and descriptions, areas, and which homes open on which floor.

## What is in the folder

| Path | What it is |
| --- | --- |
| `index.html`, `style.css`, `viewer.js`, `config.js` | The page. Plain files, nothing to compile |
| `vendor/three.bundle.js` | three.js 0.188.0 (MIT) |
| `data/` | 3D models, baked light and textures |
| `img/` | Room thumbnails and project renders |
| `build/` | Scripts that generate `data/`. Only needed to change the 3D model |

## Rebuild the models

Needs Python with `bpy numpy scipy pillow`, and Node with Playwright for thumbnails and checks.

```sh
cd build
python sky.py && python textures.py && python city.py && python pack.py city
./bake_all.sh                # tower and three homes, about 25 minutes on 4 cores
./thumbs.sh                  # room thumbnails
node walktest.js             # walks between every pair of rooms and checks nobody passes through a wall
```

`apartment.py bed2 0 0 --meta` updates room names, cameras and the walkable floor without baking again (then run `pack.py bed2`).
`tower.py` uses the Marcellus typeface for the sign if `marcellus.ttf` is in the work folder.

## Accuracy

This is an artist's impression, built from the project renders and the apartment layout sheet (Studio 481, 1 Bed 678, 2 Bed 876 sq ft).
The position of each home along the façade, the neighbourhood and the furniture are illustrative.
