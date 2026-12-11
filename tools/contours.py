import numpy as np, sys, os
out = sys.argv[1]

def field(W, H, nx, ny, hills, seed, warp=0.0):
    rng = np.random.default_rng(seed)
    xs = np.linspace(0, W, nx); ys = np.linspace(0, H, ny)
    X, Y = np.meshgrid(xs, ys)
    Z = np.zeros_like(X)
    for (cx, cy, sx, sy, a) in hills:
        Z += a * np.exp(-(((X-cx)/sx)**2 + ((Y-cy)/sy)**2))
    for _ in range(6):
        fx, fy = rng.uniform(0.5, 3.0, 2) / max(W, H) * 2*np.pi
        ph = rng.uniform(0, 2*np.pi, 2)
        Z += rng.uniform(0.04, 0.12) * np.sin(X*fx + ph[0] + warp*np.sin(Y*fy*0.7)) * np.cos(Y*fy + ph[1])
    return xs, ys, Z

def march(xs, ys, Z, level):
    segs = []
    ny, nx = Z.shape
    def interp(p1, p2, v1, v2):
        t = (level - v1) / (v2 - v1) if v2 != v1 else 0.5
        return (p1[0] + t*(p2[0]-p1[0]), p1[1] + t*(p2[1]-p1[1]))
    for j in range(ny-1):
        for i in range(nx-1):
            v = [Z[j,i], Z[j,i+1], Z[j+1,i+1], Z[j+1,i]]
            p = [(xs[i],ys[j]), (xs[i+1],ys[j]), (xs[i+1],ys[j+1]), (xs[i],ys[j+1])]
            c = sum((1<<k) for k in range(4) if v[k] > level)
            if c in (0, 15): continue
            e = {}
            for k in range(4):
                a, b = k, (k+1) % 4
                if (v[a] > level) != (v[b] > level):
                    e[k] = interp(p[a], p[b], v[a], v[b])
            ks = sorted(e)
            if len(ks) == 2:
                segs.append((e[ks[0]], e[ks[1]]))
            elif len(ks) == 4:
                segs.append((e[0], e[1])); segs.append((e[2], e[3]))
    return segs

def join(segs):
    key = lambda p: (round(p[0], 3), round(p[1], 3))
    adj = {}
    for idx, (a, b) in enumerate(segs):
        adj.setdefault(key(a), []).append(idx); adj.setdefault(key(b), []).append(idx)
    used = [False]*len(segs); lines = []
    for s in range(len(segs)):
        if used[s]: continue
        used[s] = True
        line = [segs[s][0], segs[s][1]]
        for direction in (1, 0):
            while True:
                end = line[-1] if direction else line[0]
                nxt = None
                for idx in adj.get(key(end), []):
                    if not used[idx]: nxt = idx; break
                if nxt is None: break
                used[nxt] = True
                a, b = segs[nxt]
                pt = b if key(a) == key(end) else a
                if direction: line.append(pt)
                else: line.insert(0, pt)
        lines.append(line)
    return lines

def chaikin(pts, it=2):
    closed = abs(pts[0][0]-pts[-1][0]) < 1e-6 and abs(pts[0][1]-pts[-1][1]) < 1e-6
    for _ in range(it):
        q = [] if closed else [pts[0]]
        for i in range(len(pts)-1):
            (x0,y0),(x1,y1) = pts[i], pts[i+1]
            q += [(0.75*x0+0.25*x1, 0.75*y0+0.25*y1), (0.25*x0+0.75*x1, 0.25*y0+0.75*y1)]
        if closed: q.append(q[0])
        else: q.append(pts[-1])
        pts = q
    return pts

def svg(name, W, H, nx, ny, hills, seed, nlevels, stroke=1, index_every=5, warp=0.0, minlen=6):
    xs, ys, Z = field(W, H, nx, ny, hills, seed, warp)
    lo, hi = np.percentile(Z, 2), np.percentile(Z, 99.6)
    paths_minor, paths_major = [], []
    for n, lv in enumerate(np.linspace(lo, hi, nlevels)):
        for line in join(march(xs, ys, Z, lv)):
            if len(line) < minlen: continue
            pts = chaikin(line[::2] + ([line[-1]] if len(line)%2==0 else []), 1)
            d = "M" + " ".join(f"{x:.0f} {y:.0f}" for x, y in pts[::1])
            (paths_major if n % index_every == 0 else paths_minor).append(d)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" fill="none" stroke="#B7C8BD" stroke-linecap="round" stroke-linejoin="round">'
         f'<path stroke-width="{stroke}" d="{" ".join(paths_minor)}"/>'
         f'<path stroke-width="{stroke*2.1:.2f}" d="{" ".join(paths_major)}"/></svg>')
    open(os.path.join(out, name), "w").write(s)
    print(name, len(s)//1024, "KB")

# Wide hero terrain: ridge on the right, basin left
svg("contours-hero.svg", 1600, 1000, 170, 106,
    [(1150, 380, 260, 200, 1.0), (1380, 620, 180, 160, 0.7), (820, 250, 200, 130, 0.45), (400, 760, 320, 180, -0.5), (250, 300, 160, 140, 0.35)],
    seed=7, nlevels=34, warp=0.8)
# Section texture: gentle, sparse
svg("contours-soft.svg", 1600, 900, 140, 80,
    [(400, 450, 380, 260, 0.8), (1250, 350, 300, 240, 0.6), (900, 800, 260, 160, -0.3)],
    seed=21, nlevels=22, warp=0.5)
# Single peak (for feature figures), echoes the logo's concentric summit
svg("contours-peak.svg", 800, 800, 120, 120,
    [(400, 380, 190, 170, 1.0), (520, 300, 90, 80, 0.35), (300, 520, 140, 90, 0.2)],
    seed=3, nlevels=20, warp=0.3, index_every=4)

# ---------------------------------------------------------------------------
# Rings around the hero emblem. Contours start just outside the logo's outer
# ring (r0) and grow more irregular with distance, so on scroll they read as
# the emblem's own contour lines extending into a map. No lines inside r0.
def rings(name, W=1600, H=1600, r0=150, step=28, n=30, seed=11, index_every=5):
    rng = np.random.default_rng(seed)
    nx = ny = 190
    xs = np.linspace(0, W, nx); ys = np.linspace(0, H, ny)
    X, Y = np.meshgrid(xs, ys)
    cx, cy = W / 2, H / 2
    R = np.hypot(X - cx, Y - cy)
    noise = np.zeros_like(X)
    for _ in range(7):
        f = rng.uniform(1.2, 4.0, 2) / W * 2 * np.pi
        ph = rng.uniform(0, 2 * np.pi, 2)
        noise += rng.uniform(0.5, 1.0) * np.sin(X * f[0] + ph[0]) * np.cos(Y * f[1] + ph[1])
    amp = np.clip((R - r0) / 520, 0, 1) ** 1.4 * 70          # near-circular close in
    Z = R + amp * noise
    # two distant summits so the outer field reads as terrain, not a target
    for (hx, hy, s, a) in [(W * .13, H * .2, 150, 120), (W * .86, H * .78, 190, 150)]:
        Z -= a * np.exp(-(((X - hx) / s) ** 2 + ((Y - hy) / s) ** 2))
    minor, major = [], []
    for k in range(n):
        lv = r0 + k * step
        for line in join(march(xs, ys, Z, lv)):
            if len(line) < 6: continue
            pts = chaikin(line[::2] + ([line[-1]] if len(line) % 2 == 0 else []), 1)
            d = "M" + " ".join(f"{x:.0f} {y:.0f}" for x, y in pts)
            (major if k % index_every == 0 else minor).append(d)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="none" stroke="#B7C8BD" stroke-linecap="round" stroke-linejoin="round">'
         f'<path stroke-width="1" d="{" ".join(minor)}"/><path stroke-width="1.8" d="{" ".join(major)}"/></svg>')
    open(os.path.join(out, name), "w").write(s)
    print(name, len(s) // 1024, "KB")

rings("contours-rings.svg")
# Footer edge: a low ridge line running along the bottom of the page
svg("contours-footer.svg", 1600, 260, 200, 34,
    [(300, 300, 360, 120, 0.9), (1000, 320, 420, 140, 1.0), (1500, 290, 220, 110, 0.6)],
    seed=5, nlevels=14, warp=0.6, index_every=4)

# ---------------------------------------------------------------------------
# Added in the premium pass. Rendered as CSS masks, so one file can be tinted
# per section (ink on ivory, sage on navy, copper hairlines, and so on).
# Bathymetric chart: a seamount and a trench, wide and sparse, for large crops.
svg("contours-chart.svg", 2000, 1200, 220, 132,
    [(1450, 420, 300, 240, 1.0), (1600, 560, 120, 110, 0.45), (520, 900, 520, 200, -0.9),
     (300, 260, 240, 170, 0.4), (980, 640, 160, 120, 0.25)],
    seed=31, nlevels=44, warp=0.9, index_every=5)
# Dense ridge band: tightly packed lines for narrow strips and section seams.
svg("contours-band.svg", 2400, 520, 260, 60,
    [(700, 300, 500, 150, 1.0), (1650, 220, 420, 130, 0.8), (2200, 420, 260, 120, 0.5)],
    seed=44, nlevels=30, warp=1.1, index_every=6)

# ---------------------------------------------------------------------------
# Far field (11 Dec 2026): the hero's rings carried down the home page.
# Drawn at 1 unit = 1 CSS px and placed by script so that (cx, cy) below sits
# on the emblem's centre. No lines inside r0, where the hero's own ring field
# ends. Lines spread further apart and wander more with distance, so far from
# the logo they read as open terrain rather than a target. Only the part of
# the field a page can show is drawn: left of, right of and below the emblem.
# ---------------------------------------------------------------------------
def far(name, W=3000, H=7600, cx=2000, cy=100, r0=1010, seed=23, cell=20, index_every=5):
    rng = np.random.default_rng(seed)
    xs = np.arange(0, W + cell, cell, dtype=float); ys = np.arange(0, H + cell, cell, dtype=float)
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X - cx, Y - cy)
    noise = np.zeros_like(X)
    for _ in range(9):
        wl = rng.uniform(900, 2600, 2)                      # long wavelengths: slow, wide undulation
        ph = rng.uniform(0, 2 * np.pi, 2)
        noise += rng.uniform(0.5, 1.0) * np.sin(X * 2 * np.pi / wl[0] + ph[0]) * np.cos(Y * 2 * np.pi / wl[1] + ph[1])
    amp = 60 + np.clip((R - r0) / 2600, 0, 1) ** 1.2 * 150  # matches the hero field at r0, looser beyond
    Z = R + amp * noise
    # a few summits and basins so the open field reads as terrain
    for (hx, hy, s, a) in [(520, 1500, 260, 240), (2450, 2500, 220, -200), (900, 3300, 300, 280),
                           (2200, 4300, 260, 230), (600, 5200, 280, -240), (1700, 6200, 300, 260)]:
        Z -= a * np.exp(-(((X - hx) / s) ** 2 + ((Y - hy) / s) ** 2))
    levels, r = [], float(r0)
    while r < np.hypot(max(cx, W - cx), H - cy):
        levels.append(r)
        r += min(58.0, 27 + (r - r0) * 0.013)               # 27 px apart at first (the hero's spacing), opening to 58
    minor, major = [], []
    for k, lv in enumerate(levels):
        for line in join(march(xs, ys, Z, lv)):
            if len(line) < 8: continue
            pts = chaikin(line[::3] + ([line[-1]] if (len(line) - 1) % 3 else []), 1)
            # relative coordinates keep this large file small
            q = [(round(x), round(y)) for x, y in pts]
            d = f"M{q[0][0]} {q[0][1]}l" + " ".join(f"{b[0]-a[0]} {b[1]-a[1]}" for a, b in zip(q, q[1:]))
            (major if k % index_every == 0 else minor).append(d)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="none" stroke="#B7C8BD" stroke-linecap="round" stroke-linejoin="round">'
         f'<path stroke-width="1" d="{"".join(minor)}"/><path stroke-width="1.7" d="{"".join(major)}"/></svg>')
    s = s.replace(" -", "-")
    open(os.path.join(out, name), "w").write(s)
    print(name, len(s) // 1024, "KB", len(levels), "levels")

far("contours-far.svg")


# ---------------------------------------------------------------------------
# Home footer: the rings that close back into the footer logo. 1 unit = 1px.
# The emblem sits at (cx, cy); the lines are tight around it
# and open with distance, so the whole footer is covered before they close.
# ---------------------------------------------------------------------------
def close(name, W=3600, H=2000, cx=1900, cy=500, r0=64, seed=31, cell=10, index_every=5):
    rng = np.random.default_rng(seed)
    xs = np.arange(0, W + cell, cell, dtype=float); ys = np.arange(0, H + cell, cell, dtype=float)
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X - cx, Y - cy)
    noise = np.zeros_like(X)
    for _ in range(8):
        wl = rng.uniform(500, 1700, 2)
        ph = rng.uniform(0, 2 * np.pi, 2)
        noise += rng.uniform(0.5, 1.0) * np.sin(X * 2 * np.pi / wl[0] + ph[0]) * np.cos(Y * 2 * np.pi / wl[1] + ph[1])
    amp = np.clip((R - r0) / 900, 0, 1) ** 1.3 * 110         # true circles at the emblem, terrain further out
    Z = R + amp * noise
    for (hx, hy, s, a) in [(700, 1100, 260, 210), (2900, 1250, 230, -170), (3000, 250, 200, 150)]:
        Z -= a * np.exp(-(((X - hx) / s) ** 2 + ((Y - hy) / s) ** 2))
    levels, r = [], float(r0)
    while r < np.hypot(max(cx, W - cx), max(cy, H - cy)):
        levels.append(r)
        r += min(46.0, 10 + (r - r0) * 0.045)
    minor, major = [], []
    for k, lv in enumerate(levels):
        for line in join(march(xs, ys, Z, lv)):
            if len(line) < 8: continue
            pts = chaikin(line[::2] + ([line[-1]] if (len(line) - 1) % 2 else []), 1)
            q = [(round(x), round(y)) for x, y in pts]
            d = f"M{q[0][0]} {q[0][1]}l" + " ".join(f"{b[0]-a[0]} {b[1]-a[1]}" for a, b in zip(q, q[1:]))
            (major if k % index_every == 0 else minor).append(d)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="none" stroke="#B7C8BD" stroke-linecap="round" stroke-linejoin="round">'
         f'<path stroke-width="1" d="{"".join(minor)}"/><path stroke-width="1.7" d="{"".join(major)}"/></svg>')
    s = s.replace(" -", "-")
    open(os.path.join(out, name), "w").write(s)
    print(name, len(s) // 1024, "KB", len(levels), "levels")

close("contours-close.svg")
