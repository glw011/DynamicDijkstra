class RBTree:
    class Node:
        def __init__(self, key, color='red'):
            self.key = key
            self.color = color
            self.left = None
            self.right = None
            self.parent = None

        def getGParent(self):
            if self.parent is not None:
                return self.parent.parent
            return None

        def getSibling(self):
            if self.parent is not None:
                if self.parent.left == self:
                    return self.parent.right
                return self.parent.left
            return None

        def getParentSib(self):
            if self.parent is not None:
                return self.parent.getSibling()
            return None

    def __init__(self):
        self.root = None

    def search(self, key):
        curr = self.root
        while curr is not None:
            if curr.key == key:
                return curr
            if key < curr.key:
                curr = curr.left
            else:
                curr = curr.right
        return None

    def insert(self, key):
        z = self.Node(key=key)
        if self.root is None:
            self.root = z
            self.root.color = 'blk'
        else:
            curr = self.root
            while True:
                if z.key < curr.key:
                    if curr.left is None:
                        z.parent, curr.left = curr, z
                        break
                    else:
                        curr = curr.left
                elif z.key > curr.key:
                    if curr.right is None:
                        z.parent, curr.right = curr, z
                        break
                    else:
                        curr = curr.right
                else:
                    return
        self.restructIns(z)

    def restructIns(self, z):
        while z.parent and z.parent.color == 'red':
            u = z.getGParent()
            v = z.parent
            w = z.getParentSib()
            if w and w.color == 'red':
                v.color, w.color, u.color = 'blk', 'blk', 'red'
                z = u
            else:
                if v == u.left:
                    if z == v.right:
                        z = v
                        self.rotateL(z)
                    v.color, u.color = 'blk', 'red'
                    self.rotateR(u)
                else:
                    if z == v.left:
                        z = v
                        self.rotateR(z)
                    v.color, u.color = 'blk', 'red'
                    self.rotateL(u)
        self.root.color = 'blk'

    def rotateL(self, v: Node):
        z, v.right = v.right, v.right.left

        if z.left is not None:
            z.left.parent = v
        z.parent = v.parent
        z.left = v

        if v.parent is None:
            self.root = z
        elif v == v.parent.left:
            v.parent.left = z
        else:
            v.parent.right = z
        v.parent = z

    def rotateR(self, v: Node):
        z, v.left = v.left, v.left.right

        if z.right is not None:
            z.right.parent = v
        z.parent = v.parent
        z.right = v

        if v.parent is None:
            self.root = z
        elif v == v.parent.right:
            v.parent.right = z
        else:
            v.parent.left = z
        v.parent = z

    def find_min(self):
        min_node = self.root
        while min_node and min_node.left:
            min_node = min_node.left
        return min_node.key if min_node else None

    def delete(self, key):
        z = self.search(key)
        if not z:
            return
        self.replace(z, None)

    def replace(self, a, b):
        if not a.parent:
            self.root = b
        elif a == a.parent.left:
            a.parent.left = b
        else:
            a.parent.right = b
        if b:
            b.parent = a.parent

class RetroactivePriorityQueue:
    def __init__(self):
        self.T_ins = RBTree()
        self.T_dmin = RBTree()

    def invoke_insert(self, x, t):
        self.T_ins.insert((t, x))

    def invoke_del_min(self, t):
        curr_min = self.T_ins.find_min()
        if curr_min is not None:
            self.T_dmin.insert((t, curr_min[1]))
            self.T_ins.delete(curr_min)

    def revoke_insert(self, t):
        undo_ins = self.T_ins.search((t, None))
        if undo_ins is not None:
            self.T_ins.delete(undo_ins.key)

    def revoke_del_min(self, t):
        undo_del = self.T_dmin.search((t, None))
        if undo_del is not None:
            self.T_dmin.delete(undo_del.key)
            self.T_ins.insert(undo_del.key)

    def find_min(self, t):
        curr_min = self.T_ins.find_min()
        if curr_min is not None:
            return curr_min[1]
        return None

class DynamicDijkstra:
    def __init__(self, graph):
        self.graph = graph
        self.dist = {}
        self.pred = {}
        self.pq = RetroactivePriorityQueue()

    def initialize(self, s):
        for v in self.graph:
            self.dist[v] = float('inf')
            self.pred[v] = None
        self.dist[s] = 0
        self.pq.invoke_insert(s, 0)

    def update(self, u, v, dist, t):
        if self.dist[u] + dist < self.dist[v]:
            self.dist[v] = self.dist[u] + dist
            self.pred[v] = u
            self.pq.invoke_insert(v, t)

    def start(self, s):
        self.initialize(s)
        t = 0

        while self.pq.T_ins.root is not None:
            min_node = self.pq.find_min(t)
            if min_node is None:
                break
            self.pq.invoke_del_min(t)
            if min_node in self.graph:
                for neighbor, weight in self.graph[min_node].items():
                    self.update(min_node, neighbor, weight, t)
            t += 1

if __name__=="__main__":
    g1 = {  
        'A': {'B': 4, 'C': 1},
        'B': {'A': 4, 'C': 2, 'D': 5},
        'C': {'A': 1, 'B': 2, 'D': 8},
        'D': {'B': 5, 'C': 8}
    }

    dijkstra = DynamicDijkstra(g1)
    for v in g1.keys():
        dijkstra.start(v)
        print(f"Shortest distance from vertex '{v}' to each other vertex in graph are...\n\t", dijkstra.dist)
