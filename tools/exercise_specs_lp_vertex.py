"""LP 最佳頂點課程的練習 notebook 內容。"""

SETUP = r'''
import itertools, math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import animation
from IPython.display import HTML, display
from scipy.optimize import linprog
plt.rcParams["animation.embed_limit"] = 50

# 本課的產品組合：max 3x + 5y，限制 Ax <= b（工站 1、工站 2、工站 3 烤漆）, x, y >= 0
c = np.array([3.0, 5.0])
A = np.array([[1.0, 0.0], [0.0, 2.0], [3.0, 2.0]])
b = np.array([4.0, 12.0, 18.0])
NAMES = ["station 1: x <= 4", "station 2: 2y <= 12", "station 3: 3x + 2y <= 18"]

def solve_lp(c, A, b):
    """max c·x, Ax <= b, x >= 0。回傳 (最佳值, 最佳解, 影子價格)。"""
    r = linprog(-np.asarray(c), A_ub=A, b_ub=b, bounds=[(0, None)] * len(c), method="highs")
    assert r.status == 0, r.message
    return -r.fun, r.x, -r.ineqlin.marginals

def vertices(A, b):
    """兩變數：把限制與 x = 0、y = 0 兩兩取等號，留下可行的交點。"""
    AA = np.vstack([A, -np.eye(2)]); bb = np.r_[b, 0, 0]
    pts = []
    for i, j in itertools.combinations(range(len(AA)), 2):
        M = AA[[i, j]]
        if abs(np.linalg.det(M)) < 1e-12: continue
        p = np.linalg.solve(M, bb[[i, j]])
        if np.all(AA @ p <= bb + 1e-9) and not any(np.allclose(p, q) for q in pts): pts.append(p)
    ctr = np.mean(pts, axis=0)
    return sorted(pts, key=lambda p: math.atan2(p[1] - ctr[1], p[0] - ctr[0]))

def plot_region(ax, A, b, names=NAMES, xmax=8, ymax=10):
    ax.clear()
    V = np.array(vertices(A, b))
    ax.fill(V[:, 0], V[:, 1], color="#e4572e", alpha=.15)
    xs = np.linspace(0, xmax, 2)
    for (a1, a2), bi, nm in zip(A, b, names):
        if abs(a2) > 1e-12: ax.plot(xs, (bi - a1 * xs) / a2, "--", lw=1.4, label=nm)
        else: ax.axvline(bi / a1, ls="--", lw=1.4, label=nm, color="#3d8b5f")
    ax.set_xlim(0, xmax); ax.set_ylim(0, ymax); ax.set_xlabel("x (product A)"); ax.set_ylabel("y (product B)")
    ax.grid(alpha=.3); ax.legend(fontsize=8, loc="upper right")
    return V

def animate_isoprofit(c, A, b, names=NAMES, steps=24):
    """等利潤線從 0 平移到最佳值，最後停在最佳頂點。"""
    z, x, _ = solve_lp(c, A, b)
    fig, ax = plt.subplots(figsize=(5.6, 5))
    xs = np.linspace(0, 8, 2)
    def upd(k):
        plot_region(ax, A, b, names)
        zk = z * k / (steps - 1)
        ax.plot(xs, (zk - c[0] * xs) / c[1], color="#2a6f97", lw=2.5)
        ax.set_title(f"profit line z = {zk:.1f}")
        if k == steps - 1: ax.plot(*x, "o", color="#e4572e", ms=10); ax.annotate(f"optimum ({x[0]:g}, {x[1]:g})", x, xytext=(8, 8), textcoords="offset points")
    anim = animation.FuncAnimation(fig, upd, frames=steps, interval=120)
    plt.close(fig)
    return HTML(anim.to_jshtml())
'''

EXERCISES = [
dict(id="e1", tier="ug", title="A 的專用線只剩 1 小時",
statement="工站 1 維修，限制式從 x ≤ 4 改成 x ≤ 1，其他不變。新的最大利潤是多少（千元）？",
hint="先畫出新的可行域，列出所有頂點：(0,0)、(1,0)、(1,?)、(0,6)… 逐一代入 3x + 5y。",
starter='''b1 = np.array([1.0, 12.0, 18.0])

# TODO：列出 vertices(A, b1)，逐一代入 c @ p，取最大
answer = None''',
solution='''b1 = np.array([1.0, 12.0, 18.0])
for p in vertices(A, b1): print(np.round(p, 3), "利潤", c @ p)
answer = max(c @ p for p in vertices(A, b1))
assert abs(answer - solve_lp(c, A, b1)[0]) < 1e-9     # 和 solver 一致
check(answer)''',
viz='''animate_isoprofit(c, A, b1, names=["station 1: x <= 1", NAMES[1], NAMES[2]])''',
answer=33),

dict(id="e2", tier="ug", title="烤漆線加班 1 小時值多少錢",
statement="工站 3（共用烤漆）每週產能從 18 小時加到 19 小時。不用重新求解，最大利潤會變成多少？",
hint="最佳頂點由 2y = 12 與 3x + 2y = b₃ 決定。把 x 寫成 b₃ 的函數，z 對 b₃ 的斜率就是影子價格。",
starter='''z, x, pi = solve_lp(c, A, b)
print("目前利潤", z, "影子價格", pi)

# TODO：用影子價格推出 b3 = 19 時的利潤，再用 solve_lp 驗證
answer = None''',
solution='''z, x, pi = solve_lp(c, A, b)
answer = z + pi[2] * 1
assert abs(answer - solve_lp(c, A, b + [0, 0, 1])[0]) < 1e-9
check(answer)''',
viz='''# 參數分析：利潤 z(b3) 是分段線性的凹函數，斜率就是影子價格
bs = np.linspace(0, 30, 121)
zs = [solve_lp(c, A, np.array([4, 12, t]))[0] for t in bs]
plt.figure(figsize=(6, 3.6)); plt.plot(bs, zs, color="#2a6f97", lw=2.5)
plt.scatter([18, 19], [36, answer], color="#e4572e", zorder=3)
plt.xlabel("b3 (paint-line hours)"); plt.ylabel("max profit"); plt.grid(alpha=.3)
plt.title("slope between 12 and 24 h = shadow price 1"); plt.show()''',
answer=37),

dict(id="e3", tier="ug", title="A 的利潤漲到多少，最佳解會換頂點",
statement="B 的利潤固定為 5。A 的單位利潤 c<sub>A</sub> 至少要多少，頂點 (4, 3) 才會成為最佳解（與 (2, 6) 同分也算）？",
hint="等利潤線的斜率是 −c<sub>A</sub>/5，烤漆限制的斜率是 −3/2。兩者相等時，整條邊上的點都是最佳解。",
starter='''# TODO：解 cA * 4 + 5 * 3 >= cA * 2 + 5 * 6 的最小 cA（手算），再用掃描驗證
answer = None''',
solution='''# (4, 3) 不輸 (2, 6)：4cA + 15 >= 2cA + 30  ->  cA >= 7.5
answer = 7.5
for cA in [7.4, 7.5, 7.6]:
    z, x, _ = solve_lp([cA, 5], A, b)
    print(cA, "最佳值", round(z, 3), "(4,3) 的值", 4 * cA + 15)
check(answer)''',
viz='''# 動畫：cA 從 3 漲到 10，等利潤線慢慢轉，最佳頂點在 7.5 從 (2, 6) 跳到 (4, 3)
fig, ax = plt.subplots(figsize=(5.6, 5)); xs = np.linspace(0, 8, 2)
cas = np.linspace(3, 10, 29)
def upd(k):
    cA = cas[k]; z, x, _ = solve_lp([cA, 5], A, b)
    plot_region(ax, A, b); ax.plot(xs, (z - cA * xs) / 5, color="#2a6f97", lw=2.5)
    ax.plot(*x, "o", color="#e4572e", ms=10); ax.set_title(f"cA = {cA:.2f}: optimum ({x[0]:.0f}, {x[1]:.0f})")
anim = animation.FuncAnimation(fig, upd, frames=len(cas), interval=250); plt.close(fig)
HTML(anim.to_jshtml())''',
answer=7.5),

dict(id="g1", tier="grad", title="B 的利潤變 6，B 線的影子價格",
statement="B 的單位利潤從 5 改成 6，其他不變（最佳頂點仍是 (2, 6)）。用互補鬆弛算出工站 2（B 專用線）的影子價格 u<sub>2</sub>。",
hint="x > 0 仍給 u<sub>3</sub> = 1。第二條對偶限制變成 2u<sub>2</sub> + 2u<sub>3</sub> = 6。",
starter='''c6 = np.array([3.0, 6.0])

# TODO：手算互補鬆弛，再解對偶 LP：min b·u, A^T u >= c6, u >= 0 驗證
answer = None''',
solution='''c6 = np.array([3.0, 6.0])
r = linprog(b, A_ub=-A.T, b_ub=-c6, bounds=[(0, None)] * 3, method="highs")   # 對偶 LP
u = r.x
print("對偶解 u =", u, "對偶值", r.fun, "原問題", solve_lp(c6, A, b)[0])
answer = u[1]
check(answer)''',
viz=None,
answer=2),

dict(id="g2", tier="grad", title="有幾個基本解是不可行的",
statement="兩個變數、5 條邊界線（3 條限制加 x = 0、y = 0）。任挑 2 條取等號解出的點叫基本解，共 8 個（有兩對平行線）。其中有幾個落在可行域外？",
hint="逐對列出交點，例如 x = 4 與 y = 6 交在 (4, 6)，代入烤漆限制 3·4 + 2·6 = 24 > 18。",
starter='''AA = np.vstack([A, -np.eye(2)]); bb = np.r_[b, 0, 0]

# TODO：對 itertools.combinations(range(5), 2) 的每一對，解出交點（跳過平行），判斷是否滿足 AA @ p <= bb
answer = None''',
solution='''AA = np.vstack([A, -np.eye(2)]); bb = np.r_[b, 0, 0]
basic = []
for i, j in itertools.combinations(range(5), 2):
    M = AA[[i, j]]
    if abs(np.linalg.det(M)) < 1e-12: continue
    p = np.linalg.solve(M, bb[[i, j]])
    basic.append((p, bool(np.all(AA @ p <= bb + 1e-9))))
for p, ok in basic: print(np.round(p, 2), "可行" if ok else "不可行")
answer = sum(not ok for _, ok in basic)
check(answer)''',
viz='''fig, ax = plt.subplots(figsize=(5.6, 5)); plot_region(ax, A, b, xmax=8, ymax=10)
for p, ok in basic: ax.plot(*p, "o" if ok else "x", color="#3d8b5f" if ok else "#e4572e", ms=10, mew=3)
ax.set_title("basic solutions: o feasible (vertices), x infeasible"); plt.show()''',
answer=3),

dict(id="g3", tier="grad", title="弱對偶：不解模型就拿到上界",
statement="u = (3, 2.5, 0) 滿足對偶的兩條限制。它給原問題的利潤上界是多少？和真正的 36 差多少，就是這組「價格」的對偶間隙。",
hint="上界 = bᵀu = 4u<sub>1</sub> + 12u<sub>2</sub> + 18u<sub>3</sub>。",
starter='''u = np.array([3.0, 2.5, 0.0])

# TODO：先檢查 A.T @ u >= c（對偶可行），再算 b @ u
answer = None''',
solution='''u = np.array([3.0, 2.5, 0.0])
assert np.all(A.T @ u >= c - 1e-9), "不是對偶可行解，就不保證是上界"
answer = b @ u
print("上界", answer, "真正最佳", solve_lp(c, A, b)[0], "對偶間隙", answer - 36)
check(answer)''',
viz=None,
answer=42),

dict(id="p1", tier="pro", title="工作日曆換算可用產能",
statement="烤漆線一週 5 天、每天 2 班、每班 8 小時。先扣掉每週保養 4 小時，剩下的工時再乘上稼動率 85%。模型裡的 b<sub>3</sub> 應該填多少小時？",
hint="(5 × 2 × 8 − 4) × 0.85。實務上這張表從 ERP 的工作日曆讀進來。",
starter='''calendar = pd.DataFrame({"day": ["Mon", "Tue", "Wed", "Thu", "Fri"], "shifts": 2, "hours_per_shift": 8})
maintenance, oee = 4, 0.85

# TODO
answer = None''',
solution='''calendar = pd.DataFrame({"day": ["Mon", "Tue", "Wed", "Thu", "Fri"], "shifts": 2, "hours_per_shift": 8})
maintenance, oee = 4, 0.85
answer = (calendar.shifts * calendar.hours_per_shift).sum() - maintenance
answer = round(answer * oee, 6)
print("b3 =", answer, "，新的最佳利潤", solve_lp(c, A, np.array([4, 12, answer]))[0])
check(answer)''',
viz=None,
answer=64.6),

dict(id="p2", tier="pro", title="影子價格保證到幾小時",
statement="業務想把烤漆線從 18 小時加班到 30 小時。影子價格 1 千元／小時，最多只能用到 b<sub>3</sub> 等於多少小時？",
hint="x = (b<sub>3</sub> − 12) / 3 不能超過 A 線上限 4。也可以掃描 b<sub>3</sub>，看影子價格在哪裡掉下來。",
starter='''# TODO：掃描 b3，找出影子價格 pi[2] 仍等於 1 的最大 b3
answer = None''',
solution='''grid = np.arange(18, 30.01, 0.5)
pis = [solve_lp(c, A, np.array([4, 12, t]))[2][2] for t in grid]
for t, p in zip(grid, pis): print(t, round(p, 3))
answer = 12 + 3 * 4          # x = (b3 - 12) / 3 <= 4
check(answer)''',
viz='''plt.figure(figsize=(6, 3.2)); plt.step(grid, pis, where="post", color="#e4572e", lw=2.5)
plt.axvline(answer, ls="--", color="grey"); plt.xlabel("b3"); plt.ylabel("shadow price of station 3")
plt.title("the shadow price is only valid up to 24 h"); plt.grid(alpha=.3); plt.show()''',
answer=24),

dict(id="p3", tier="pro", title="加班 12 小時真的划算嗎",
statement="烤漆線從 18 加班到 30 小時，加班費每小時 0.6 千元。實際的淨利增加是多少（千元，虧損填負數）？（直接拿「影子價格 × 12」去算會以為賺 4.8，這就是忽略適用範圍的代價。）",
hint="b<sub>3</sub> ≥ 24 之後最佳解停在 (4, 6)，利潤 42。淨增 = (42 − 36) − 12 × 0.6。",
starter='''# TODO：重新求解 b3 = 30 的利潤，扣掉加班費
answer = None''',
solution='''z18 = solve_lp(c, A, b)[0]
z30 = solve_lp(c, A, np.array([4, 12, 30]))[0]
answer = round((z30 - z18) - 12 * 0.6, 6)
print("利潤增加", z30 - z18, "加班費", 12 * 0.6, "淨增", answer, "（天真估計 4.8）")
check(answer)''',
viz=None,
answer=-1.2),

dict(id="d1", tier="phd", title="退化頂點有幾個基底",
statement="在本課的 LP 加上包裝線限制 x + y ≤ 8，它剛好通過最佳頂點 (2, 6)，讓 (2, 6) 變成退化頂點。加上 4 個鬆弛變數後共有 6 個變數、4 條等式。最佳頂點 (2, 6) 對應幾個不同的可行基底？",
hint="x、y、s<sub>1</sub> 一定在基底裡。剩下一個位置從 s<sub>2</sub>、s<sub>3</sub>、s<sub>4</sub> 裡挑。用程式把 C(6, 4) = 15 種挑法全部列出：基底矩陣要可逆、解要非負、而且等於 (2, 6)。",
starter='''A4 = np.vstack([A, [1.0, 1.0]]); b4 = np.r_[b, 8.0]
S = np.hstack([A4, np.eye(4)])          # 標準型 [A | I] [x; s] = b
cols = ["x", "y", "s1", "s2", "s3", "s4"]

# TODO：對 itertools.combinations(range(6), 4) 逐一檢查
answer = None''',
solution='''A4 = np.vstack([A, [1.0, 1.0]]); b4 = np.r_[b, 8.0]
S = np.hstack([A4, np.eye(4)])
cols = ["x", "y", "s1", "s2", "s3", "s4"]
bases = []
for B in itertools.combinations(range(6), 4):
    M = S[:, B]
    if abs(np.linalg.det(M)) < 1e-12: continue
    xB = np.linalg.solve(M, b4)
    full = np.zeros(6); full[list(B)] = xB
    if np.all(xB >= -1e-9) and np.allclose(full[:2], [2, 6]):
        bases.append([cols[i] for i in B]); print("基底", [cols[i] for i in B], "值", np.round(full, 3))
answer = len(bases)
check(answer)''',
viz=None,
answer=3),

dict(id="d2", tier="phd", title="Klee–Minty：Dantzig 規則要幾次樞紐",
statement="n 維 Klee–Minty 問題：max Σ<sub>j</sub> 2<sup>n−j</sup>x<sub>j</sub>，限制 2Σ<sub>j&lt;i</sub> 2<sup>i−j</sup>x<sub>j</sub> + x<sub>i</sub> ≤ 5<sup>i</sup>（i = 1…n），x ≥ 0。從原點出發，用 Dantzig 規則（縮減成本最大者進基、最小比值者出基）跑單形法。n = 5 時總共做幾次樞紐？",
hint="先寫好表格（tableau）單形法，跑 n = 2、3、4 得到 3、7、15，找規律。再想為什麼：n 維的路徑 = 走完 n − 1 維的路徑，跨到另一面，再倒著走一次。",
starter='''def klee_minty(n):
    cvec = np.array([2.0 ** (n - 1 - j) for j in range(n)])
    M = np.eye(n); bvec = np.array([5.0 ** (i + 1) for i in range(n)])
    for i in range(n):
        for j in range(i): M[i, j] = 2.0 ** (i - j + 1)
    return cvec, M, bvec

def simplex_dantzig(cvec, M, bvec):
    """標準表格單形法（max, Mx <= b, x >= 0），回傳 (樞紐次數, 最佳值, 走過的頂點)。"""
    # TODO
    ...

answer = None   # TODO：simplex_dantzig(*klee_minty(5)) 的樞紐次數''',
solution='''def klee_minty(n):
    cvec = np.array([2.0 ** (n - 1 - j) for j in range(n)])
    M = np.eye(n); bvec = np.array([5.0 ** (i + 1) for i in range(n)])
    for i in range(n):
        for j in range(i): M[i, j] = 2.0 ** (i - j + 1)
    return cvec, M, bvec

def simplex_dantzig(cvec, M, bvec):
    m, n = M.shape
    T = np.zeros((m + 1, n + m + 1)); T[:m, :n] = M; T[:m, n:n + m] = np.eye(m); T[:m, -1] = bvec; T[-1, :n] = -cvec
    basis = list(range(n, n + m)); path = [np.zeros(n)]; pivots = 0
    while True:
        j = int(np.argmin(T[-1, :-1]))
        if T[-1, j] >= -1e-9: break                       # 沒有可以變好的方向：最佳
        ratios = [T[i, -1] / T[i, j] if T[i, j] > 1e-12 else np.inf for i in range(m)]
        i = int(np.argmin(ratios))
        T[i] /= T[i, j]
        for k in range(m + 1):
            if k != i: T[k] -= T[k, j] * T[i]
        basis[i] = j; pivots += 1
        x = np.zeros(n + m); x[basis] = T[:m, -1]; path.append(x[:n].copy())
    return pivots, T[-1, -1], path

for n in range(2, 9):
    k, z, _ = simplex_dantzig(*klee_minty(n))
    print(f"n = {n}: 樞紐 {k} 次，2^n - 1 = {2 ** n - 1}，最佳值 {z:g}")
answer = simplex_dantzig(*klee_minty(5))[0]
check(answer)''',
viz='''# 左：樞紐次數隨 n 指數成長。右：n = 2 時單形法走遍 4 個頂點的路徑
ns = range(2, 11); ks = [simplex_dantzig(*klee_minty(n))[0] for n in ns]
_, _, path = simplex_dantzig(*klee_minty(2)); P = np.array(path)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
a1.semilogy(list(ns), ks, "o-", color="#e4572e"); a1.set_xlabel("n"); a1.set_ylabel("pivots (log)"); a1.grid(alpha=.3); a1.set_title("pivots = 2^n - 1")
cv, M2, b2 = klee_minty(2); V = np.array(vertices(M2, b2))
a2.fill(V[:, 0], V[:, 1], color="#e4572e", alpha=.15); a2.plot(P[:, 0], P[:, 1], "o-", color="#2a6f97", lw=2)
for k, p in enumerate(P): a2.annotate(str(k), p, xytext=(6, 4), textcoords="offset points")
a2.set_title("n = 2: simplex visits every vertex"); a2.grid(alpha=.3); plt.show()''',
answer=31),

dict(id="d3", tier="phd", title="μ 要降到多小才夠準",
statement="用對數障礙法解本課的 LP：max cᵀx + μ Σ log s<sub>i</sub>，s = b − Ax，非負限制 x ≥ 0、y ≥ 0 也當成不等式（共 m = 5 條）。要保證 x(μ) 的利潤離最佳值不到 0.01 千元，μ 最大可以取多少？",
hint="u<sub>i</sub> = μ / s<sub>i</sub> 是對偶可行解，所以 最佳值 − cᵀx(μ) ≤ bᵀu − cᵀx(μ) = Σ u<sub>i</sub>s<sub>i</sub> = m·μ。用牛頓法算出中心路徑，驗證間隙真的等於 m·μ。",
starter='''AA = np.vstack([A, -np.eye(2)]); bb = np.r_[b, 0, 0]     # 5 條不等式
m = len(bb)

def central_point(mu, x0):
    """牛頓法解 max c·x + mu * sum(log(bb - AA x))，回傳 x(mu)。"""
    # TODO：梯度 c - mu * AA.T @ (1/s)，Hessian -mu * AA.T @ diag(1/s^2) @ AA，回溯步長保持 s > 0
    ...

answer = None   # TODO：要讓 m * mu <= 0.01''',
solution='''AA = np.vstack([A, -np.eye(2)]); bb = np.r_[b, 0, 0]
m = len(bb)

def central_point(mu, x0):
    x = np.array(x0, float)
    for _ in range(100):
        s = bb - AA @ x
        g = c - mu * AA.T @ (1 / s)
        H = -mu * AA.T @ np.diag(1 / s ** 2) @ AA
        dx = -np.linalg.solve(H, g); t = 1.0
        while np.any(bb - AA @ (x + t * dx) <= 0): t /= 2
        x = x + t * dx
        if np.linalg.norm(dx) < 1e-12: break
    return x

x = np.array([1.0, 1.0]); path = []
for mu in [100, 40, 20, 10, 5, 2, 1, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002]:
    x = central_point(mu, x); s = bb - AA @ x; u = mu / s
    path.append((mu, *x))
    print(f"mu = {mu:<6} x = ({x[0]:.4f}, {x[1]:.4f})  primal {c @ x:.4f}  dual {bb @ u:.4f}  gap {bb @ u - c @ x:.4f} = m*mu {m * mu:.4f}")
answer = 0.01 / m
check(answer)''',
viz='''# 動畫：中心路徑從可行域內部走向最佳頂點 (2, 6)
fig, ax = plt.subplots(figsize=(5.6, 5)); P = np.array(path)
def upd(k):
    plot_region(ax, A, b); ax.plot(P[:k + 1, 1], P[:k + 1, 2], "-", color="#1d1d1b", lw=2)
    ax.plot(P[k, 1], P[k, 2], "o", color="#2a6f97", ms=9); ax.plot(2, 6, "*", color="#e4572e", ms=14)
    ax.set_title(f"mu = {P[k, 0]:g}, duality gap = 5 mu = {5 * P[k, 0]:g}")
anim = animation.FuncAnimation(fig, upd, frames=len(P), interval=500); plt.close(fig)
HTML(anim.to_jshtml())''',
answer=0.002),
]
