"""game.py - Cloud Garden (Group 7), cute Pygame interface.

Run:  pip install pygame   then   python game.py
Tree logic lives in bst.py, game rules in garden.py, drawing/input here.

3 levels. Easy navigation: follow the instruction bar at the top.
  1 pick a bed (click it, or press A / B / C / Tab)
  2 pick a can (click it in the tree, or type its ID)
  3 press Pour (button, Enter or Space)
Other keys: H = help, T = tree details. Search is free (no turn).
"""
import math
import sys
import pygame

from garden import Garden, BEDS, LEVELS

W, H = 1100, 720
INK = (84, 60, 120)
WHITE = (255, 255, 255)
PINK, PINK_D = (255, 176, 205), (236, 112, 160)
LAV, LAV_D = (226, 214, 250), (165, 135, 220)
MINT, MINT_D = (170, 232, 200), (80, 185, 135)
BUTTER, GOLD = (255, 238, 160), (245, 185, 40)
DROP, RED = (100, 165, 240), (214, 80, 100)
CARD, SHADOW = (255, 249, 253), (226, 208, 238)
LEAF = (110, 200, 130)

BED_RECTS = {b: pygame.Rect(20 + i * 360, 442, 340, 108)
             for i, b in enumerate(BEDS)}
TREE_AREA = pygame.Rect(20, 134, 1060, 300)
BANNER_RECT = pygame.Rect(20, 82, 1060, 44)
MSG_RECT = pygame.Rect(20, 558, 1060, 70)
INPUT_RECT = pygame.Rect(20, 640, 130, 44)
POUR_RECT = pygame.Rect(160, 640, 250, 44)
SEARCH_RECT = pygame.Rect(425, 640, 110, 44)
TIDY_RECT = pygame.Rect(545, 640, 140, 44)
DETAILS_RECT = pygame.Rect(695, 640, 120, 44)
HELP_RECT = pygame.Rect(825, 640, 100, 44)
RESTART_RECT = pygame.Rect(935, 640, 145, 44)
START_RECT = pygame.Rect(W // 2 - 110, 420, 220, 54)
REPLAY_RECT = pygame.Rect(W // 2 - 230, 580, 200, 52)
QUIT_RECT = pygame.Rect(W // 2 + 30, 580, 200, 52)


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Cloud Garden - BST Game (Group 7)")
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()
        self.f_title = pygame.font.Font(None, 64)
        self.f_big = pygame.font.Font(None, 36)
        self.f_mid = pygame.font.Font(None, 28)
        self.f_small = pygame.font.Font(None, 23)
        self.f_tiny = pygame.font.Font(None, 19)
        self.bg = self.make_bg()
        self.garden = Garden()
        self.scene = "title"
        self.overlay = None
        self.name_text = ""
        self.title_msg = ""
        self.id_text = ""
        self.bed = None
        self.msg, self.msg_bad = "", False
        self.anim_bed, self.anim_t = None, 0
        self.node_pos = {}
        self.mouse = (0, 0)
        self.tick = 0
        self.running = True
        self.clouds = [[80, 40, 0.3, 1.0], [560, 22, 0.2, 0.7],
                       [930, 45, 0.25, 0.9]]

    # ---------------------------------------------------------- helpers
    def make_bg(self):
        s = pygame.Surface((W, H))
        a, b = (255, 230, 242), (214, 232, 255)
        for y in range(H):
            t = y / H
            pygame.draw.line(s, tuple(int(a[i] * (1 - t) + b[i] * t)
                                      for i in range(3)), (0, y), (W, y))
        return s

    def text(self, s, font, color, pos, center=False, right=False):
        img = font.render(s, True, color)
        r = img.get_rect()
        if center:
            r.center = pos
        elif right:
            r.topright = pos
        else:
            r.topleft = pos
        self.screen.blit(img, r)
        return r

    def wrap(self, s, font, width):
        lines, line = [], ""
        for word in s.split():
            test = (line + " " + word).strip()
            if font.size(test)[0] <= width:
                line = test
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
        return lines

    def card(self, rect, fill=CARD, border=None, bw=3, radius=18):
        pygame.draw.rect(self.screen, SHADOW, rect.move(0, 4),
                         border_radius=radius)
        pygame.draw.rect(self.screen, fill, rect, border_radius=radius)
        if border:
            pygame.draw.rect(self.screen, border, rect, bw,
                             border_radius=radius)

    def button(self, rect, label, enabled=True, color=LAV_D):
        c = color if enabled else (200, 195, 210)
        if enabled and rect.collidepoint(self.mouse):
            c = tuple(min(255, v + 25) for v in c)
        pygame.draw.rect(self.screen, SHADOW, rect.move(0, 3), border_radius=14)
        pygame.draw.rect(self.screen, c, rect, border_radius=14)
        self.text(label, self.f_small, WHITE, rect.center, center=True)

    def say(self, s, bad=False):
        self.msg, self.msg_bad = s, bad

    def cloud(self, x, y, s=1.0):
        for dx, dy, r in ((0, 0, 24), (26, -10, 30), (56, 0, 24), (28, 8, 26)):
            pygame.draw.circle(self.screen, WHITE,
                               (int(x + dx * s), int(y + dy * s)), int(r * s))

    def face(self, cx, cy, r, mood="happy"):
        e = max(2, r // 5)
        pygame.draw.circle(self.screen, INK, (cx - r // 3, cy - r // 8), e)
        pygame.draw.circle(self.screen, INK, (cx + r // 3, cy - r // 8), e)
        for sx in (-1, 1):
            pygame.draw.circle(self.screen, (255, 150, 180),
                               (cx + sx * r // 2 + sx, cy + r // 5),
                               max(2, r // 5))
        pts = []
        for i in range(9):
            x = cx - r // 4 + i * (r // 2) / 8
            s = math.sin(math.pi * i / 8) * r / 6
            y = cy + r // 5 + s if mood == "happy" else cy + r // 2.6 - s
            pts.append((x, y))
        pygame.draw.lines(self.screen, INK, False, pts, 2)

    def drop(self, x, y, size=6, color=DROP):
        pygame.draw.circle(self.screen, color, (x, y + 2), size)
        pygame.draw.polygon(self.screen, color,
                            [(x - size + 1, y), (x + size - 1, y),
                             (x, y - size - 4)])

    def plant(self, cx, cy, bloom, pop=1.0):
        pygame.draw.line(self.screen, LEAF, (cx, cy + 6), (cx, cy + 40), 5)
        pygame.draw.circle(self.screen, LEAF, (cx - 10, cy + 28), 7)
        pygame.draw.circle(self.screen, LEAF, (cx + 10, cy + 22), 7)
        if bloom:
            for k in range(6):
                a = k * math.pi / 3
                pygame.draw.circle(self.screen, PINK,
                                   (int(cx + math.cos(a) * 19 * pop),
                                    int(cy + math.sin(a) * 19 * pop)),
                                   max(3, int(12 * pop)))
            pygame.draw.circle(self.screen, BUTTER, (cx, cy),
                               max(4, int(15 * pop)))
            self.face(cx, cy, max(6, int(14 * pop)), "happy")
        else:
            pygame.draw.circle(self.screen, MINT, (cx, cy), 14)
            self.face(cx, cy, 14, "sad")

    # ---------------------------------------------------------- events
    def handle(self, e):
        if e.type == pygame.QUIT:
            self.running = False
        elif e.type == pygame.MOUSEMOTION:
            self.mouse = e.pos
        elif self.overlay:
            if e.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self.overlay = None
        elif self.scene == "title":
            self.title_event(e)
        elif self.scene == "play":
            self.play_event(e)
        else:
            self.end_event(e)

    def title_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_RETURN:
                self.start_game()
            elif e.key == pygame.K_BACKSPACE:
                self.name_text = self.name_text[:-1]
            elif e.unicode and e.unicode.isprintable() and len(self.name_text) < 16:
                self.name_text += e.unicode
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if START_RECT.collidepoint(e.pos):
                self.start_game()

    def start_game(self):
        name = self.name_text.strip()
        if not name:
            self.title_msg = "Please type your name first!"
            return
        self.garden.player = name
        self.new_round("new")
        self.scene = "play"

    def new_round(self, mode="retry"):
        """mode: 'new' = level 1 and score 0, 'next' = next level,
        'retry' = restart the current level with its starting tree."""
        if mode == "new":
            self.garden.new_game()
        elif mode == "next":
            self.garden.next_level()
        else:
            self.garden.reset()
        g = self.garden
        self.id_text, self.bed, self.anim_bed = "", None, None
        self.say(f"Level {g.level + 1}: {g.cfg['name']}. {g.turns} turns, "
                 f"every bed needs {g.goal}+ water. {g.cfg['hint']}")

    def play_event(self, e):
        if e.type == pygame.KEYDOWN:
            ch = (e.unicode or "").lower()
            if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.do_pour()
            elif e.key == pygame.K_BACKSPACE:
                self.id_text = self.id_text[:-1]
            elif e.key == pygame.K_TAB:
                i = BEDS.index(self.bed) if self.bed else -1
                self.bed = BEDS[(i + 1) % len(BEDS)]
            elif ch in ("a", "b", "c"):
                self.bed = ch.upper()
            elif ch == "h":
                self.overlay = "help"
            elif ch == "t":
                self.overlay = "details"
            elif ch.isdigit() and len(self.id_text) < 6:
                self.id_text += ch
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            p = e.pos
            for b, r in BED_RECTS.items():
                if r.collidepoint(p):
                    self.bed = b
            for key, (x, y) in self.node_pos.items():
                if (p[0] - x) ** 2 + (p[1] - y) ** 2 <= 26 ** 2:
                    self.id_text = str(key)
            if POUR_RECT.collidepoint(p):
                self.do_pour()
            elif SEARCH_RECT.collidepoint(p):
                ok, m = self.garden.search_only(self.id_text)
                self.say(m, not ok)
            elif TIDY_RECT.collidepoint(p):
                ok, m = self.garden.tidy_tree()
                self.say(m, not ok)
            elif HELP_RECT.collidepoint(p):
                self.overlay = "help"
            elif RESTART_RECT.collidepoint(p):
                self.new_round("retry")
            elif DETAILS_RECT.collidepoint(p):
                self.overlay = "details"

    def do_pour(self):
        if self.anim_bed or self.garden.finished:
            return
        bed = self.bed
        ok, m = self.garden.pour(bed, self.id_text)
        self.say(m, not ok)
        if ok:
            self.anim_bed, self.anim_t = bed, 0
            self.id_text, self.bed = "", None

    def end_primary(self):
        g = self.garden
        if g.won and not g.last_level:
            self.new_round("next")
        elif g.won:
            self.new_round("new")
        else:
            self.new_round("retry")
        self.scene = "play"

    def end_event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if REPLAY_RECT.collidepoint(e.pos):
                self.end_primary()
            elif QUIT_RECT.collidepoint(e.pos):
                self.running = False
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
            self.end_primary()

    # ---------------------------------------------------------- drawing
    def sky(self):
        self.screen.blit(self.bg, (0, 0))
        for c in self.clouds:
            c[0] = (c[0] + c[2]) % (W + 200)
            self.cloud(c[0] - 100, c[1], c[3])

    def draw_bed(self, b):
        g = self.garden
        r = BED_RECTS[b]
        hover = r.collidepoint(self.mouse)
        chosen = self.bed == b
        pulse = self.step_no() == 1 and (self.tick // 25) % 2 == 0
        self.card(r, CARD, PINK_D if (chosen or pulse) else
                  (LAV_D if hover else None), 4 if chosen or pulse else 3)
        w = g.water[b]
        self.text(f"Bed {b}" + ("  - chosen!" if chosen else ""), self.f_big,
                  PINK_D if chosen else INK, (r.x + 14, r.y + 8))
        self.text(f"water {w}  |  goal {g.goal}+", self.f_small, INK,
                  (r.x + 14, r.y + 40))
        for u in range(min(w, 8)):
            self.drop(r.x + 20 + u * 19, r.y + 86)
        if w > 8:
            self.text("+", self.f_small, INK, (r.x + 20 + 8 * 19, r.y + 76))
        pop = min(1.0, self.anim_t / 40) if self.anim_bed == b else 1.0
        px, py = r.right - 52, r.y + 36
        self.plant(px, py, w >= g.goal, pop)
        if self.anim_bed == b:
            for k in range(16):                     # rain
                x = r.x + 14 + k * 19
                y = r.y + 4 + ((self.anim_t * 7 + k * 31) % 92)
                pygame.draw.line(self.screen, DROP, (x, y), (x - 3, y + 10), 2)
            if w >= g.goal:                          # sparkles
                for k in range(6):
                    a = k * math.pi / 3
                    d = 20 + self.anim_t
                    pygame.draw.circle(self.screen, GOLD,
                                       (int(px + math.cos(a) * d),
                                        int(py + math.sin(a) * d)), 3)

    def step_no(self):
        if self.bed is None:
            return 1
        return 2 if not self.id_text.strip() else 3

    def layout_tree(self):
        nodes = []

        def walk(n, d):
            if n is None:
                return
            walk(n.left, d + 1)
            nodes.append((n, d))
            walk(n.right, d + 1)
        walk(self.garden.tree.root, 0)
        self.node_pos = {}
        if not nodes:
            return
        max_d = max(d for _, d in nodes)
        step = TREE_AREA.w / len(nodes)
        lh = max(34, min(70, (TREE_AREA.h - 156) / max(max_d, 1)))
        for i, (n, d) in enumerate(nodes):
            self.node_pos[n.key] = (int(TREE_AREA.x + step * (i + 0.5)),
                                    int(TREE_AREA.y + 76 + d * lh))

    def draw_tree(self):
        g = self.garden
        pulse = self.step_no() == 2 and (self.tick // 25) % 2 == 0
        self.card(TREE_AREA, CARD, PINK_D if pulse else None, 4)
        self.text("The Can Tree", self.f_big, INK,
                  (TREE_AREA.x + 16, TREE_AREA.y + 10))
        self.text("gold ring = bonus can   |   yellow = search path   |   "
                  "drop = water units", self.f_tiny, LAV_D,
                  (TREE_AREA.right - 16, TREE_AREA.y + 18), right=True)
        self.layout_tree()
        path, bonus = set(g.last_path), g.bonus_can()

        def edges(n):
            if n is None:
                return
            for c in (n.left, n.right):
                if c is not None:
                    pygame.draw.line(self.screen, LAV_D, self.node_pos[n.key],
                                     self.node_pos[c.key], 3)
                    edges(c)
        edges(g.tree.root)

        def nodes(n):
            if n is None:
                return
            x, y = self.node_pos[n.key]
            hov = (self.mouse[0] - x) ** 2 + (self.mouse[1] - y) ** 2 <= 676
            pygame.draw.circle(self.screen, BUTTER if n.key in path else LAV,
                               (x, y), 25)
            pygame.draw.circle(self.screen, LAV_D, (x, y), 25, 3)
            if hov:
                pygame.draw.circle(self.screen, PINK_D, (x, y), 30, 3)
            if self.id_text.strip() == str(n.key):
                pygame.draw.circle(self.screen, MINT_D, (x, y), 30, 4)
            if n.key == bonus:
                pygame.draw.circle(self.screen, GOLD, (x, y), 33, 3)
                pill = pygame.Rect(0, 0, 62, 18)
                pill.center = (x, y - 46)
                pygame.draw.rect(self.screen, GOLD, pill, border_radius=9)
                self.text("BONUS", self.f_tiny, WHITE, pill.center, center=True)
            self.text(str(n.key), self.f_mid, INK, (x, y), center=True)
            self.drop(x - 9, y + 44, 5)
            self.text(str(n.data), self.f_small, DROP, (x + 2, y + 36))
            nodes(n.left)
            nodes(n.right)
        nodes(g.tree.root)
        r = g.tree.report()
        line = (f"min {r['min']}   max {r['max']}   height {r['height']}   "
                f"root BF {r['root_bf']}   nodes {r['nodes']}   "
                f"edges {r['edges']}   |   ")
        rr = self.text(line, self.f_small, INK,
                       (TREE_AREA.x + 16, TREE_AREA.bottom - 30))
        if r["unbalanced"]:
            self.text("lopsided at " + ", ".join(map(str, r["unbalanced"])) +
                      " - try Tidy Tree", self.f_small, RED, (rr.right, rr.y))
        else:
            self.text("balanced", self.f_small, MINT_D, (rr.right, rr.y))

    def draw_banner(self):
        step = self.step_no()
        g = self.garden
        if self.anim_bed:
            txt, n, fill = "Watering the garden...", "*", LAV_D
        elif step == 1:
            txt, n, fill = ("Click a bed to water  (or press A, B or C)", "1",
                            PINK_D)
        elif step == 2:
            txt, n, fill = (f"Bed {self.bed} chosen. Now click a can in the "
                            f"tree", "2", PINK_D)
        else:
            txt, n, fill = (f"Ready! Press the green Pour button to pour can "
                            f"{self.id_text.strip()} into bed {self.bed}",
                            "3", MINT_D)
        pygame.draw.rect(self.screen, fill, BANNER_RECT, border_radius=22)
        c = (BANNER_RECT.x + 26, BANNER_RECT.centery)
        pygame.draw.circle(self.screen, WHITE, c, 15)
        self.text(n, self.f_mid, fill, c, center=True)
        self.text(txt, self.f_big, WHITE, (BANNER_RECT.x + 54,
                                           BANNER_RECT.centery - 11))

    def draw_play(self):
        g = self.garden
        self.sky()
        self.cloud(24, 40, 0.5)
        self.text("Cloud Garden", self.f_title, INK, (80, 14))
        chips = [f"Player: {g.player}",
                 f"Level {g.level + 1} / {len(LEVELS)}",
                 f"Turn {min(g.turn, g.turns)} / {g.turns}",
                 f"Score {g.score()}"]
        x = W - 20
        for c in reversed(chips):
            w = self.f_small.size(c)[0] + 24
            r = pygame.Rect(x - w, 20, w, 34)
            pygame.draw.rect(self.screen, WHITE, r, border_radius=17)
            self.text(c, self.f_small, INK, r.center, center=True)
            x -= w + 10
        self.text(f"{g.cfg['name']}: all 3 beds {g.goal}+ water after "
                  f"{g.turns} turns",
                  self.f_small, INK, (82, 58))
        self.draw_banner()
        self.draw_tree()
        for b in BEDS:
            self.draw_bed(b)
        # message strip
        self.card(MSG_RECT, WHITE, LAV_D, 3)
        bob = int(3 * math.sin(self.tick / 15))
        cy = MSG_RECT.centery + bob
        pygame.draw.circle(self.screen, LAV, (MSG_RECT.x + 38, cy), 22)
        self.face(MSG_RECT.x + 38, cy, 20, "sad" if self.msg_bad else "happy")
        font = self.f_tiny if len(self.msg) > 120 else self.f_small
        lh = 17 if font is self.f_tiny else 22
        lines = self.wrap(self.msg, font, 960)[:3]
        yy = MSG_RECT.centery - len(lines) * lh // 2
        for ln in lines:
            self.text(ln, font, RED if self.msg_bad else INK,
                      (MSG_RECT.x + 76, yy))
            yy += lh
        # action bar
        self.card(INPUT_RECT, WHITE, LAV_D, 3, 14)
        if not self.id_text:
            self.text("Can ID", self.f_small, (190, 175, 215),
                      (INPUT_RECT.x + 14, INPUT_RECT.y + 13))
        cur = "|" if (self.tick // 30) % 2 == 0 else ""
        self.text(self.id_text + cur, self.f_mid, INK,
                  (INPUT_RECT.x + 14, INPUT_RECT.y + 11))
        busy = self.anim_bed is not None or g.finished
        if self.step_no() == 3 and not busy and (self.tick // 25) % 2 == 0:
            pygame.draw.rect(self.screen, PINK_D, POUR_RECT.inflate(10, 10),
                             4, border_radius=18)
        self.button(POUR_RECT, f"Pour into {self.bed or '?'}", not busy, MINT_D)
        self.button(SEARCH_RECT, "Search")
        self.button(TIDY_RECT, "Tidy Tree", g.powerup_ready, PINK_D)
        self.button(DETAILS_RECT, "Details (T)", True, MINT_D)
        self.button(HELP_RECT, "Help (H)")
        self.button(RESTART_RECT, "Restart", True, (190, 150, 120))

    def draw_details(self):
        g, t = self.garden, self.garden.tree
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((84, 60, 120, 120))
        self.screen.blit(veil, (0, 0))
        r = pygame.Rect(150, 70, 800, 580)
        self.card(r, WHITE, MINT_D, 4, 24)
        self.text("Tree details", self.f_title, INK, (W // 2, 110), center=True)
        y = 160
        for label, vals in (("Preorder", t.preorder()), ("Inorder", t.inorder()),
                            ("Postorder", t.postorder()),
                            ("Level order", t.level_order())):
            self.text(label, self.f_mid, INK, (190, y))
            self.text(" ".join(map(str, vals)) or "-", self.f_mid, LAV_D,
                      (340, y))
            y += 34
        y += 10
        rep = t.report()
        self.text(f"min {rep['min']}   max {rep['max']}   height "
                  f"{rep['height']}   root BF {rep['root_bf']}   nodes "
                  f"{rep['nodes']}   edges {rep['edges']}", self.f_mid, INK,
                  (190, y))
        y += 34
        if rep["unbalanced"]:
            self.text("Lopsided at " + ", ".join(map(str, rep["unbalanced"])) +
                      ". Use Tidy Tree to repair it.", self.f_mid, RED, (190, y))
        else:
            self.text("The tree is nicely balanced.", self.f_mid, MINT_D,
                      (190, y))
        y += 44
        bc = g.bonus_can()
        if bc is not None and not g.finished:
            self.text(f"Bonus can: {bc} (last in level order)", self.f_mid, INK,
                      (190, y))
            y += 40
        self.text("Recent events", self.f_mid, INK, (190, y))
        y += 30
        for entry in g.log[-4:]:
            for ln in self.wrap(entry, self.f_tiny, 720)[:2]:
                self.text(ln, self.f_tiny, LAV_D, (190, y))
                y += 17
        self.text("click anywhere or press any key to close", self.f_small,
                  PINK_D, (W // 2, 622), center=True)

    def draw_title(self):
        self.sky()
        bob = int(6 * math.sin(self.tick / 20))
        self.cloud(W // 2 - 56, 100 + bob, 2.0)
        self.face(W // 2, 118 + bob, 40)
        x = W // 2 - self.f_title.size("Cloud Garden")[0] // 2
        cols = (PINK_D, LAV_D, MINT_D, GOLD, DROP)
        for i, ch in enumerate("Cloud Garden"):
            r = self.text(ch, self.f_title, cols[i % 5], (x, 205))
            x = r.right
        self.text("A binary search tree decides every turn  |  Group 7",
                  self.f_mid, INK, (W // 2, 275), center=True)
        for i, line in enumerate((
                "Water the beds with cans from the tree. Give every bed "
                "enough water before the turns run out.",
                "Watch for the sun, and for the golden BONUS can! "
                f"{len(LEVELS)} levels to grow.")):
            self.text(line, self.f_small, INK, (W // 2, 315 + i * 26),
                      center=True)
        self.text("Your name:", self.f_mid, INK, (W // 2, 385), center=True)
        self.button(START_RECT, "Start Game", True, MINT_D)
        nb = pygame.Rect(W // 2 - 150, 366, 300, 40)
        self.card(nb, WHITE, LAV_D, 3, 14)
        cur = "|" if (self.tick // 30) % 2 == 0 else ""
        self.text(self.name_text + cur, self.f_mid, INK, (nb.x + 14, nb.y + 10))
        if self.title_msg:
            self.text(self.title_msg, self.f_small, RED, (W // 2, 500),
                      center=True)
        self.text("Tip: press H in the game any time for help.", self.f_small,
                  INK, (W // 2, 540), center=True)

    def draw_help(self):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((84, 60, 120, 120))
        self.screen.blit(veil, (0, 0))
        r = pygame.Rect(200, 90, 700, 540)
        self.card(r, WHITE, PINK_D, 4, 24)
        self.text("How to play", self.f_title, INK, (W // 2, 130), center=True)
        g = self.garden
        ev_turn, (ev_key, _) = g.cfg["event"]
        sun = " and ".join(str(t) for t in g.cfg["sun"])
        lines = ("1. Pick a bed: click it, or press A, B, C or Tab.",
                 "2. Pick a can: click it in the tree, or type its ID.",
                 "3. Pour: press the Pour button, Enter or Space.",
                 "",
                 f"Level {g.level + 1}: end with {g.goal}+ water in every bed "
                 f"after {g.turns} turns.",
                 f"After turns {sun} the sun dries every bed by 1.",
                 f"A used can leaves the tree. After turn {ev_turn} can "
                 f"{ev_key} appears.",
                 "BONUS can (gold ring, last in level order): the chosen bed "
                 "gets its full water",
                 "and every other bed gets +1.",
                 "Search shows a can's path for free. Tidy Tree (once a "
                 "level) fixes a lopsided tree",
                 "with AVL rotations and gives the driest bed +1.",
                 "",
                 "Keys: H help   T tree details   Tab next bed")
        for i, line in enumerate(lines):
            self.text(line, self.f_small, INK, (W // 2, 190 + i * 28),
                      center=True)
        self.text("click anywhere or press any key to close", self.f_small,
                  PINK_D, (W // 2, 595), center=True)

    def draw_end(self):
        g = self.garden
        self.sky()
        if g.won:
            for i in range(40):
                x = (i * 97) % W
                y = (self.tick * 2 + i * 53) % H
                pygame.draw.circle(self.screen, (PINK, MINT, BUTTER, LAV_D)[i % 4],
                                   (x, y), 5)
        if g.won and g.last_level:
            head = "You finished every level!"
        elif g.won:
            head = f"Level {g.level + 1} complete!"
        else:
            head = "Oh no, not enough water this time"
        self.text(head, self.f_title, MINT_D if g.won else RED, (W // 2, 105),
                  center=True)
        self.text(f"Player: {g.player}     Level {g.level + 1} of "
                  f"{len(LEVELS)}: {g.cfg['name']}     Score: {g.score()}",
                  self.f_big, INK, (W // 2, 165), center=True)
        self.text(f"Final water levels (goal {g.goal}+):  " + g.result_text(),
                  self.f_big, INK, (W // 2, 210), center=True)
        for i, b in enumerate(BEDS):
            cx = W // 2 - 230 + i * 230
            self.card(pygame.Rect(cx - 90, 255, 180, 130))
            self.text(f"Bed {b}: {g.water[b]}", self.f_mid, INK, (cx, 370),
                      center=True)
            self.plant(cx, 295, g.water[b] >= g.goal)
        self.text("Cans left (inorder): " +
                  (" ".join(map(str, g.tree.inorder())) or "none"),
                  self.f_small, INK, (W // 2, 425), center=True)
        self.text(f"Bonus cans used: {g.bonus_used}    Tidy Tree "
                  f"{'ready' if g.powerup_ready else 'used'}", self.f_small,
                  INK, (W // 2, 455), center=True)
        if g.won and not g.last_level:
            label = "Next level"
            note = (f"Next up: level {g.level + 2}, "
                    f"{LEVELS[g.level + 1]['name']}.")
        elif g.won:
            label = "Play again"
            note = "Play again starts over from level 1 with a fresh score."
        else:
            label = "Try again"
            note = "Try again restores this level's starting tree."
        self.button(REPLAY_RECT, label, True, MINT_D)
        self.button(QUIT_RECT, "Quit", True, PINK_D)
        self.text(note, self.f_small, INK, (W // 2, 660), center=True)

    # ---------------------------------------------------------- loop
    def update_cursor(self):
        hot = False
        if self.scene == "play" and not self.overlay:
            rects = list(BED_RECTS.values()) + [
                POUR_RECT, SEARCH_RECT, TIDY_RECT, HELP_RECT, RESTART_RECT,
                DETAILS_RECT]
            hot = any(r.collidepoint(self.mouse) for r in rects) or any(
                (self.mouse[0] - x) ** 2 + (self.mouse[1] - y) ** 2 <= 676
                for x, y in self.node_pos.values())
        elif self.scene == "title":
            hot = START_RECT.collidepoint(self.mouse)
        elif self.scene == "end":
            hot = (REPLAY_RECT.collidepoint(self.mouse)
                   or QUIT_RECT.collidepoint(self.mouse))
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hot
                                    else pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass

    def step(self):
        self.tick += 1
        if self.anim_bed:
            self.anim_t += 1
            if self.anim_t > 45:
                self.anim_bed = None
        if self.scene == "play" and self.garden.finished and not self.anim_bed:
            self.scene = "end"

    def draw(self):
        {"title": self.draw_title, "play": self.draw_play,
         "end": self.draw_end}[self.scene]()
        if self.overlay == "help":
            self.draw_help()
        elif self.overlay == "details":
            self.draw_details()
        self.update_cursor()
        pygame.display.flip()

    def run(self):
        while self.running:
            for e in pygame.event.get():
                self.handle(e)
            self.step()
            self.draw()
            self.clock.tick(60)
        pygame.quit()


if __name__ == "__main__":
    App().run()
    sys.exit()
