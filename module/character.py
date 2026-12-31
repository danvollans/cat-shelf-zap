"""What Zap does that needs more than his pictures: flying to another shelf, and waking up when he is called."""
import math
import random

from cat_shelf import Called, Newcomer


class Character(Newcomer):
    def turn(self, right):
        if right != self.right:
            yield from self.play("turn")
            self.right = right

    def spot(self, shelf):
        """A place on a shelf with room for him, and for lightning in front of him."""
        room = min(0.45, 0.55 * self.unit / self.length(shelf))
        return random.uniform(room, 1 - room)

    def do_fly(self, to=None):
        """Off to another shelf, over the top of an arch. With one shelf: a round trip through the air."""
        others = [i for i in range(len(self.shelves)) if i != self.shelf]
        shelf, u = to or (random.choice(others), None) if others or to else (self.shelf, 0.5)
        u = self.spot(shelf) if u is None else u
        a, b = (self.x, self.y), self.on_shelf(shelf, u)
        around = math.dist(a, b) < self.unit
        yield from self.turn(b[0] >= a[0] if not around else self.right)
        yield from self.play("takeoff")
        way = 1 if self.right else -1
        top = min(a[1], b[1]) - (0.9 if around else 0.35) * self.unit
        top = max(top, min(a[1], b[1], 1.75 * self.unit))               # his head stays in the picture
        points = [a, (a[0] + way * 0.9 * self.unit, top), (b[0] - way * 0.9 * self.unit, top), b] if around else \
            [a, (a[0] + (b[0] - a[0]) * 0.15, top), (b[0] - (b[0] - a[0]) * 0.25, top), b]
        n = self.frames.count["fly"]
        steps = n * max(2, round(1.5 * math.dist(a, b) / self.unit / 2 + 0.5))

        def move(k=[0]):
            k[0] += 1
            t = k[0] / steps
            t = t * t * (3 - 2 * t)
            w = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
            self.x, self.y = (sum(q * p[c] for q, p in zip(w, points)) for c in (0, 1))
            self.shelf = shelf if t > 0.5 else self.shelf
        move.__defaults__ = ([0],)
        yield from self.play("fly", [i % n for i in range(steps)], move=move)
        self.shelf, self.u = shelf, u
        self.x, self.y = b
        yield from self.play("touchdown")

    def do_sleep(self):
        yield from self.turn(True)                                      # or the letters in his bubble would be mirrored
        yield from self.play("lie_down")
        for _ in range(4):
            if not self.called:
                yield from self.play("sleep")
        yield from self.play("lie_down", range(self.frames.count["lie_down"])[::-1])

    def live(self):
        """By himself he does everything in turn, in a new order each time."""
        yield
        home, todo = (self.shelf, self.u), []
        while True:
            try:
                for _ in range(random.choice((1, 2))):
                    yield from self.play("idle")
                    self.check()
                if not todo:
                    if self.go_home:                                    # a video ends as it began, so it can loop
                        if (self.shelf, self.u) != home:
                            yield from self.do_fly(home)
                        yield from self.turn(True)
                        self.is_home = True
                    todo = random.sample(self.actions, len(self.actions))
                action = todo.pop()
                if action in self.can():
                    yield from self.do(action)
            except Called:
                yield from self.answer()
