"""
Syrian Emblem - ASCII animation (NumPy + Tkinter, no other runtime deps).

A cinematic remake of the Syrian visual-identity emblem: three stars ignite
above a golden eagle that materializes out of converging gold dust, then
settles into a slow breathing pulse with a periodic light sweep.

Run:  python syrian_emblem_ascii.py

Keys: r / R  restart from t=0      Escape  close window

Timeline (seconds):
  0.0 - 2.8   dust gathers into a swirling vortex
  2.8 - 6.1   emblem materializes radially from the heart, ignition sweep
  5.4 - 6.6   the three stars ignite one by one (center, left, right)
  9.3+        settle: breathing pulse, periodic light sweep, shooting sparks
"""

import base64
import math as m
import random
import time
import zlib

import numpy as np

# --------------------------------------------------------------------------- #
# identity constants
SIZE = 7          # font point size
FPS = 30
SS = 2            # supersampling factor (per axis)
ASPECT = 1.40     # window aspect (x-extent = ASPECT, y-extent = 1)
MAXROWS = 40
TK_MS = 13.0      # Tk update budget (ms)
QL = 24           # color quantization levels

RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
NR = len(RAMP) - 1
CIDX = {c: i for i, c in enumerate(RAMP)}

# --------------------------------------------------------------------------- #
# timeline
T_GATH = 2.8          # dust gathering phase length
T_R0 = 2.8            # reveal starts
T_RD = 3.3            # reveal duration
T_S = (5.35, 5.92, 6.52)          # star ignition times
T_SI = (1, 0, 2)                  # ignition order: center, left, right
T_SET = 9.3           # steady state begins (heartbeat, sweeps, sparks)
HB = 5.1              # heartbeat period (s)
SWEEP_P = 8.6         # periodic light sweep period (s)

# --------------------------------------------------------------------------- #
# embedded emblem data (built once from the source PNG; runtime is PIL-free)
EMBLEM_B64 = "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"
EMB_W, EMB_H = 224, 184          # embedded mask grid
CANVAS = 720.0                   # source canvas px
CROP_Y0 = 65.0                   # crop top (px, source space)
CROP_H = 589.0                   # crop height
DSP = 1.13                       # display scale of the canvas block
STARS = [(-0.119, -0.298, 0.080),   # (x, y, size) in numeric canvas units
         (-0.001, -0.326, 0.081),
         (0.117, -0.299, 0.081)]
STAR_F = (0.90, 1.22, 0.72)      # twinkle frequencies
STAR_P = (0.0, 2.1, 4.2)         # twinkle phases

# palette
G1 = np.array([0.30, 0.22, 0.12], np.float32)   # deep shadow gold
G2 = np.array([0.588, 0.518, 0.376], np.float32)  # emblem gold #988561
G3 = np.array([0.98, 0.84, 0.55], np.float32)   # hot highlight gold
RIM_C = np.array([1.00, 0.87, 0.60], np.float32)
SWEEP_C = np.array([1.00, 0.85, 0.52], np.float32)
BG = np.array([0.0035, 0.0028, 0.0020], np.float32)
BG_GLOW = np.array([1.00, 0.80, 0.46], np.float32)
SPARK_C = np.array([1.00, 0.93, 0.72], np.float32)

rng = np.random.RandomState(7)
prnd = random.Random(11)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, k):
    return a + (b - a) * k


def bil2(tex, u, v):
    """Bilinear sample of a rectangular texture with wrap."""
    Hn, Wn = tex.shape
    u0 = np.floor(u).astype(np.int32)
    v0 = np.floor(v).astype(np.int32)
    fu = (u - np.floor(u)).astype(np.float32)
    fv = (v - np.floor(v)).astype(np.float32)
    u0m = u0 % Wn
    u1m = (u0m + 1) % Wn
    v0m = v0 % Hn
    v1m = (v0m + 1) % Hn
    return ((tex[v0m, u0m] * (1 - fu) + tex[v0m, u1m] * fu) * (1 - fv)
            + (tex[v1m, u0m] * (1 - fu) + tex[v1m, u1m] * fu) * fv)


def blur5(a, it):
    for _ in range(it):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0)
             + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5.0
    return a


def _up2(b, n):
    g = b.shape[0]
    idx = np.arange(n) * g / n
    i0 = idx.astype(np.int64) % g
    i1 = (i0 + 1) % g
    f = idx - np.floor(idx)
    f = (f * f * (3 - 2 * f)).astype(np.float32)
    t = b[:, i0] * (1 - f) + b[:, i1] * f
    return t[i0, :] * (1 - f)[:, None] + t[i1, :] * f[:, None]


def _norm(n, k=4.0):
    return np.clip(0.5 + (n - n.mean()) / (n.std() * k + 1e-9), 0, 1).astype(np.float32)


def tex2d(n, grids):
    out = np.zeros((n, n), np.float32)
    amp = 1.0
    for g in grids:
        out += amp * _up2(rng.rand(g, g).astype(np.float32), n)
        amp *= 0.55
    return _norm(out)


print("Preparing textures...")
TG = tex2d(1024, (8, 24, 64, 160))          # brushed-metal / fog texture
TW = rng.rand(512, 512).astype(np.float32)  # white noise (glints)

# --------------------------------------------------------------------------- #
# embedded mask
EMB = (np.frombuffer(zlib.decompress(base64.b64decode(EMBLEM_B64)), np.uint8)
       .astype(np.float32).reshape(EMB_H, EMB_W) / 17.0)

# emblem centroid in embedded-grid space -> numeric canvas coords
_tot = EMB.sum() + 1e-6
_vi, _ui = np.mgrid[0:EMB_H, 0:EMB_W]
_uc = float(((_ui * EMB).sum()) / _tot)                 # u index
_vc = float(((_vi * EMB).sum()) / _tot)                 # v index
CX0 = _uc / EMB_W * CANVAS - CANVAS * 0.5               # px, source space
CY0 = (_vc / EMB_H * CROP_H + CROP_Y0) - CANVAS * 0.5
XC, YC = CX0 / CANVAS * DSP, CY0 / CANVAS * DSP         # numeric display coords

# --------------------------------------------------------------------------- #
# particle system
NS = 2300
SX = rng.uniform(-0.70, 0.70, NS).astype(np.float32)
SY = rng.uniform(-0.55, 0.55, NS).astype(np.float32)
SD = rng.uniform(0.25, 1.0, NS).astype(np.float32)      # depth (1 = near/converging)
SB = (0.10 + 0.90 * rng.rand(NS) ** 3.2).astype(np.float32)
SPH = rng.uniform(0, 6.283, NS).astype(np.float32)
SF = rng.uniform(1.0, 3.4, NS).astype(np.float32)
SIG = (rng.rand(NS) > 0.5).astype(np.float32) * 2 - 1    # swirl sign
TOFX = rng.randn(NS).astype(np.float32)
TOFY = rng.randn(NS).astype(np.float32)
TM = rng.rand(NS, 1).astype(np.float32)                  # far-color mix
FAR_VX = (0.0035 + 0.0045 * rng.rand(NS)).astype(np.float32)

D = {}   # runtime grid handles


def reset():
    global TGT_X, TGT_Y, RATE, SPREAD, CONV
    D["flares"] = []
    D["streaks"] = []
    D["next_spark"] = 1.0e9
    D["next_flare"] = 1.0e9
    D["fidx"] = 0
    SD[:] = rng.uniform(0.25, 1.0, NS).astype(np.float32)
    CONV = SD > 0.55
    rs = rng.uniform(0.10, 0.26, NS).astype(np.float32)
    TGT_X = XC + TOFX * rs
    TGT_Y = YC + TOFY * rs
    RATE = (1.35 + 1.05 * rng.rand(NS)).astype(np.float32)
    SX[:] = rng.uniform(-0.70, 0.70, NS).astype(np.float32)
    SY[:] = rng.uniform(-0.55, 0.55, NS).astype(np.float32)
    # keep near particles closer to center so the vortex reads well
    near = CONV
    SX[near] *= 0.6
    SY[near] = SY[near] * 0.6 + YC * 0.85
    SY[~near] = np.clip(SY[~near], -0.42, 0.42)


def init(cw, ch, rows):
    global CW, CH, ROWS, COLS, W, H, GW, GH, X, Y, RS, HSC
    global U0, V0, M0, M1, M0B, SHAD, TXB, EB, BRG, RCE, USA, VIGC
    CW, CH = cw, ch
    ROWS = rows
    COLS = int(rows * ch * ASPECT / cw) // 2 * 2
    ROWS = ROWS // 2 * 2
    W, H = COLS * CW, ROWS * CH
    GW, GH = COLS * SS, ROWS * SS
    xs = (np.arange(GW, dtype=np.float32) + 0.5) * (CW / SS)
    ys = (np.arange(GH, dtype=np.float32) + 0.5) * (CH / SS)
    X = (((xs - W / 2) / H)[None, :] * np.ones((GH, 1), np.float32)).astype(np.float32)
    Y = (((ys - H / 2) / H)[:, None] * np.ones((1, GW), np.float32)).astype(np.float32)
    RS = np.sqrt(X * X + Y * Y)

    # static emblem sampling basis (display scale DSP about canvas center)
    cxs = (X / DSP + 0.5) * CANVAS
    cys = (Y / DSP + 0.5) * CANVAS
    u = np.clip(cxs * EMB_W / CANVAS, 0, EMB_W - 1.001).astype(np.float32)
    v = np.clip((cys - CROP_Y0) * EMB_H / CROP_H, 0, EMB_H - 1.001).astype(np.float32)
    U0, V0 = u, v
    uc = (XC / DSP + 0.5) * EMB_W                            # centroid index, u axis
    vc = ((YC / DSP + 0.5) * CANVAS - CROP_Y0) * EMB_H / CROP_H
    u1 = np.clip(uc + (U0 - uc) / 1.035, 0, EMB_W - 1.001).astype(np.float32)
    v1 = np.clip(vc + (V0 - vc) / 1.035, 0, EMB_H - 1.001).astype(np.float32)
    M0 = bil2(EMB, U0, V0)                                   # base mask sample
    M1 = bil2(EMB, u1, v1)                                   # "exhale" sample (3.5% smaller)
    M0B = blur5(M0, 3)
    gy, gx = np.gradient(M0B)
    SHAD = np.clip(0.55 + (0.45 * gx + 0.75 * gy) * 2.6
                   + (bil2(TG, U0 * 6.5 + 90, V0 * 6.5 + 40) - 0.5) * 0.10,
                   0, 1).astype(np.float32)
    TXB = bil2(TG, U0 * 9.0 + 400, V0 * 9.0 + 120).astype(np.float32)
    EB = np.clip(blur5(M0, 6) - M0, 0, 1).astype(np.float32)  # outer halo band
    BRG = np.exp(-(((X - XC) / 0.30) ** 2 + ((Y - YC) / 0.24) ** 2)).astype(np.float32)
    RCE = np.sqrt((X - XC) ** 2 + (Y - YC) ** 2).astype(np.float32)
    USA = ((X - XC) * 0.92 + (Y - YC) * 0.39).astype(np.float32)  # sweep axis coord
    VIGC = np.clip(1.06 - RS * 0.85, 0.25, 1.0).astype(np.float32)
    rr, cc0 = np.mgrid[0:ROWS, 0:COLS]
    HSC = (((rr * 73856093) ^ (cc0 * 19349663) ^ 0x5BD1E995) % 1009 / 1009.0).astype(np.float32)
    reset()


# --------------------------------------------------------------------------- #
class Streak:
    def __init__(self, x, y, vx, vy, life, tail, col):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life, self.tail, self.col = life, tail, col
        self.age = 0.0


def update_world(t, dt):
    global SX, SY
    # particle physics ------------------------------------------------------- #
    g = ease((t - 0.25) / (T_GATH - 0.5))           # vortex gain
    if g > 0.003:
        dx = TGT_X - SX
        dy = TGT_Y - SY
        k = (1 - np.exp(-dt * RATE * g * 2.2)) * CONV
        SX += dx * k
        SY += dy * k
        # tangential swirl while approaching
        dd = np.sqrt(dx * dx + dy * dy) + 1e-5
        sw = 0.055 * dt * g * CONV * (1 - g * 0.55)
        SX += -(dy / dd) * sw * SIG
        SY += (dx / dd) * sw * SIG
    if t > T_SET:                                    # slow outward release
        rf = 0.30 * ease((t - T_SET) / 16.0)
        SX += ((TGT_X - XC) * rf) * CONV * dt
        SY += ((TGT_Y - YC) * rf) * CONV * dt
    SX[~CONV] -= FAR_VX[~CONV] * dt                  # far field drift (wrapped at stamp)
    np.clip(SX, -0.90, 0.90, out=SX)

    # shooting sparks after settle ------------------------------------------- #
    if D["next_spark"] > 1e8 and t > T_SET + 1.5:
        D["next_spark"] = t + 0.8
    if t > D["next_spark"]:
        D["next_spark"] = t + prnd.uniform(5.5, 9.5)
        ang = m.radians(prnd.uniform(20, 65))
        sgn = prnd.choice((-1, 1))
        spd = prnd.uniform(0.55, 0.9)
        D["streaks"].append(Streak(prnd.uniform(-0.55, 0.55), prnd.uniform(-0.4, 0.05),
                                   sgn * m.cos(ang) * spd, m.sin(ang) * spd,
                                   prnd.uniform(0.8, 1.2), prnd.uniform(0.10, 0.20),
                                   np.array([0.94, 0.86, 0.66], np.float32)))

    # scheduled sparkler flares ---------------------------------------------- #
    if D["next_flare"] > 1e8 and t > T_SET + 2.5:
        D["next_flare"] = t + 1.2
    if t > D["next_flare"]:
        D["next_flare"] = t + prnd.uniform(5.0, 8.5)
        D["flares"].append((T_SI[D["fidx"] % 3], t + 1.0))
        D["fidx"] += 1
    D["flares"] = [(si, te) for (si, te) in D["flares"] if t - te < 1.6]

    for s_ in D["streaks"]:
        s_.age += dt
    D["streaks"] = [s_ for s_ in D["streaks"] if s_.age < s_.life]


# --------------------------------------------------------------------------- #
def put(idx, fg, r, c, ch, color, a=1.0):
    if 0 <= r < ROWS and 0 <= c < COLS:
        idx[r, c] = CIDX[ch]
        fg[r, c] = color * a


def stamp_dust(idx, fg, lum, t, amt, pmc):
    """Vectorized star/dust field: far field drifts dim and sparse,
    near motes run hot in the vortex, then get absorbed by the emblem."""
    if amt <= 0.004:
        return
    bob_x = 0.006 * np.sin(t * 0.35 + SPH)
    bob_y = 0.008 * np.sin(t * 0.28 + SPH * 1.7)
    xx = SX + bob_x
    yy = SY + bob_y
    # wrap far particles across window bounds
    wr = (xx > 0.72) | (xx < -0.72)
    xx = np.where(wr, (xx + 0.72) % 1.44 - 0.72, xx)
    edge = ss(0.72, 0.60, np.abs(xx)) * ss(0.60, 0.50, np.abs(yy))
    tw = 0.80 + 0.20 * np.sin(t * SF + SPH)
    alpha = SB * edge * tw * amt
    # near motes glow hotter while converging, then dissolve into the emblem
    dist = np.sqrt((TGT_X - SX) ** 2 + (TGT_Y - SY) ** 2)
    prox = np.exp(-dist * 9.0) * CONV * g_gate(t)
    absorb = ease((t - T_R0) / 4.5)
    near_a = alpha * (0.55 + 1.15 * prox) * ss(0.10, 0.72, SD) * (1.0 - 0.82 * absorb)
    far_a = alpha * 0.26 * ss(0.30, 0.10, SD)
    al_arr = np.where(CONV, near_a, far_a)
    # color: far = muted cool specks; near = gold, hotter with prox
    base_c = np.zeros((NS, 3), np.float32)
    base_c[:] = mix(np.array([0.60, 0.63, 0.72], np.float32),
                    np.array([0.80, 0.72, 0.55], np.float32), TM) * 0.85
    pm_ = np.clip(prox, 0, 1)
    hot = mix(np.array([0.55, 0.47, 0.30], np.float32),
              np.array([1.00, 0.86, 0.55], np.float32), pm_[:, None])
    base_c[CONV] = hot[CONV]
    c = ((W * 0.5 + xx * H) / CW).astype(np.int32)
    r = ((H * 0.5 + yy * H) / CH).astype(np.int32)
    inb = (c >= 0) & (c < COLS) & (r >= 0) & (r < ROWS)
    rb = np.clip(r, 0, ROWS - 1)
    cb = np.clip(c, 0, COLS - 1)
    occl = np.zeros(NS, bool)
    occl[inb] = pmc[rb[inb], cb[inb]] > 0.55
    ok = inb & (al_arr > 0.10) & (~occl)
    ii = np.flatnonzero(ok)
    if len(ii) == 0:
        return
    c, r, al = c[ii], r[ii], al_arr[ii]
    keep = al > lum[r, c] * 0.62
    ii2 = ii[keep]
    c, r, al = c[keep], r[keep], al[keep]
    if len(al) == 0:
        return
    b = np.clip(0.24 + 1.1 * al, 0, 1)
    ch = np.where(b < 0.16, CIDX["."],
                  np.where(b < 0.34, CIDX[":"],
                           np.where(b < 0.60, CIDX["+"],
                                    np.where(b < 0.85, CIDX["*"], CIDX["@"]))))
    idx[r, c] = ch
    fg[r, c] = base_c[ii2] * np.clip(0.35 + 0.95 * al, 0, 1)[:, None] * 0.8 * VIGC[r, c][:, None]


def g_gate(t):
    return ease((t - 0.25) / (T_GATH - 0.5))


def star_bright(t, si):
    """Static twinkle brightness of sparkle si at time t (0 before ignition)."""
    gate = ss(T_S[si] - 0.30, T_S[si] + 0.12, t)
    return (0.70 + 0.26 * m.sin(t * STAR_F[si] + STAR_P[si])) * gate


def stamp_sparkle(si, idx, fg, t, pmc):
    """4-ray sparkle sprite with optional flare + ignition ring."""
    sx, sy, sz = STARS[si]
    sx, sy, sz = sx * DSP, sy * DSP, sz * DSP
    fl = 0.0
    for (fsi, te) in D["flares"]:
        if fsi == si:
            age = t - te
            fl += m.exp(-((age / 0.42) ** 2)) * 1.25
    b = star_bright(t, si) + fl
    if b <= 0.02:
        return
    cc = int((W * 0.5 + sx * H) / CW)
    rr = int((H * 0.5 + sy * H) / CH)
    rx = int(sz * H / CW / 2) + 2
    ry = int(sz * H / CH / 2) + 2
    s2 = sz * sz
    for dr in range(-ry, ry + 1):
        for dc in range(-rx, rx + 1):
            r2, c2 = rr + dr, cc + dc
            if not (0 <= r2 < ROWS and 0 <= c2 < COLS) or pmc[r2, c2] > 0.55:
                continue
            lx = dc * CW / H
            ly = dr * CH / H
            d2 = lx * lx + ly * ly
            core = m.exp(-d2 / (0.36 * s2))
            armx = m.exp(-(abs(lx) * 1.10) / sz) * m.exp(-((abs(ly) * 2.6 / sz) ** 2))
            army = m.exp(-(abs(ly) * 1.10) / sz) * m.exp(-((abs(lx) * 2.6 / sz) ** 2))
            I = b * (0.52 * core + 0.70 * armx + 0.70 * army) * VIGC[r2, c2]
            if I < 0.045:
                continue
            ch = ("@" if I > 1.05 else "#" if I > 0.80 else "*"
                  if I > 0.50 else "+" if I > 0.24 else ":" if I > 0.11 else ".")
            a = min(1.0, 0.38 + 0.75 * I)
            col = mix(SPARK_C, G3, float(np.clip(0.9 - I, 0, 1)))
            put(idx, fg, r2, c2, ch, col, a)
    # ignition / flare ring
    if fl > 0.05:
        for (fsi, te) in D["flares"]:
            if fsi != si:
                continue
            age = t - te
            kk = age / 0.75
            if 0 <= kk < 1:
                rad = (0.035 + 0.13 * kk) * DSP
                n = 26
                fade = (1 - kk) * fl * 0.7
                for k in range(n):
                    ang = 6.283185 * k / n
                    xe = sx + m.cos(ang) * rad
                    ye = sy + m.sin(ang) * rad
                    c2 = int((W * 0.5 + xe * H) / CW)
                    r2 = int((H * 0.5 + ye * H) / CH)
                    if 0 <= r2 < ROWS and 0 <= c2 < COLS and pmc[r2, c2] < 0.55:
                        ch = "+" if k % 2 else "."
                        put(idx, fg, r2, c2, ch, SPARK_C, fade)


def stamp_streak(s_, idx, fg, pmc):
    hx = s_.x + s_.vx * s_.age
    hy = s_.y + s_.vy * s_.age
    sp = m.hypot(s_.vx, s_.vy)
    dx, dy = s_.vx / sp, s_.vy / sp
    fade = m.sin(m.pi * min(1.0, s_.age / s_.life)) ** 0.7
    if fade < 0.02:
        return
    if abs(dy) < 0.38 * abs(dx):
        tc = "-"
    elif abs(dx) < 0.38 * abs(dy):
        tc = "|"
    elif dx * dy > 0:
        tc = "\\"
    else:
        tc = "/"
    n = max(5, int(s_.tail * H / (CW * 0.8)))
    for k in range(n):
        f = k / n
        c = int((W / 2 + (hx - dx * s_.tail * f) * H) / CW)
        r = int((H / 2 + (hy - dy * s_.tail * f) * H) / CH)
        b = (1 - f) ** 1.3 * fade
        if b < 0.08 or not (0 <= r < ROWS and 0 <= c < COLS) or pmc[r, c] > 0.55:
            continue
        ch = "@" if k == 0 else (tc if b > 0.32 else ".")
        put(idx, fg, r, c, ch, s_.col, min(1.0, 0.35 + b) * VIGC[r, c])


# --------------------------------------------------------------------------- #
def bloom(img):
    b = np.clip(img - 0.45, 0, None)
    out = img
    for f, w_ in ((2, 0.40), (4, 0.30)):
        s_ = b.reshape(GH // f, f, GW // f, f, 3).mean((1, 3))
        for _ in range(2):
            s_ = (s_ * 2 + np.roll(s_, 1, 0) + np.roll(s_, -1, 0)
                  + np.roll(s_, 1, 1) + np.roll(s_, -1, 1)) / 6
        out = out + w_ * np.repeat(np.repeat(s_, f, 0), f, 1)
    return out


def render_cells(t, dt):
    S["last"] = t
    update_world(t, dt)

    dust_amt = ease(t / 1.1) * 0.85
    rise_k = ease((t - T_R0) / T_RD)

    # breathing: blend toward the 3.5%-smaller sample after settle
    hbp = m.sin(6.283185 * (t - T_SET) / HB) if t > T_SET else 0.0
    settle_k = ease((t - T_SET) / 2.5)
    kb = 0.5 + 0.5 * hbp * 0.9 * settle_k
    M = (M0 * (1.0 - kb) + M1 * kb).astype(np.float32)

    # radial reveal gate (opens outward from the heart of the eagle)
    gate_r = ease((t - (T_R0 + 0.25)) / (T_RD * 0.80))
    rg = 0.055 + 0.58 * gate_r
    A = rise_k * (1.0 - ss(rg - 0.05, rg + 0.05, RCE))

    # emissive: surge right after reveal, heartbeat after settle
    surge = 1.0 + 1.05 * m.exp(-(((t - (T_R0 + T_RD)) / 1.6) ** 2)) * ease(
        (t - T_R0 - T_RD + 1.0) / 0.8)
    heart = 0.055 * max(0.0, hbp) * settle_k
    em = surge * (0.98 + heart)

    # sweep bands: ignition sweep once, then periodic gentle sweep
    k1 = ease((t - (T_R0 + 1.0)) / 1.8)
    band1 = (np.exp(-(((USA - (0.60 - 1.2 * k1)) / 0.16) ** 2))
             * ((k1 > 0) & (k1 < 1)) * 0.9)
    if t > T_SET:
        tt = (t - T_SET) % SWEEP_P / SWEEP_P
        pos = -0.62 + 1.24 * tt
        amp = m.sin(m.pi * min(1.0, max(0.0, tt))) ** 0.8 * 0.55
        band = np.exp(-(((USA - pos) / 0.13) ** 2)) * amp
    else:
        band = 0.0
    sweep = band1 + band

    # ---- compose ---- #
    sp = np.empty((GH, GW, 3), np.float32)
    sp[:] = BG
    fog = (0.85 * bil2(TG, X * 2.6 + t * 0.008, Y * 2.6 + t * 0.004) + 0.35)
    glow = ((0.022 + 0.032 * A) * BRG * fog)[..., None]
    sp += BG_GLOW[None, None, :] * glow
    fogg = np.clip(fog - 0.9, 0, 1)[..., None]
    sp += np.array([[0.62, 0.54, 0.42]], np.float32).reshape(1, 1, 3) * (fogg * 0.010)

    sh = SHAD
    cc = mix(G1, G2, ss(0.0, 0.55, sh)[..., None])
    cc = mix(cc, G3, ss(0.52, 1.0, sh)[..., None])
    cc = cc * (0.84 + 0.34 * TXB)[..., None]
    col = sp + (M * A)[..., None] * cc * em
    col += (EB * A)[..., None] * RIM_C * (0.22 + 0.06 * m.sin(t * 0.7))
    col += (M * A * sweep)[..., None] * SWEEP_C * 0.85

    pm = A * (M > 0.5)
    img = col

    img = bloom(img)
    img = 1 - np.exp(-2.0 * np.clip(img, 0, None))
    img = img * (1 - 0.30 * ss(0.45, 0.95, RS))[..., None] * ease(t / 1.0)
    cells = img.reshape(ROWS, SS, COLS, SS, 3).mean((1, 3))
    pmc = pm.reshape(ROWS, SS, COLS, SS).mean((1, 3))

    lum = 0.30 * cells[..., 0] + 0.60 * cells[..., 1] + 0.10 * cells[..., 2]
    li = np.clip(lum, 0, 1) ** 0.72
    ri = np.clip((li + (HSC - 0.5) * 0.07) * NR, 0, NR).astype(np.int32)
    solid = pmc > 0.55
    ri = np.where(solid, np.maximum(ri, 3), ri)
    idx = ri.astype(np.int32)
    fg = np.clip(cells * 1.15, 0, 1).astype(np.float32)

    stamp_dust(idx, fg, li, t, dust_amt, pmc)
    for s_ in D["streaks"]:
        stamp_streak(s_, idx, fg, pmc)
    for si in range(3):
        stamp_sparkle(si, idx, fg, t, pmc)

    q = np.clip((np.clip(fg, 0, 1) * (QL - 0.01)).astype(np.int16), 0, QL - 1)
    return idx, q


def plan_updates(idx, q, d_idx, d_q, budget):
    same = idx == d_idx
    delta = np.abs(q - d_q).max(axis=2)
    blank_both = (idx == 0) & (d_idx == 0)
    need = (~blank_both) & ((~same) | (delta >= 2))
    cells = np.flatnonzero(need)
    if len(cells) > budget:
        prio = ((~same).astype(np.int16) * 6 + delta).ravel()[cells]
        top = np.argpartition(-prio, budget)[:budget]
        cells = cells[top]
    return cells


S = {"last": 0.0}


def main():
    import tkinter as tk
    import tkinter.font as tkf

    root = tk.Tk()
    root.title("Syrian Emblem - ASCII")
    root.resizable(False, False)
    root.bind("<Escape>", lambda e: root.destroy())
    fams = set(tkf.families())
    mono = next((f for f in ("Cascadia Mono", "Consolas", "Courier New",
                             "DejaVu Sans Mono", "Courier") if f in fams), "Courier")
    scr_h = root.winfo_screenheight()
    fnt = tkf.Font(root=root, family=mono, size=SIZE, weight="bold")
    ch_ = fnt.metrics("linespace")
    cw_ = fnt.measure("M")
    rows = min(MAXROWS, (scr_h - 110) // ch_)
    init(cw_, ch_, rows)
    root.geometry(f"{W}x{H}+{(root.winfo_screenwidth() - W) // 2}"
                  f"+{max(0, (scr_h - H) // 2 - 20)}")
    cv = tk.Canvas(root, width=W, height=H, bg="#070503", highlightthickness=0)
    cv.pack()

    items = np.zeros((ROWS, COLS), dtype=object)
    items[:] = 0
    d_idx = np.zeros((ROWS, COLS), np.int32)
    d_q = np.zeros((ROWS, COLS, 3), np.int16)
    hexc = {}
    st = {"t0": time.perf_counter(), "budget": 2600, "cost": 0.012}

    def hx(rgb):
        k = (int(rgb[0]), int(rgb[1]), int(rgb[2]))
        s_ = hexc.get(k)
        if s_ is None:
            s_ = "#%02x%02x%02x" % tuple(v * 255 // (QL - 1) for v in k)
            hexc[k] = s_
        return s_

    def restart(_=None):
        st["t0"] = time.perf_counter()
        reset()
        d_idx[:] = 0
        d_q[:] = 0

    root.bind("r", restart)
    root.bind("R", restart)

    def tick():
        t0 = time.perf_counter()
        t = t0 - st["t0"]
        dt = min(max(t - S["last"], 0.0), 0.1)
        idx, q = render_cells(t, dt)
        cells = plan_updates(idx, q, d_idx, d_q, st["budget"])
        t1 = time.perf_counter()
        for f in cells:
            r_, c_ = divmod(int(f), COLS)
            ch = RAMP[idx[r_, c_]]
            fill = hx(q[r_, c_])
            it = items[r_, c_]
            if it == 0:
                if ch == " ":
                    d_idx[r_, c_] = 0
                    d_q[r_, c_] = q[r_, c_]
                    continue
                items[r_, c_] = cv.create_text((c_ + 0.5) * CW, (r_ + 0.5) * CH,
                                               text=ch, fill=fill, font=fnt,
                                               anchor="center")
            else:
                cv.itemconfig(it, text=ch, fill=fill)
            d_idx[r_, c_] = idx[r_, c_]
            d_q[r_, c_] = q[r_, c_]
        if len(cells) > 50:
            per = (time.perf_counter() - t1) / len(cells)
            st["cost"] = 0.7 * st["cost"] + 0.3 * per
            st["budget"] = int(min(12000, max(400, (TK_MS / 1000.0) / max(st["cost"], 1e-6))))
        el = (time.perf_counter() - t0) * 1000
        root.after(max(1, int(1000 / FPS - el)), tick)

    root.after(100, tick)
    root.mainloop()


if __name__ == "__main__":
    main()
