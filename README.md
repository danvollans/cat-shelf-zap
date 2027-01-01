# Zap

A yellow storm critter for [cat shelf](https://github.com/danvollans/cat-shelf). He floats on a lightning cloud, flies from shelf to shelf, calls lightning down, dances, sleeps on his back and hugs a big red heart.

## Use him

Download `zap.character` from the releases of this repository. In the desktop widget, on Windows or Mac, choose **Character > Load a module...** in the menu of the cat's head and pick the file. For the projector and everything else, see [Load a character module](https://github.com/danvollans/cat-shelf/blob/main/wiki/modules.md).

With voice control on, say "hey zap" and then "fly around", "call the lightning", "do a dance", "go to sleep" or "give me a hug".

To hang the commands on a wall, print `zap-poster.pdf` from the same release, in color at "Actual size" (US Letter). Releases up to 1.0.0 don't have it yet.

## Change him, or make your own

Everything about him is in this repository, and there is no 3D model file: `render/zap_rig.py` builds him from simple shapes. Fork it to make a character of your own: [Making a new character](https://github.com/danvollans/cat-shelf/blob/main/wiki/new-character.md) goes through it step by step.

| File | What is in it |
| --- | --- |
| `module/character.json` | His name and what you can say to him |
| `module/character.py` | What needs more than pictures: flying to another shelf, waking up |
| `poster.json` | What is on his page of voice commands, where the words or pictures chosen by the build are not the best |
| `render/zap_rig.py` | How he looks |
| `render/zap_clips.py` | How he moves |
| `render/fx.py` | The lightning and the comic bubble |

```bash
./build.sh --draft      # small pictures, for a quick look
./build.sh              # full size
./build.sh --draft --only dance      # draw one move again, and keep the rest
```

They make `build/zap-poster.pdf`, the page with the voice commands, and `build/zap.character`, called after the `mode` in `character.json`, and try every move in cat shelf. Drag the file onto cat shelf's test window (`tryout.command`) to try it.

## Publish a version

On GitHub, go to **Actions > Build > Run workflow** and type a version number, such as `1.0.0`. GitHub draws the pictures, or takes them from an earlier run of the last 30 days if nothing about the drawing has changed, tries every move in cat shelf, and publishes `zap.character` and `zap-poster.pdf` as a release. Cat shelf itself does not have to be built again.

## Get fixes from cat shelf

The steps of the build are in [cat shelf](https://github.com/danvollans/cat-shelf/tree/main/character-kit), and every build takes them from its `main` as it is then. So to rebuild Zap with the newest fixes, run the workflow above with the next version number. [When that is needed](https://github.com/danvollans/cat-shelf/blob/main/wiki/new-character.md#fixes-from-cat-shelf) is in the wiki.

## License

[MIT](LICENSE.md): reuse and change it as you like, and keep the copyright notice.
