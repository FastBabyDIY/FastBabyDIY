"""Router ortogonal en rejilla (0,1 in) para la vista Breadboard: evita piezas, no solapa redes distintas,
permite cruces perpendiculares con penalización y genera árboles (uniones en T) para redes de varios pines."""
import heapq, itertools, collections

S = 9.0  # 0.1 in a 90 px/in


class Router:
    def __init__(self, parts, margin=4.0):
        """parts: list of (x, y, w, h)"""
        xs = [p[0] for p in parts] + [p[0] + p[2] for p in parts]
        ys = [p[1] for p in parts] + [p[1] + p[3] for p in parts]
        self.X0 = (min(xs) // S - 12) * S
        self.Y0 = (min(ys) // S - 12) * S
        self.NI = int((max(xs) - self.X0) // S) + 13
        self.NJ = int((max(ys) - self.Y0) // S) + 13
        self.blocked = set()
        for (x, y, w, h) in parts:
            i0, i1 = int((x - margin - self.X0) // S), int((x + w + margin - self.X0) // S) + 1
            j0, j1 = int((y - margin - self.Y0) // S), int((y + h + margin - self.Y0) // S) + 1
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    self.blocked.add((i, j))
        self.edge_net = {}                       # frozenset(n1,n2) -> net
        self.node_use = collections.defaultdict(dict)   # node -> {net: 'h'|'v'|'x'}

    def xy(self, n):
        return (self.X0 + n[0] * S, self.Y0 + n[1] * S)

    def stub(self, p, d, avoid_self):
        """from pin point p, go out along d until outside any blocked cell; return (grid node, stub points)"""
        x, y = p
        # snap the perpendicular coordinate to the grid
        if d[0] != 0:
            j = round((y - self.Y0) / S)
            i = int((x - self.X0) // S) + (1 if d[0] > 0 else 0)
            while (i, j) in self.blocked or self.node_use.get((i, j)):
                i += d[0]
            n = (i, j)
            gx, gy = self.xy(n)
            pts = [p, (gx, y), (gx, gy)] if abs(gy - y) > 0.01 else [p, (gx, gy)]
        else:
            i = round((x - self.X0) / S)
            j = int((y - self.Y0) // S) + (1 if d[1] > 0 else 0)
            while (i, j) in self.blocked or self.node_use.get((i, j)):
                j += d[1]
            n = (i, j)
            gx, gy = self.xy(n)
            pts = [p, (x, gy), (gx, gy)] if abs(gx - x) > 0.01 else [p, (gx, gy)]
        return n, pts

    def free(self, n):
        i, j = n
        return 0 <= i < self.NI and 0 <= j < self.NJ and n not in self.blocked

    def search(self, net, sources, target):
        """A* from any source node (tree) to target node; returns node path"""
        DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        tx, ty = target
        h = lambda n: abs(n[0] - tx) + abs(n[1] - ty)
        cnt = itertools.count()
        openq = []
        best = {}
        for s in sources:
            for d in DIRS + [None]:
                best[(s, d)] = 0
                heapq.heappush(openq, (h(s), next(cnt), 0, s, d, None))
        prev = {}
        while openq:
            f, _, g, n, d, par = heapq.heappop(openq)
            if (n, d) in prev:
                continue
            prev[(n, d)] = par
            if n == target:
                path = [(n, d)]
                while prev[path[-1]] is not None:
                    path.append(prev[path[-1]])
                return [p[0] for p in reversed(path)]
            for nd in DIRS:
                m = (n[0] + nd[0], n[1] + nd[1])
                if not (self.free(m) or m == target):
                    continue
                e = frozenset((n, m))
                if self.edge_net.get(e, net) != net:
                    continue
                cost = 1.0
                if d is not None and nd != d:
                    cost += 6.0
                    # cannot turn on a node another net uses
                    if any(k != net for k in self.node_use.get(n, {})):
                        continue
                use = self.node_use.get(m, {})
                other = {k: v for k, v in use.items() if k != net}
                if other:
                    orient = 'h' if nd[1] == 0 else 'v'
                    if any(v == 'x' or v == orient for v in other.values()) or m == target:
                        continue
                    cost += 12.0
                if net in use:
                    cost -= 0.6          # reuse own net (shared trunk)
                ng = g + cost
                key = (m, nd)
                if ng < best.get(key, 1e18):
                    best[key] = ng
                    heapq.heappush(openq, (ng + h(m), next(cnt), ng, m, nd, (n, d)))
        return None

    def commit(self, net, path):
        for a, b in zip(path[:-1], path[1:]):
            self.edge_net[frozenset((a, b))] = net
        for k, n in enumerate(path):
            prev_ = path[k - 1] if k else None
            nxt = path[k + 1] if k + 1 < len(path) else None
            o = 'x'
            if prev_ and nxt:
                if prev_[1] == n[1] == nxt[1]:
                    o = 'h'
                elif prev_[0] == n[0] == nxt[0]:
                    o = 'v'
            cur = self.node_use[n].get(net)
            self.node_use[n][net] = o if cur in (None, o) else 'x'


def tree_segments(router, edges, stubs):
    """edges: set of frozenset(node pairs) of one net; stubs: list of point lists (pin->grid).
    Return list of straight segments (p0, p1) split at turns/junctions/ends, in scene coords."""
    adj = collections.defaultdict(set)
    for e in edges:
        a, b = tuple(e)
        adj[a].add(b); adj[b].add(a)
    stub_nodes = collections.Counter()
    segs = []
    for pts in stubs:
        for p0, p1 in zip(pts[:-1], pts[1:]):
            segs.append((p0, p1))
        g = pts[-1]
        stub_nodes[(round((g[0] - router.X0) / S), round((g[1] - router.Y0) / S))] += 1
    def special(n):
        nb = adj[n]
        if len(nb) != 2 or stub_nodes[n]:
            return True
        a, b = tuple(nb)
        return not (a[0] == n[0] == b[0] or a[1] == n[1] == b[1])
    seen = set()
    for n in list(adj):
        if not special(n):
            continue
        for m in adj[n]:
            e = frozenset((n, m))
            if e in seen:
                continue
            seen.add(e)
            cur, start = m, n
            while not special(cur):
                nxt = [k for k in adj[cur] if frozenset((cur, k)) not in seen][0]
                seen.add(frozenset((cur, nxt)))
                cur = nxt
            segs.append((router.xy(start), router.xy(cur)))
    # pure loops without special nodes are not expected
    return segs
