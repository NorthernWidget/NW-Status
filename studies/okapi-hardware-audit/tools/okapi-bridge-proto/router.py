"""A small two-layer maze router for prototype reroutes on Okapi, with KiCad's DRC as the judge.

It joins the separate copper pieces of one net: every pad, track and via of the net is sorted into
connected pieces, and a shortest path is searched from one piece to any other on a 0.05 mm grid, with
45-degree moves, on the top layer first and through a via when it must. Other nets' copper is an
obstacle grown by the board's clearance plus half the new track, taken from KiCad's own shapes
(TransformShapeToPolygon). Copper pours are not obstacles: KiCad refills them around new tracks.

This is a prototype tool. It makes valid copper, not good-looking copper, and Andy does the layout.
"""
import heapq, math
import numpy as np
import pcbnew
from PIL import Image, ImageDraw

MM = pcbnew.ToMM
IU = pcbnew.FromMM
F, B = pcbnew.F_Cu, pcbnew.B_Cu


class Router:
    def __init__(self, board, window, grid=0.05, width=0.2, via=(0.508, 0.254), clr=0.127, clr_via=0.1524,
                 clr_hole=0.25, clr_edge=0.381, b_cost=2.5, via_cost=8.0, turn_cost=0.15):
        self.b = board
        self.x0, self.y0, self.x1, self.y1 = window
        self.g = grid
        self.nx = int(round((self.x1 - self.x0) / grid)) + 1
        self.ny = int(round((self.y1 - self.y0) / grid)) + 1
        self.w = width
        self.via_d, self.via_drill = via
        self.clr, self.clr_via, self.clr_hole, self.clr_edge = clr, clr_via, clr_hole, clr_edge
        self.b_cost, self.via_cost, self.turn_cost = b_cost, via_cost, turn_cost
        self.margin = 0.015                # this board's bundles leave 0.16 mm gaps against a 0.127 mm rule: little to spare
        self.log = []

    # ---- grid helpers
    def cell(self, x, y):
        return int(round((x - self.x0) / self.g)), int(round((y - self.y0) / self.g))

    def pos(self, i, j):
        return self.x0 + i * self.g, self.y0 + j * self.g

    def inside(self, x, y):
        return self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1

    def _draw_poly(self, draw, poly):
        for k in range(poly.OutlineCount()):
            o = poly.Outline(k)
            pts = [((MM(o.CPoint(n).x) - self.x0) / self.g, (MM(o.CPoint(n).y) - self.y0) / self.g)
                   for n in range(o.PointCount())]
            if len(pts) >= 3:
                draw.polygon(pts, fill=1)

    def _item_poly(self, item, layer, clearance):
        p = pcbnew.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(p, layer, IU(clearance), IU(0.005), pcbnew.ERROR_OUTSIDE)
        return p

    def masks(self, net):
        """Blocked cells for a track center on F and B, and for a via center, for the given net."""
        half = self.w / 2 + self.margin
        vhalf = self.via_d / 2 + self.margin
        imgs = {k: Image.new('1', (self.nx, self.ny), 0) for k in ('F', 'B', 'V')}
        dr = {k: ImageDraw.Draw(v) for k, v in imgs.items()}

        def near(bb, m=2.0):
            return not (MM(bb.GetRight()) < self.x0 - m or MM(bb.GetX()) > self.x1 + m or
                        MM(bb.GetBottom()) < self.y0 - m or MM(bb.GetY()) > self.y1 + m)

        def circle(d, x, y, r):
            cx, cy = (x - self.x0) / self.g, (y - self.y0) / self.g
            rr = r / self.g
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=1, outline=1)

        for fp in self.b.GetFootprints():
            if not near(fp.GetBoundingBox(False)):
                continue
            for pad in fp.Pads():
                th = pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
                other = pad.GetNetname() != net or pad.GetNetname() == ''
                c_trk = self.clr_via if th else self.clr
                for lay, key in ((F, 'F'), (B, 'B')):
                    if not (th or pad.IsOnLayer(lay)):
                        continue
                    if other:
                        self._draw_poly(dr[key], self._item_poly(pad, lay, c_trk + half))
                        self._draw_poly(dr['V'], self._item_poly(pad, lay, self.clr_via + vhalf))
                if th and pad.GetDrillSize().x > 0:
                    q = pad.GetPosition()
                    hr = MM(max(pad.GetDrillSize().x, pad.GetDrillSize().y)) / 2
                    if other:
                        for key in ('F', 'B'):
                            circle(dr[key], MM(q.x), MM(q.y), hr + self.clr_hole + half)
                    # a new via's hole keeps its distance from every hole, own net or not
                    circle(dr['V'], MM(q.x), MM(q.y), hr + max(self.clr_hole, 0.1524) + self.via_drill / 2 + self.margin)
        for t in self.b.GetTracks():
            if not near(t.GetBoundingBox()):
                continue
            other = t.GetNetname() != net
            if t.GetClass() == 'PCB_VIA':
                q = t.GetPosition()
                r = MM(t.GetWidth(F)) / 2
                if other:
                    for key in ('F', 'B'):
                        circle(dr[key], MM(q.x), MM(q.y), r + self.clr_via + half)
                    circle(dr['V'], MM(q.x), MM(q.y), r + self.clr_via + vhalf)
                else:
                    circle(dr['V'], MM(q.x), MM(q.y), MM(t.GetDrill()) / 2 + 0.1524 + self.via_drill / 2 + self.margin)
            elif other:
                key = 'F' if t.GetLayer() == F else 'B' if t.GetLayer() == B else None
                if key:
                    self._draw_poly(dr[key], self._item_poly(t, t.GetLayer(), self.clr + half))
                    self._draw_poly(dr['V'], self._item_poly(t, t.GetLayer(), self.clr_via + vhalf))
        for z in self.b.Zones():
            if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
                for lay, key in ((F, 'F'), (B, 'B')):
                    if z.IsOnLayer(lay):
                        p = pcbnew.SHAPE_POLY_SET(z.Outline())
                        p.Inflate(IU(half), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, IU(0.01))
                        if z.GetDoNotAllowTracks():
                            self._draw_poly(dr[key], p)
                        self._draw_poly(dr['V'], p)
        for fp in self.b.GetFootprints():        # keepouts drawn inside footprints
            for z in fp.Zones():
                if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()) and near(z.GetBoundingBox()):
                    for lay, key in ((F, 'F'), (B, 'B')):
                        if z.IsOnLayer(lay):
                            p = pcbnew.SHAPE_POLY_SET(z.Outline())
                            p.Inflate(IU(half), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, IU(0.01))
                            if z.GetDoNotAllowTracks():
                                self._draw_poly(dr[key], p)
                            self._draw_poly(dr['V'], p)
        mF = np.array(imgs['F'], dtype=bool)
        mB = np.array(imgs['B'], dtype=bool)
        mV = np.array(imgs['V'], dtype=bool) | mF | mB
        # the board's edge
        edge = pcbnew.SHAPE_POLY_SET()
        self.b.GetBoardPolygonOutlines(edge, True)
        edge.Deflate(IU(self.clr_edge + half), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, IU(0.01))
        im = Image.new('1', (self.nx, self.ny), 0)
        self._draw_poly(ImageDraw.Draw(im), edge)
        ok = np.array(im, dtype=bool)
        return mF | ~ok, mB | ~ok, mV | ~ok

    # ---- connectivity of one net
    def pieces(self, net, near_only=False):
        """Connected copper pieces of a net: list of dicts with 'cells' {(i, j, layer)} and 'what'."""
        items = []     # (kind, layers, geometry)
        def far(bb, m=1.0):
            return near_only and (pcbnew.ToMM(bb.GetRight()) < self.x0 - m or pcbnew.ToMM(bb.GetX()) > self.x1 + m or
                                  pcbnew.ToMM(bb.GetBottom()) < self.y0 - m or pcbnew.ToMM(bb.GetY()) > self.y1 + m)
        for fp in self.b.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() == net and not far(pad.GetBoundingBox()):
                    th = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                    lays = [F, B] if th else [l for l in (F, B) if pad.IsOnLayer(l)]
                    q = pad.GetPosition()
                    items.append(('pad', lays, (MM(q.x), MM(q.y)), '%s.%s' % (fp.GetReference(), pad.GetNumber()), pad))
        for t in self.b.GetTracks():
            if t.GetNetname() != net or far(t.GetBoundingBox()):
                continue
            if t.GetClass() == 'PCB_VIA':
                q = t.GetPosition()
                items.append(('via', [F, B], (MM(q.x), MM(q.y)), 'via', t))
            else:
                s, e = t.GetStart(), t.GetEnd()
                items.append(('trk', [t.GetLayer()], ((MM(s.x), MM(s.y)), (MM(e.x), MM(e.y))), 'track', t))
        n = len(items)
        parent = list(range(n))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def touches(a, b):
            if not set(a[1]) & set(b[1]):
                return False
            lay = (set(a[1]) & set(b[1])).pop()
            pa = pcbnew.SHAPE_POLY_SET(); a[4].TransformShapeToPolygon(pa, lay, 0, IU(0.005), pcbnew.ERROR_INSIDE)
            pb = pcbnew.SHAPE_POLY_SET(); b[4].TransformShapeToPolygon(pb, lay, 0, IU(0.005), pcbnew.ERROR_INSIDE)
            pa.BooleanIntersection(pb)
            return pa.OutlineCount() > 0

        boxes = [it[4].GetBoundingBox() for it in items]
        for a in range(n):
            for c in range(a + 1, n):
                if find(a) != find(c) and boxes[a].Intersects(boxes[c]) and touches(items[a], items[c]):
                    parent[find(a)] = find(c)
        groups = {}
        for k in range(n):
            groups.setdefault(find(k), []).append(items[k])
        out = []
        for its in groups.values():
            cells = set(); names = []
            for kind, lays, geom, name, obj in its:
                if kind == 'trk':
                    (xa, ya), (xb, yb) = geom
                    L = math.hypot(xb - xa, yb - ya)
                    m = max(1, int(L / (self.g / 2)))
                    for k in range(m + 1):
                        x = xa + (xb - xa) * k / m; y = ya + (yb - ya) * k / m
                        if self.inside(x, y):
                            cells.add(self.cell(x, y) + (0 if lays[0] == F else 1,))
                else:
                    x, y = geom
                    if self.inside(x, y):
                        for l in lays:
                            cells.add(self.cell(x, y) + (0 if l == F else 1,))
                    if kind == 'pad':
                        names.append(name)
            out.append({'cells': cells, 'pads': names, 'n': len(its), 'objs': [it[4] for it in its if it[0] != 'pad']})
        return out

    def pieces_items(self, net):
        return self.pieces(net)

    # ---- search
    def _search(self, starts, goals, mF, mB, mV, allow_via=True, allow_b=True):
        g = self.g
        blocked = (mF, mB)
        goalset = goals
        # heuristic: distance to the goals' bounding box
        gi = [c[0] for c in goals]; gj = [c[1] for c in goals]
        bi0, bi1, bj0, bj1 = min(gi), max(gi), min(gj), max(gj)

        def h(i, j):
            dx = max(bi0 - i, 0, i - bi1); dy = max(bj0 - j, 0, j - bj1)
            return (max(dx, dy) + 0.4142 * min(dx, dy)) * g

        moves = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
        cost = [g, g * 1.41421] * 4
        dist = {}; prev = {}
        pq = []
        for (i, j, l) in starts:
            s = (i, j, l, -1)
            dist[s] = 0.0
            heapq.heappush(pq, (h(i, j), 0.0, s))
        nx, ny = self.nx, self.ny
        while pq:
            f, d, s = heapq.heappop(pq)
            if d > dist.get(s, 1e18):
                continue
            i, j, l, dirn = s
            if (i, j, l) in goalset:
                path = [s]
                while path[-1] in prev:
                    path.append(prev[path[-1]])
                return path[::-1], d
            lc = self.b_cost if l == 1 else 1.0
            for k, (di, dj) in enumerate(moves):
                a, b_ = i + di, j + dj
                if a < 0 or b_ < 0 or a >= nx or b_ >= ny:
                    continue
                if l == 1 and not allow_b:
                    continue
                if blocked[l][b_, a] and (a, b_, l) not in goalset:
                    continue
                nd = d + cost[k] * lc + (self.turn_cost if dirn not in (-1, k) else 0.0)
                t = (a, b_, l, k)
                if nd < dist.get(t, 1e18):
                    dist[t] = nd; prev[t] = s
                    heapq.heappush(pq, (nd + h(a, b_), nd, t))
            if allow_via and not mV[j, i] and (allow_b or l == 1):
                t = (i, j, 1 - l, -1)
                nd = d + self.via_cost
                if nd < dist.get(t, 1e18):
                    dist[t] = nd; prev[t] = s
                    heapq.heappush(pq, (nd + h(i, j), nd, t))
        return None, None

    def _commit(self, net, path, snap_start=None, snap_end=None):
        """Turn a path of (i, j, layer, dir) into tracks and vias; returns (length mm, vias)."""
        netinfo = self.b.FindNet(net)
        assert netinfo is not None, net
        pts = [(self.pos(i, j), l) for (i, j, l, _) in path]
        runs = []; cur = [pts[0]]
        for p in pts[1:]:
            if p[1] != cur[-1][1]:
                runs.append(cur); cur = [p]
            else:
                cur.append(p)
        runs.append(cur)
        total = 0.0; nvia = 0
        for r, run in enumerate(runs):
            xy = [p[0] for p in run]
            if r == 0 and snap_start:
                xy = [snap_start] + xy
            if r == len(runs) - 1 and snap_end:
                xy = xy + [snap_end]
            # collapse collinear points
            keep = [xy[0]]
            for k in range(1, len(xy) - 1):
                ax, ay = keep[-1]; bx, by = xy[k]; cx, cy = xy[k + 1]
                if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9:
                    keep.append(xy[k])
            if len(xy) > 1:
                keep.append(xy[-1])
            lay = F if run[0][1] == 0 else B
            for a, c in zip(keep, keep[1:]):
                if math.hypot(c[0] - a[0], c[1] - a[1]) < 1e-6:
                    continue
                t = pcbnew.PCB_TRACK(self.b)
                t.SetStart(pcbnew.VECTOR2I(IU(a[0]), IU(a[1]))); t.SetEnd(pcbnew.VECTOR2I(IU(c[0]), IU(c[1])))
                t.SetWidth(IU(self.w)); t.SetLayer(lay); t.SetNet(netinfo)
                self.b.Add(t); total += math.hypot(c[0] - a[0], c[1] - a[1])
            if r < len(runs) - 1:
                vx, vy = run[-1][0]
                v = pcbnew.PCB_VIA(self.b)
                v.SetPosition(pcbnew.VECTOR2I(IU(vx), IU(vy)))
                v.SetWidth(F, IU(self.via_d)); v.SetDrill(IU(self.via_drill))
                v.SetLayerPair(F, B); v.SetNet(netinfo)
                self.b.Add(v); nvia += 1
        return total, nvia

    def join(self, net, allow_via=True, allow_b=True, only_pads=None):
        """Join the net's pieces until one is left. Returns [(length, vias)] or raises."""
        done = []
        while True:
            ps = [p for p in self.pieces(net) if p['cells']]
            if only_pads:
                ps = [p for p in ps if set(p['pads']) & set(only_pads)] or ps
            if len(ps) <= 1:
                break
            ps.sort(key=lambda p: len(p['cells']))
            src = ps[0]
            goals = set()
            for p in ps[1:]:
                goals |= p['cells']
            mF, mB, mV = self.masks(net)
            path, d = self._search(src['cells'], goals, mF, mB, mV, allow_via, allow_b)
            if path is None:
                raise RuntimeError('no route for %s from piece with pads %s' % (net, src['pads']))
            L, nv = self._commit(net, path)
            done.append((round(L, 2), nv))
            self.log.append((net, round(L, 2), nv))
        return done

    def attach(self, net, pads, allow_via=True, allow_b=True):
        """Connect each named pad (REF.PIN) to copper of its net that it does not yet touch.

        For supply and bus nets, whose other copper is already joined elsewhere (or by a pour): the pad's own
        piece is routed to the nearest other piece inside the window, and the rest is left alone.
        """
        done = []
        for name in pads:
            ps = [p for p in self.pieces(net, near_only=True) if p['cells']]
            src = [p for p in ps if name in p['pads']]
            assert src, ('pad not found in window', net, name)
            src = src[0]
            if src['n'] > 1 and any(q not in pads for q in src['pads']) or len(ps) == 1:
                continue        # already on existing copper
            goals = set()
            for p in ps:
                if p is not src:
                    goals |= p['cells']
            assert goals, ('nothing to attach to', net, name)
            mF, mB, mV = self.masks(net)
            path, d = self._search(src['cells'], goals, mF, mB, mV, allow_via, allow_b)
            if path is None:
                raise RuntimeError('no route for %s from %s' % (net, name))
            L, nv = self._commit(net, path)
            done.append((name, round(L, 2), nv))
            self.log.append((net, round(L, 2), nv))
        return done

    def prune(self, nets):
        """Remove dead-end track stubs of the given nets (an end that touches nothing else of its net)."""
        removed = 0
        while True:
            again = False
            for net in nets:
                trk = [t for t in self.b.GetTracks() if t.GetNetname() == net]
                segs = [t for t in trk if t.GetClass() != 'PCB_VIA']
                vias = [t for t in trk if t.GetClass() == 'PCB_VIA']
                pads = [p for fp in self.b.GetFootprints() for p in fp.Pads() if p.GetNetname() == net]
                for s in segs:
                    for end in (s.GetStart(), s.GetEnd()):
                        hit = False
                        for o in segs:
                            if o is s or o.GetLayer() != s.GetLayer():
                                continue
                            if o.HitTest(end, pcbnew.FromMM(0.01)):
                                hit = True; break
                        if not hit:
                            hit = any(v.HitTest(end, pcbnew.FromMM(0.01)) for v in vias) or \
                                  any(p.HitTest(end, pcbnew.FromMM(0.01)) and (p.IsOnLayer(s.GetLayer())) for p in pads)
                        if not hit:
                            self.b.RemoveNative(s); removed += 1; again = True
                            break
                    if again:
                        break
                if again:
                    break
            if not again:
                return removed

    def drop_islands(self, nets):
        """Remove copper pieces of the given nets that reach no pad (what a cut leaves stranded)."""
        removed = 0
        for net in nets:
            for p in self.pieces_items(net):
                if not p['pads']:
                    for obj in p['objs']:
                        self.b.RemoveNative(obj); removed += 1
        return removed
