"""Run with:  python test_bst.py   (no Pygame needed)"""
from itertools import product
from bst import BST
from garden import Garden, BEDS, LEVELS


def build():
    t = BST()
    for k in (40, 30, 50, 25, 35, 45, 60):
        t.insert(k, k * 10)
    return t


def test_page4_checks():
    t = build()
    assert t.preorder() == [40, 30, 25, 35, 50, 45, 60]
    assert t.inorder() == [25, 30, 35, 40, 45, 50, 60]
    assert t.postorder() == [25, 35, 30, 45, 60, 50, 40]
    assert t.level_order() == [40, 30, 50, 25, 35, 45, 60]
    node, path = t.search(45)
    assert node and path == [40, 50, 45]
    node, path = t.search(47)
    assert node is None and path == [40, 50, 45]
    r = t.report()
    assert (r["min"], r["max"], r["height"], r["root_bf"]) == (25, 60, 2, 0)


def test_one_step_at_a_time():
    t = build()
    ok, _ = t.insert(47, 470)                       # 1
    assert ok and t.search(47)[0] is t.search(45)[0].right and t.height() == 3
    ok, _ = t.insert(47, 999)                       # 2 duplicate
    assert not ok and t.size == 8 and t.search(47)[0].data == 470
    assert t.delete(25) == (True, "leaf")           # 3
    assert t.search(30)[0].left is None
    assert t.delete(30) == (True, "one child")      # 4
    assert t.search(40)[0].left.key == 35
    assert t.delete(40) == (True, "two children")   # 5
    assert t.root.key == 45 and t.search(50)[0].left.key == 47
    assert t.inorder() == [35, 45, 47, 50, 60]      # 6
    assert t.search(45)[0].data == 450              # data moved with key


def test_avl_repair():
    t = BST()
    for k in (10, 20, 30, 40, 50, 25):
        t.insert(k, 1)
    assert t.unbalanced()
    before = t.inorder()
    t.rebalance()
    assert not t.unbalanced() and t.inorder() == before


def play(garden, moves):
    for bed, key in moves:
        ok, msg = garden.pour(bed, str(key))
        if not ok:
            return False
    return True


def test_rules():
    g = Garden()
    ok, _ = g.pour("B", "60")                       # 60 is the bonus can
    assert ok and g.water == {"A": 2, "B": 5, "C": 2}
    assert g.tree.search(60)[0] is None             # emptied can deleted
    assert g.tree.search(47)[0] is not None         # event after turn 1
    assert g.bonus_can() == 47
    assert g.pour("A", "")[0] is False              # blank
    assert g.pour("A", "abc")[0] is False           # invalid
    assert g.pour("A", "60")[0] is False            # removed ID
    assert g.turn == 2                              # no turn lost
    assert g.pour(None, "47")[0] is False           # no bed chosen
    ok, _ = g.pour("A", "47")                       # bonus + evaporation
    assert ok and g.water == {"A": 3, "B": 5, "C": 2}


def test_game_is_winnable_and_losable():
    wins = losses = 0
    seen = set()

    def dfs(garden_moves):
        nonlocal wins, losses
        g = Garden()
        if not play(g, garden_moves):
            return
        if g.finished:
            wins += g.won
            losses += not g.won
            return
        for bed in BEDS:
            for key in g.tree.level_order():
                dfs(garden_moves + [(bed, key)])
    dfs([])
    assert wins > 0 and losses > 0
    print(f"  winning sequences: {wins}, losing sequences: {losses}")


def test_levels():
    g = Garden()
    assert (g.level, g.turns, g.goal) == (0, 4, 3)
    # win level 1 with a known sequence, then move on
    for bed, key in (("B", 60), ("A", 47), ("C", 45), ("C", 50)):
        assert g.pour(bed, str(key))[0]
    assert g.finished and g.won
    before = g.score()
    g.next_level()
    assert (g.level, g.turns, g.goal) == (1, 5, 4) and not g.finished
    assert g.water == {"A": 1, "B": 1, "C": 1} and g.carry == before
    g.won = True
    g.next_level()
    assert g.level == 2 and g.last_level
    assert g.tree.unbalanced()                    # level 3 starts lopsided
    assert g.tidy_tree()[0] and not g.tree.unbalanced()
    assert g.tidy_tree()[0] is False              # once per level
    g.reset()                                      # retry keeps the level
    assert g.level == 2 and g.powerup_ready and g.tree.unbalanced()
    g.new_game()
    assert g.level == 0 and g.carry == 0
    # a lost level
    for bed, key in (("A", 40), ("A", 30), ("A", 35), ("A", 25)):
        g.pour(bed, str(key))
    assert g.finished and not g.won


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
