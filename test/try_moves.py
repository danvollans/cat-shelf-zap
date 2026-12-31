"""Make the character do every move in cat shelf, without a screen: python test/try_moves.py CAT_SHELF_DIR"""
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import pygame

import cat_shelf
import characters

pygame.display.init()
pygame.font.init()
folder = characters.find()[characters.about(Path(__file__).resolve().parent.parent / "module")["mode"]]
characters.behaviour(folder, strict=True)               # a mistake in character.py must show
for shelves in ([[[.1, .84], [.4, .84]], [[.6, .5], [.95, .5]]], [[[.2, .84], [.8, .84]]]):
    app = cat_shelf.App(pygame.display.set_mode((640, 360)), config=Path("/nowhere"), frames=cat_shelf.Frames(folder), project=True)
    app.data["shelves"] = shelves
    app.set_mode("play")
    for action in characters.about(folder)["commands"]:
        assert action in app.cat.can(), f"it can't {action}"
        app.cat.called, app.cat.wish, app.cat.settle = True, action, 0.0
        seen = set()
        for _ in range(48 * 25):
            app.step(1 / 48)
            seen.add(app.cat.frame[0])
            if action in seen and app.cat.frame[0] == "idle":
                break
        else:
            raise SystemExit(f"{action} did not end: {seen}")
        print(f"{len(shelves)} shelves, {action}: ok")
