# Cloud Garden - Group 7

A Pygame game where a **binary search tree** of watering cans controls every turn.

**Goal:** water beds A, B and C so each holds enough water (the goal of the level) when the turns run out. There are **3 levels**.

## Members and roles
| Member | Role |
|---|---|
| Anilynn Pangca | Game producer / team leader |
| Psalm Esther Nissi Waslo | Lead game programmer |
| Kent Sungahid | Gameplay and logic programmer |
| Jenica Vallente | Game designer and writer |
| Daisy Mantalaba | QA tester and documentation lead |

## Library setup and launch

**Requirements:** Python 3.8 or newer and the `pygame` library. The game runs offline.

**1. Get the files.** Download or clone the repository, then keep `game.py`, `bst.py` and `garden.py` together in the same folder.

**2. Open a terminal in that folder.**
- Windows: open the folder, click the address bar, type `cmd`, press Enter.
- Or in VS Code: File > Open Folder, then Terminal > New Terminal.

**3. Install Pygame (one time only).**
```
pip install pygame
```
If `pip` is not found, use `python -m pip install pygame` (Windows) or `python3 -m pip install pygame` (macOS/Linux).

**4. Run the game.**
```
python game.py
```
On macOS/Linux, or if `python` does not work, use `python3 game.py`. On Windows you can also use `py game.py`.

**5. Play.** Type your name on the title screen and press Start Game.

**Optional: run the tree tests** (no Pygame needed):
```
python test_bst.py
```
All lines should print `PASS`.

**Troubleshooting**
- `ModuleNotFoundError: No module named 'pygame'` means step 3 was skipped or used a different Python. Run `python -m pip install pygame` and try again.
- `Failed to build 'pygame'` or `No module named 'distutils.msvccompiler'` (common on Python 3.14): pygame has no ready-made install for that Python version. Install the compatible fork instead, which works with the same `import pygame` code:
  ```
  python -m pip install pygame-ce
  ```
  If that also fails, install Python 3.12 or 3.13 from python.org (tick "Add python.exe to PATH") and run `py -3.13 -m pip install pygame` then `py -3.13 game.py`.
- `No such file or directory` means the terminal is not in the game folder. Use `cd` to go into the folder that contains `game.py`.

## Files
- `bst.py` - tree operations only (insert, search, delete, traversals, report, AVL)
- `garden.py` - game rules (turns, pouring, evaporation, bonus can, power-up)
- `game.py` - Pygame window, input and drawing

## Controls
Follow the three step pills at the top of the window:
1. **Pick a bed** - click it, or press A / B / C / Tab.
2. **Pick a can** - click it in the tree, or type its ID.
3. **Pour** - click Pour, or press Enter / Space.

**Search** shows a can's path for free (no turn). **Tidy Tree** is a once-per-level AVL power-up. **Restart / Replay** restores the starting tree. **H** opens Help and **Details (T)** shows the four traversals and tree details.

## Levels
| Level | Name | Turns | Goal per bed | Sun after turns | Event |
|---|---|---|---|---|---|
| 1 | Sunny Start | 4 | 3+ | 2, 4 | can 47 (2 water) after turn 1 |
| 2 | Busy Orchard | 5 | 4+ | 2, 4 | can 55 (3 water) after turn 2 |
| 3 | Wobbly Tree | 5 | 4+ | 2, 4 | can 65 (3 water) after turn 1; the tree starts lopsided |

Win a level to unlock the next one. Your score carries over. Losing lets you try the level again with its starting tree. Finishing level 3 offers Play again from level 1.

## Rules
- Beds start with 1 water. One can per turn goes into one bed.
- After the sun turns of the level every bed loses 1 (minimum 0).
- **Win a level:** every bed ends at or above the goal. **Lose:** any bed ends below it.
- Blank and removed (already used) IDs are rejected and cost no turn.

## Tree operations
Level 1 start tree (insert order): 40, 30, 50, 25, 35, 45, 60 (key = can ID, data = water units). Levels 2 and 3 use other trees (see `garden.py`).
Node = key, data, left, right (None = empty). Left keys are smaller, right keys larger, duplicates rejected.
Search compares one key at a time and shows the path. Delete handles leaf, one child, and two children (inorder successor).
Traversals: preorder, inorder, postorder (recursion) and level order (FIFO queue). Report: min, max, height, root balance factor, edges.

## Three gameplay changes
1. **Used cans leave the tree; a new can is inserted after a set turn** (level 1: can 47 with 2 water after turn 1).
2. **Level-order bonus can:** before each pour the last can in level order is the bonus can. It gives the chosen bed its full water and every other bed +1, applied before evaporation.
3. **Tidy Tree power-up (our own):** AVL rotations repair an unbalanced tree and the driest bed gets +1 water. Once per level, no turn cost.

## Screenshots
(title, game before/after a tree change, final result).

<img width="1382" height="932" alt="Screenshot 2026-12-20 142910" src="https://github.com/user-attachments/assets/6388eb0f-d681-4bdd-9fd0-8bbdddb1420f" />
<img width="1372" height="936" alt="Screenshot 2026-12-20 142924" src="https://github.com/user-attachments/assets/cbae8de3-2194-43cd-b33e-7eb2bfa50ce2" />
<img width="1372" height="947" alt="Screenshot 2026-12-20 142942" src="https://github.com/user-attachments/assets/df912b44-bf62-4e8c-868a-3f97734f382f" />
<img width="1367" height="936" alt="Screenshot 2026-12-20 143051" src="https://github.com/user-attachments/assets/9e80c96b-330f-423a-b7c5-cef64a49d83a" />


