"""bst.py - Binary search tree for Cloud Garden.

Tree operations only: no gameplay and no Pygame code in this file.
Key = can ID (int), data = water units carried by that can.
A missing child is None. Height of an empty tree is -1, of a leaf is 0.
"""
from collections import deque


class Node:
    def __init__(self, key, data):
        self.key = key        # can ID
        self.data = data      # water units
        self.left = None
        self.right = None


def height(node):
    if node is None:
        return -1
    return 1 + max(height(node.left), height(node.right))


def balance_factor(node):
    """BF = height(left subtree) - height(right subtree)."""
    if node is None:
        return 0
    return height(node.left) - height(node.right)


def rotate_right(y):
    x = y.left
    y.left = x.right
    x.right = y
    return x


def rotate_left(x):
    y = x.right
    x.right = y.left
    y.left = x
    return y


class BST:
    def __init__(self):
        self.root = None
        self.size = 0

    # ---------- insert ----------
    def insert(self, key, data):
        """Insert a record. Returns (ok, path). Duplicates are rejected
        and the existing record is left unchanged."""
        if self.root is None:
            self.root = Node(key, data)
            self.size = 1
            return True, [key]
        path = []
        cur = self.root
        while True:
            path.append(cur.key)
            if key == cur.key:
                return False, path            # duplicate: reject
            if key < cur.key:
                if cur.left is None:
                    cur.left = Node(key, data)
                    break
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = Node(key, data)
                    break
                cur = cur.right
        self.size += 1
        path.append(key)
        return True, path

    # ---------- search ----------
    def search(self, key):
        """Compare one key at a time. Returns (node or None, path).
        Stops at a match or at an empty link."""
        path = []
        cur = self.root
        while cur is not None:
            path.append(cur.key)
            if key == cur.key:
                return cur, path
            cur = cur.left if key < cur.key else cur.right
        return None, path

    # ---------- delete ----------
    def delete(self, key):
        """Returns (ok, case). case is 'leaf', 'one child', 'two children'
        or 'missing'. Two children: copy the inorder successor (smallest
        key in the right subtree, with its data) into the node, then remove
        the old copy of the successor."""
        node, _ = self.search(key)
        if node is None:
            return False, "missing"
        if node.left and node.right:
            case = "two children"
        elif node.left or node.right:
            case = "one child"
        else:
            case = "leaf"
        self.root = self._delete(self.root, key)
        self.size -= 1
        return True, case

    def _delete(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            succ = node.right
            while succ.left is not None:
                succ = succ.left
            node.key, node.data = succ.key, succ.data
            node.right = self._delete(node.right, succ.key)
        return node

    # ---------- traversals ----------
    def preorder(self):
        out = []

        def walk(n):
            if n:
                out.append(n.key)
                walk(n.left)
                walk(n.right)
        walk(self.root)
        return out

    def inorder(self):
        out = []

        def walk(n):
            if n:
                walk(n.left)
                out.append(n.key)
                walk(n.right)
        walk(self.root)
        return out

    def postorder(self):
        out = []

        def walk(n):
            if n:
                walk(n.left)
                walk(n.right)
                out.append(n.key)
        walk(self.root)
        return out

    def level_order(self):
        """Breadth-first search with a FIFO queue."""
        out = []
        if self.root is None:
            return out
        q = deque([self.root])
        while q:
            n = q.popleft()
            out.append(n.key)
            if n.left:
                q.append(n.left)
            if n.right:
                q.append(n.right)
        return out

    # ---------- tree report ----------
    def minimum(self):
        cur = self.root
        if cur is None:
            return None
        while cur.left:
            cur = cur.left
        return cur.key

    def maximum(self):
        cur = self.root
        if cur is None:
            return None
        while cur.right:
            cur = cur.right
        return cur.key

    def height(self):
        return height(self.root)

    def root_bf(self):
        return balance_factor(self.root)

    def edges(self):
        return max(self.size - 1, 0)

    def unbalanced(self):
        """Keys of nodes whose balance factor is outside -1..1."""
        bad = []

        def walk(n):
            if n:
                walk(n.left)
                if abs(balance_factor(n)) > 1:
                    bad.append(n.key)
                walk(n.right)
        walk(self.root)
        return bad

    def report(self):
        return {
            "nodes": self.size,
            "edges": self.edges(),
            "min": self.minimum(),
            "max": self.maximum(),
            "height": self.height(),
            "root_bf": self.root_bf(),
            "unbalanced": self.unbalanced(),
        }

    # ---------- AVL repair ----------
    def rebalance(self):
        """Repair imbalance with rotations. Returns a list of rotations
        performed (empty list if the tree was already balanced)."""
        log = []
        for _ in range(100):
            if not self.unbalanced():
                break
            self.root = self._rebalance(self.root, log)
        return log

    def _rebalance(self, node, log):
        if node is None:
            return None
        node.left = self._rebalance(node.left, log)
        node.right = self._rebalance(node.right, log)
        bf = balance_factor(node)
        if bf > 1:                                   # left heavy
            if balance_factor(node.left) < 0:        # left-right case
                node.left = rotate_left(node.left)
                log.append(f"left rotation below {node.key}")
            log.append(f"right rotation at {node.key}")
            return rotate_right(node)
        if bf < -1:                                  # right heavy
            if balance_factor(node.right) > 0:       # right-left case
                node.right = rotate_right(node.right)
                log.append(f"right rotation below {node.key}")
            log.append(f"left rotation at {node.key}")
            return rotate_left(node)
        return node
