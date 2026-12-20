"""garden.py - Cloud Garden game rules. Uses bst.py, no Pygame code here.

Rules (every level)
- Beds A, B, C start with 1 water unit each.
- One can per turn is poured into one chosen bed.
- After the "sun turns" of the level every bed loses 1 unit (never below 0).
- Win a level: every bed finishes with at least the goal in water units.

Tree challenge changes
1. The used can is deleted from the BST. After a set turn a new can is
   inserted (level 1: can 47 with 2 water after turn 1).
2. Before every pour, level order is run. The LAST can in that order is the
   bonus can: poured on a bed it gives that bed its full amount and every
   other bed +1. The bonus is applied before the sun dries the beds.
3. Our own change: the Tidy Tree power-up (once per level, costs no turn)
   repairs an unbalanced tree with AVL rotations and gives +1 water to the
   driest bed.

Levels: 1 Sunny Start, 2 Busy Orchard, 3 Wobbly Tree (starts lopsided).
"""
from bst import BST

START_CANS = [(40, 3), (30, 4), (50, 2), (25, 3), (35, 4), (45, 2), (60, 4)]
BEDS = ("A", "B", "C")

LEVELS = [
    {"name": "Sunny Start", "cans": START_CANS, "turns": 4, "goal": 3,
     "sun": (2, 4), "event": (1, (47, 2)),
     "hint": "Find the bonus can: it is the last can in level order."},
    {"name": "Busy Orchard",
     "cans": [(50, 3), (30, 4), (70, 3), (20, 2), (40, 3), (60, 4),
              (80, 2), (35, 3)],
     "turns": 5, "goal": 4, "sun": (2, 4), "event": (2, (55, 3)),
     "hint": "One more turn, but every bed needs 4 water."},
    {"name": "Wobbly Tree",
     "cans": [(30, 3), (20, 2), (50, 4), (40, 3), (60, 3), (70, 4), (80, 2)],
     "turns": 5, "goal": 4, "sun": (2, 4), "event": (1, (65, 3)),
     "hint": "The tree starts lopsided. Tidy Tree can fix it and change "
             "which can is the bonus!"},
]

# Level 1 defaults (kept so older tests and imports still work)
TURNS, GOAL = 4, 3
EVAPORATE_AFTER = (2, 4)
EVENT_AFTER_TURN = 1
EVENT_CAN = (47, 2)


def path_text(path, missing=False):
    text = " -> ".join(str(k) for k in path) if path else "(empty tree)"
    return text + (" -> empty" if missing else "")


class Garden:
    def __init__(self, player="Gardener"):
        self.player = player
        self.level = 0
        self.carry = 0
        self.reset()

    # ---------- level settings ----------
    @property
    def cfg(self):
        return LEVELS[self.level]

    @property
    def turns(self):
        return self.cfg["turns"]

    @property
    def goal(self):
        return self.cfg["goal"]

    @property
    def last_level(self):
        return self.level == len(LEVELS) - 1

    def reset(self):
        """Restore the starting tree of the current level and reset its
        progress (score from earlier levels is kept)."""
        self.tree = BST()
        for key, water in self.cfg["cans"]:
            self.tree.insert(key, water)
        self.water = {b: 1 for b in BEDS}
        self.turn = 1
        self.powerup_ready = True
        self.bonus_used = 0
        self.finished = False
        self.won = False
        self.last_path = []
        self.log = [f"Level {self.level + 1}: {self.cfg['name']}. Beds A, B "
                    f"and C start with 1 water unit."]

    def new_game(self):
        self.level, self.carry = 0, 0
        self.reset()

    def next_level(self):
        if self.won and not self.last_level:
            self.carry = self.score()
            self.level += 1
            self.reset()

    # ---------- helpers ----------
    def bonus_can(self):
        order = self.tree.level_order()
        return order[-1] if order else None

    def total_water(self):
        return sum(self.water.values())

    def score(self):
        return (self.carry + self.total_water() * 10 + self.bonus_used * 5
                + (100 if self.won else 0))

    def result_text(self):
        return (f"A: {self.water['A']}   B: {self.water['B']}   "
                f"C: {self.water['C']}")

    def check_id(self, text):
        """Validate typed input. Returns (ok, key, message).
        Blank, non-integer and missing (used or unknown) IDs are rejected
        without costing a turn."""
        text = (text or "").strip()
        if not text:
            return False, None, "Type or click a can ID first."
        try:
            key = int(text)
        except ValueError:
            return False, None, f"'{text}' is not a whole number."
        node, path = self.tree.search(key)
        self.last_path = path
        if node is None:
            return (False, key,
                    f"Can {key} is not in the tree (used or never existed). "
                    f"Path: {path_text(path, True)}. No turn used.")
        return True, key, ""

    # ---------- actions ----------
    def search_only(self, text):
        """Show the search path. Costs no turn and adds no length."""
        ok, key, msg = self.check_id(text)
        if not ok:
            return False, msg
        node, path = self.tree.search(key)
        return True, (f"Found can {key} ({node.data} water). "
                      f"Path: {path_text(path)}.")

    def pour(self, bed, text):
        if self.finished:
            return False, "The level is over."
        if bed not in BEDS:
            return False, "Choose a bed first (click A, B or C)."
        ok, key, msg = self.check_id(text)
        if not ok:
            return False, msg

        order = self.tree.level_order()          # run level order first
        bonus = order[-1]
        node, path = self.tree.search(key)
        amount = node.data
        self.water[bed] += amount
        parts = [f"Turn {self.turn}: can {key} poured {amount} into bed {bed} "
                 f"(path {path_text(path)})."]
        if key == bonus:
            for b in BEDS:
                if b != bed:
                    self.water[b] += 1
            self.bonus_used += 1
            parts.append("Bonus can! The other beds get +1.")
        else:
            parts.append(f"Bonus can was {bonus} (last in level order).")

        ok_del, case = self.tree.delete(key)      # delete the emptied can
        parts.append(f"Can {key} removed ({case}).")

        if self.turn in self.cfg["sun"]:          # sun after the bonus
            for b in BEDS:
                self.water[b] = max(0, self.water[b] - 1)
            parts.append("Sun after pour: every bed -1.")

        ev_turn, (k, w) = self.cfg["event"]
        if self.turn == ev_turn:                  # tree event
            ok_ins, ipath = self.tree.insert(k, w)
            if ok_ins:
                parts.append(f"Event: can {k} ({w} water) added via "
                             f"{path_text(ipath)}.")
            else:
                parts.append(f"Event: can {k} rejected (duplicate).")

        self.turn += 1
        if self.turn > self.turns:
            self.finished = True
            self.won = min(self.water.values()) >= self.goal
            if self.won:
                parts.append("Level complete!" if not self.last_level
                             else "You finished every level!")
            else:
                parts.append("Not enough water.")
        self.log.extend(parts)
        return True, " ".join(parts)

    def tidy_tree(self):
        """Power-up: AVL repair. Costs no turn, once per level."""
        if self.finished:
            return False, "The level is over."
        if not self.powerup_ready:
            return False, "Tidy Tree was already used this level."
        if not self.tree.unbalanced():
            return False, ("The tree is already balanced, so there is "
                           "nothing to repair. Power-up kept.")
        rotations = self.tree.rebalance()
        self.powerup_ready = False
        driest = min(BEDS, key=lambda b: self.water[b])
        self.water[driest] += 1
        msg = (f"Tidy Tree: {', '.join(rotations)}. Inorder is unchanged. "
               f"Bed {driest} gets +1 water.")
        self.log.append(msg)
        return True, msg
