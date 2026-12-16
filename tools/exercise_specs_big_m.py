"""Big-M 課程的練習 notebook 內容。用 scipy 內建的 HiGHS（Colab 不用另外安裝），不需要 Gurobi 授權。"""

SETUP = r'''
import itertools, math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import animation
from IPython.display import HTML, display
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
plt.rcParams["animation.embed_limit"] = 50

# 本課範例 1：三台機台、本週需求 10 件
CAP  = np.array([6.0, 6.0, 10.0])     # 產能（件）
COST = np.array([2.0, 3.0, 5.0])      # 單位變動成本（千元）
D = 10

def solve(c, A_ub=None, b_ub=None, A_eq=None, b_eq=None, lb=0, ub=None, integer=None, sense="min"):
    """小工具：scipy.milp（HiGHS）。integer 是 0/1 向量，None 表示全部連續（就是 LP 鬆弛）。"""
    c = np.asarray(c, float); n = len(c); sgn = -1 if sense == "max" else 1
    cons = []
    if A_ub is not None: cons.append(LinearConstraint(np.atleast_2d(A_ub), -np.inf, b_ub))
    if A_eq is not None: cons.append(LinearConstraint(np.atleast_2d(A_eq), b_eq, b_eq))
    ub = np.full(n, np.inf) if ub is None else np.asarray(ub, float)
    r = milp(sgn * c, constraints=cons, integrality=np.zeros(n) if integer is None else integer, bounds=Bounds(np.full(n, lb, float), ub))
    assert r.status == 0, r.message
    return sgn * r.fun, r.x

def machine_model(f, M=None, relax=False):
    """變數 [x1, x2, x3, y1, y2, y3]；min f·Σy + Σ cost·x，Σx = D，x_k <= M_k y_k。"""
    M = CAP if M is None else np.broadcast_to(np.asarray(M, float), (3,))
    c = np.r_[COST, f * np.ones(3)]
    A_ub = np.hstack([np.eye(3), -np.diag(M)])
    return solve(c, A_ub, np.zeros(3), np.r_[np.ones(3), np.zeros(3)][None, :], [D],
                 ub=np.r_[CAP, np.ones(3)], integer=None if relax else np.r_[0, 0, 0, 1, 1, 1])
'''

EXERCISES = [
dict(id="e1", tier="ug", title="產品 A 與 B 最多只能生產其中一種",
statement="A 每件賺 4 千元、最多 6 件；B 每件賺 3 千元、最多 9 件。兩者共用模具，只能選一種生產：x<sub>A</sub> ≤ 6y<sub>A</sub>、x<sub>B</sub> ≤ 9y<sub>B</sub>、y<sub>A</sub> + y<sub>B</sub> ≤ 1。最大利潤是多少（千元）？",
hint="y 只有三種組合：(0, 0)、(1, 0)、(0, 1)。每種組合下 x 取多少最好？",
starter='''# 變數 [xA, xB, yA, yB]
c = [4, 3, 0, 0]
A_ub = [[1, 0, -6, 0],     # xA <= 6 yA
        [0, 1, 0, -9],     # xB <= 9 yB
        [0, 0, 1, 1]]      # yA + yB <= 1
b_ub = [0, 0, 1]

# TODO：answer, x = solve(c, A_ub, b_ub, integer=[0, 0, 1, 1], sense="max", ub=[...])
answer = None''',
solution='''c = [4, 3, 0, 0]
A_ub = [[1, 0, -6, 0], [0, 1, 0, -9], [0, 0, 1, 1]]
b_ub = [0, 0, 1]
answer, x = solve(c, A_ub, b_ub, ub=[np.inf, np.inf, 1, 1], integer=[0, 0, 1, 1], sense="max")
print("xA, xB, yA, yB =", np.round(x, 3))
assert min(x[0], x[1]) < 1e-9, "至少一個產量是 0"
check(answer)''',
viz=None,
answer=27),

dict(id="e2", tier="ug", title="M 放大之後，LP 鬆弛上界變成多少",
statement="單一機台：每件賺 5 千元，開機固定成本 20 千元，產能 8 件，max 5x − 20y。真正的最佳利潤是 20。如果把限制寫成 x ≤ 20y（M = 20），LP 鬆弛（y 放寬成 0 到 1 的實數）給出的上界是多少？",
hint="鬆弛後 x 仍然做滿 8 件，y 只要滿足 8 ≤ 20y 就好，所以 y = 8/20。代入目標函數。",
starter='''def relax_bound(M):
    # 變數 [x, y]：max 5x - 20y，x <= M y，0 <= x <= 8，0 <= y <= 1（連續）
    # TODO
    ...

answer = None   # TODO：relax_bound(20)''',
solution='''def relax_bound(M):
    z, xy = solve([5, -20], [[1, -M]], [0], ub=[8, 1], sense="max")
    return z, xy

answer, xy = relax_bound(20)
print("鬆弛解 x, y =", np.round(xy, 3))
check(answer)''',
viz='''# 動畫：M 從 8 變到 200，紅色鬆弛區被壓扁，鬆弛解（藍點）溜到 y 很小的地方
fig, ax = plt.subplots(figsize=(5.6, 4.4)); Ms = np.r_[np.linspace(8, 40, 17), np.linspace(50, 200, 7)]
def upd(k):
    M = Ms[k]; z, (x, y) = relax_bound(M); ax.clear()
    ax.fill([0, 8, 8, 0], [0, 8 / M, 1, 1], color="#e4572e", alpha=.15)
    ax.plot([0, 8], [1, 1], color="#3d8b5f", lw=4, label="y = 1, 0 <= x <= 8"); ax.plot(0, 0, "o", color="#3d8b5f", ms=9)
    ax.plot(x, y, "o", color="#2a6f97", ms=10, label=f"LP relaxation, bound {z:.1f}")
    ax.set_xlim(-.5, 9); ax.set_ylim(-.05, 1.1); ax.set_xlabel("x"); ax.set_ylabel("y"); ax.legend(loc="center left")
    ax.set_title(f"M = {M:.0f}: bound {z:.1f} vs true 20")
anim = animation.FuncAnimation(fig, upd, frames=len(Ms), interval=300); plt.close(fig)
HTML(anim.to_jshtml())''',
answer=32),

dict(id="e3", tier="ug", title="固定成本多高，只開一台反而比較便宜",
statement="三台機台（需求 10 件）：M1 產能 6、每件 2 千元；M2 產能 6、每件 3 千元；M3 產能 10、每件 5 千元。每台的開機固定成本都是 f。f 至少要多少（千元），「只開 M3」的總成本才會小於或等於「開 M1 + M2」？",
hint="開 M1 + M2：變動成本 6×2 + 4×3，加上 2f。只開 M3：變動成本 10×5，加上 f。解不等式，再掃描 f 用 MILP 驗證。",
starter='''# TODO：手算不等式 24 + 2f >= 50 + f，再用 machine_model(f) 掃描 f 驗證開機台數在哪裡從 2 變 1
answer = None''',
solution='''answer = 50 - 24          # 24 + 2f >= 50 + f
for f in [24, 25, 26, 27, 28]:
    z, x = machine_model(f)
    print(f"f = {f}: 總成本 {z:.0f}，開機 {[f'M{k + 1}' for k in range(3) if x[3 + k] > .5]}")
check(answer)''',
viz='''fs = np.arange(0, 51)
plt.figure(figsize=(6, 3.6))
plt.plot(fs, 24 + 2 * fs, label="open M1 + M2"); plt.plot(fs, 50 + fs, label="open M3 only")
plt.plot(fs, [machine_model(f)[0] for f in fs], "k:", lw=3, label="MILP optimum")
plt.axvline(answer, ls="--", color="grey"); plt.xlabel("fixed cost f"); plt.ylabel("total cost"); plt.legend(); plt.grid(alpha=.3); plt.show()''',
answer=26),

dict(id="g1", tier="grad", title="兩台機台的 LP 鬆弛值",
statement="兩台機台產能都是 6，需求 10，開機固定成本各 30，變動成本每件 2。只用 x<sub>k</sub> ≤ 6y<sub>k</sub>（不加切割），LP 鬆弛的最低總成本是多少？",
hint="鬆弛時 y<sub>k</sub> = x<sub>k</sub>/6 最省，總成本 = 30 × (10/6) + 2 × 10。",
starter='''# 變數 [x1, x2, y1, y2]
c = [2, 2, 30, 30]
A_ub = [[1, 0, -6, 0], [0, 1, 0, -6]]
A_eq = [[1, 1, 0, 0]]

# TODO：LP 鬆弛（integer=None），y 上界 1
answer = None''',
solution='''c = [2, 2, 30, 30]
A_ub = [[1, 0, -6, 0], [0, 1, 0, -6]]
A_eq = [[1, 1, 0, 0]]
answer, x = solve(c, A_ub, [0, 0], A_eq, [10], ub=[6, 6, 1, 1])
mip, _ = solve(c, A_ub, [0, 0], A_eq, [10], ub=[6, 6, 1, 1], integer=[0, 0, 1, 1])
print("LP 鬆弛", answer, "y =", np.round(x[2:], 3), "；MILP", mip)
check(answer)''',
viz=None,
answer=70),

dict(id="g2", tier="grad", title="加上切割之後",
statement="延續上一題，任何一台的產能都不到 10，所以兩台一定都要開：y<sub>1</sub> + y<sub>2</sub> ≥ 2 是有效不等式。加入它之後，LP 鬆弛的值是多少？",
hint="y 被逼到兩個都是 1。",
starter='''c = [2, 2, 30, 30]
A_ub = [[1, 0, -6, 0], [0, 1, 0, -6]]
A_eq = [[1, 1, 0, 0]]

# TODO：在 A_ub 加上 -y1 - y2 <= -2，再解 LP 鬆弛
answer = None''',
solution='''c = [2, 2, 30, 30]
A_ub = [[1, 0, -6, 0], [0, 1, 0, -6], [0, 0, -1, -1]]
answer, x = solve(c, A_ub, [0, 0, -2], [[1, 1, 0, 0]], [10], ub=[6, 6, 1, 1])
print("加切割後 LP 鬆弛", answer, "y =", x[2:])
check(answer)''',
viz=None,
answer=80),

dict(id="g3", tier="grad", title="排序鬆弛的下界",
statement="J1 加工 4 小時、J2 加工 6 小時，M = 10，兩條排序限制：S<sub>1</sub> + 4 ≤ S<sub>2</sub> + M(1 − z)、S<sub>2</sub> + 6 ≤ S<sub>1</sub> + M·z。LP 鬆弛（z 可以是 0 到 1 的實數）時，完工時間 C<sub>max</sub> 的最小值是多少？真解是 10。",
hint="取 z = 0.5，兩條限制各多出 5。C<sub>max</sub> 至少是 S<sub>2</sub> + 6。",
starter='''# 變數 [S1, S2, z, Cmax]
M = 10

# TODO：寫出兩條排序限制與 Cmax >= S1 + 4、Cmax >= S2 + 6，解 LP 鬆弛
answer = None''',
solution='''M = 10
A_ub = [[1, -1, M, 0],      # S1 + 4 <= S2 + M(1 - z)
        [-1, 1, -M, 0],     # S2 + 6 <= S1 + M z
        [1, 0, 0, -1],      # S1 + 4 <= Cmax
        [0, 1, 0, -1]]      # S2 + 6 <= Cmax
b_ub = [M - 4, -6, -4, -6]
answer, x = solve([0, 0, 0, 1], A_ub, b_ub, ub=[np.inf, np.inf, 1, np.inf])
mip, _ = solve([0, 0, 0, 1], A_ub, b_ub, ub=[np.inf, np.inf, 1, np.inf], integer=[0, 0, 1, 0])
print("LP 鬆弛", answer, "S1, S2, z =", np.round(x[:3], 3), "；真解", mip)
check(answer)''',
viz=None,
answer=6),

dict(id="p1", tier="pro", title="排序變數有幾個",
statement="一台 CNC 這週有 40 張工單。用 Big-M 排序建模，每兩張工單一個二元排序變數，需要幾個？",
hint="n(n − 1)/2。notebook 會畫出變數數量隨工單數成長的曲線，對照模組 B 的解法分界。",
starter='''n = 40
# TODO
answer = None''',
solution='''n = 40
answer = len(list(itertools.combinations(range(n), 2)))
assert answer == n * (n - 1) // 2
check(answer)''',
viz='''ns = np.arange(2, 301)
plt.figure(figsize=(6, 3.4)); plt.semilogy(ns, ns * (ns - 1) / 2, color="#e4572e")
for k, lab in [(10, "MILP"), (50, "CP-SAT"), (300, "Tabu")]: plt.axvline(k, ls=":", color="grey"); plt.text(k, 3, lab, rotation=90)
plt.xlabel("jobs on one machine"); plt.ylabel("binary ordering variables"); plt.grid(alpha=.3); plt.show()''',
answer=780),

dict(id="p2", tier="pro", title="從資料算 M",
statement="某機台本週 4 張工單，加工時間 3、5、2、6 小時，任兩張之間換線最多 1 小時；工作日曆給這台機台 40 小時。M = min(加工總和 + (n − 1) × 最大換線, 日曆工時)，M 是多少？",
hint="min(16 + 3 × 1, 40)。",
starter='''jobs = pd.DataFrame({"wo_id": ["W1", "W2", "W3", "W4"], "proc_hrs": [3, 5, 2, 6]})
max_setup, horizon = 1, 40

def big_m(jobs, max_setup, horizon):
    # TODO
    ...

answer = None''',
solution='''jobs = pd.DataFrame({"wo_id": ["W1", "W2", "W3", "W4"], "proc_hrs": [3, 5, 2, 6]})
max_setup, horizon = 1, 40

def big_m(jobs, max_setup, horizon):
    return min(jobs.proc_hrs.sum() + (len(jobs) - 1) * max_setup, horizon)

answer = big_m(jobs, max_setup, horizon)
check(answer)''',
viz=None,
answer=19),

dict(id="p3", tier="pro", title="幽靈產量最多幾件",
statement="M = 10<sup>6</sup>，Gurobi 的 IntFeasTol = 10<sup>−5</sup>（y ≤ 10<sup>−5</sup> 會被當成 0）。solver 回報 y = 0 的機台，在 x ≤ M·y 下最多可能被排了幾件？",
hint="M × IntFeasTol。",
starter='''M, int_feas_tol = 1e6, 1e-5
# TODO
answer = None''',
solution='''M, int_feas_tol = 1e6, 1e-5
answer = M * int_feas_tol
for m in [8, 1e3, 1e6]: print(f"M = {m:g}：幽靈產量上限 {m * int_feas_tol:g} 件")
check(answer)''',
viz=None,
answer=10),

dict(id="d1", tier="phd", title="固定成本 10 時的最佳乘數",
statement="把機台啟用模型（三台機台、需求 10）的需求限制 Σx<sub>k</sub> = D 拿掉，加 λ(D − Σx<sub>k</sub>) 到目標：L(λ) = λD + Σ<sub>k</sub> min(0, f + (c<sub>k</sub> − λ)·cap<sub>k</sub>)。固定成本 f = 10 時，拉格朗日對偶 max<sub>λ</sub> L(λ) 的最佳乘數 λ* 是多少（千元／件，四捨五入到小數第 2 位）？",
hint="每台機台 f + (c<sub>k</sub> − λ)·cap<sub>k</sub> &lt; 0 才開機。寫出 L(λ) 每一段的斜率，斜率由正轉負的地方就是 λ*。最後用 LP 鬆弛的對偶值驗證 Geoffrion 定理。",
starter='''f = 10
def L(lam):
    # TODO
    ...

# TODO：找出 L 的最大值位置（可以用斷點：λ = c_k + f / cap_k）
answer = None''',
solution='''f = 10
L = lambda lam: lam * D + sum(min(0.0, f + (COST[k] - lam) * CAP[k]) for k in range(3))
breaks = COST + f / CAP                     # L 的斷點：某台機台剛好划算開機
lam_star = max(breaks, key=L)
print("斷點", np.round(breaks, 4), "；λ* =", lam_star, "L(λ*) =", L(lam_star))
lp, _ = machine_model(f, relax=True)
print("LP 鬆弛下界", lp, "= 拉格朗日下界（Geoffrion）；MILP", machine_model(f)[0])
answer = round(lam_star, 2)
check(answer)''',
viz='''# 次梯度法動畫：g = D - 產量，λ ← λ + (4/k)·sign(g)
lam, hist = 0.0, []
for k in range(1, 25):
    y = (f + (COST - lam) * CAP < 0).astype(float); g = D - CAP @ y
    hist.append((lam, L(lam), g)); lam = max(0.0, lam + 4 / k * np.sign(g))
ls = np.linspace(0, 10, 400)
fig, ax = plt.subplots(figsize=(6, 4))
def upd(i):
    ax.clear(); ax.plot(ls, [L(t) for t in ls], color="#2a6f97", lw=2.5)
    H = np.array(hist[:i + 1]); ax.plot(H[:, 0], H[:, 1], "o", color="#b9b5a2"); ax.plot(H[-1, 0], H[-1, 1], "o", color="#e4572e", ms=10)
    ax.axhline(machine_model(f)[0], ls="--", color="#3d8b5f"); ax.set_ylim(0, 50)
    ax.set_xlabel("lambda"); ax.set_ylabel("L(lambda)"); ax.set_title(f"iter {i + 1}: lambda = {H[-1, 0]:.3f}, subgradient g = {H[-1, 2]:g}")
anim = animation.FuncAnimation(fig, upd, frames=len(hist), interval=400); plt.close(fig)
HTML(anim.to_jshtml())''',
answer=4.67, tol=0.006),

dict(id="d2", tier="phd", title="析取凸包的下界",
statement="J1 加工 4 小時、J2 加工 6 小時，最小化 C<sub>max</sub> ≥ S<sub>1</sub> + 4、C<sub>max</sub> ≥ S<sub>2</sub> + 6。用 Balas 的析取凸包寫法：S = S<sup>1</sup> + S<sup>2</sup>，S<sup>1</sup><sub>2</sub> ≥ S<sup>1</sup><sub>1</sub> + 4z<sub>1</sub>，S<sup>2</sup><sub>1</sub> ≥ S<sup>2</sup><sub>2</sub> + 6z<sub>2</sub>，z<sub>1</sub> + z<sub>2</sub> = 1，S<sup>k</sup> ≤ U·z<sub>k</sub>。LP 鬆弛給出的 C<sub>max</sub> 下界是多少？（Big-M 給 6，真解是 10。）",
hint="推導：S<sub>2</sub> ≥ 4t、S<sub>1</sub> ≥ 6(1 − t)，所以 C<sub>max</sub> ≥ max(4 + 6(1 − t), 6 + 4t)，找兩條線的交點。再用 LP 驗證。",
starter='''U = 50   # 開工時間的上界（析取凸包需要有界）
# 變數 [S1a, S2a, S1b, S2b, z1, z2, Cmax]；a 是「J1 先做」那份複本，b 是「J2 先做」
# TODO：寫出限制，用 solve(...) 解 LP 鬆弛
answer = None''',
solution='''U = 50
p1, p2 = 4, 6
A_ub = [[1, -1, 0, 0, p1, 0, 0],      # S1a + p1 z1 <= S2a
        [0, 0, -1, 1, 0, p2, 0],      # S2b + p2 z2 <= S1b
        [1, 0, 1, 0, 0, 0, -1],       # S1 + p1 <= Cmax
        [0, 1, 0, 1, 0, 0, -1]]       # S2 + p2 <= Cmax
b_ub = [0, 0, -p1, -p2]
for i, zi in [(0, 4), (1, 4), (2, 5), (3, 5)]:   # S^k <= U z_k
    row = [0] * 7; row[i] = 1; row[zi] = -U; A_ub.append(row); b_ub.append(0)
A_eq = [[0, 0, 0, 0, 1, 1, 0]]
answer, x = solve([0] * 6 + [1], A_ub, b_ub, A_eq, [1], ub=[np.inf] * 4 + [1, 1, np.inf])
mip, _ = solve([0] * 6 + [1], A_ub, b_ub, A_eq, [1], ub=[np.inf] * 4 + [1, 1, np.inf], integer=[0, 0, 0, 0, 1, 1, 0])
print("凸包 LP 鬆弛", round(answer, 4), "z1 =", round(x[4], 4), "；真解", mip)
check(answer)''',
viz='''t = np.linspace(0, 1, 101)
plt.figure(figsize=(6, 3.6))
plt.plot(t, 4 + 6 * (1 - t), label="S1 + 4 >= 4 + 6(1 - t)"); plt.plot(t, 6 + 4 * t, label="S2 + 6 >= 6 + 4t")
plt.fill_between(t, np.maximum(4 + 6 * (1 - t), 6 + 4 * t), 11, color="#e4572e", alpha=.1)
plt.axhline(6, ls=":", color="grey", label="Big-M bound 6"); plt.axhline(10, ls="--", color="#3d8b5f", label="true optimum 10")
plt.xlabel("t = z1 (J1 first, relaxed)"); plt.ylabel("Cmax lower bound"); plt.legend(fontsize=8); plt.grid(alpha=.3); plt.show()''',
answer=7.6),

dict(id="d3", tier="phd", title="弱建模的 LP 下界",
statement="3 個候選倉庫（固定成本 12、10、14），4 個客戶，每個客戶由一個倉庫服務，服務成本見下方矩陣。「沒開倉就不能服務」用<b>弱</b>建模 Σ<sub>j</sub> x<sub>ij</sub> ≤ 4·y<sub>i</sub>，把 y 放寬成 0 到 1 的實數。LP 鬆弛的最低總成本是多少？（強建模 x<sub>ij</sub> ≤ y<sub>i</sub> 的 LP 鬆弛直接等於整數最佳 32。）",
hint="鬆弛時每個客戶都找最便宜的倉庫服務，y<sub>i</sub> 只要開到「服務的客戶數 / 4」。用 solve 把兩種建模都解一次。",
starter='''F = np.array([12.0, 10.0, 14.0])
C = np.array([[2, 6, 9, 7], [7, 3, 4, 8], [8, 7, 2, 3]], float)
m, n = C.shape

def facility(strong, relax):
    """變數 [x_11..x_mn, y_1..y_m]。"""
    # TODO：每個客戶恰好一個倉庫；弱：sum_j x_ij <= n y_i；強：x_ij <= y_i
    ...

answer = None   # TODO：facility(strong=False, relax=True) 的目標值''',
solution='''F = np.array([12.0, 10.0, 14.0])
C = np.array([[2, 6, 9, 7], [7, 3, 4, 8], [8, 7, 2, 3]], float)
m, n = C.shape

def facility(strong, relax):
    nv = m * n + m; c = np.r_[C.ravel(), F]
    A_eq = np.zeros((n, nv))
    for j in range(n): A_eq[j, [i * n + j for i in range(m)]] = 1
    rows = []
    for i in range(m):
        if strong:
            for j in range(n):
                r = np.zeros(nv); r[i * n + j] = 1; r[m * n + i] = -1; rows.append(r)
        else:
            r = np.zeros(nv); r[i * n:(i + 1) * n] = 1; r[m * n + i] = -n; rows.append(r)
    return solve(c, np.array(rows), np.zeros(len(rows)), A_eq, np.ones(n), ub=np.ones(nv),
                 integer=None if relax else np.r_[np.zeros(m * n), np.ones(m)])

res = {(s, r): facility(s, r)[0] for s in (False, True) for r in (True, False)}
for (s, r), z in res.items(): print("強" if s else "弱", "LP 鬆弛" if r else "MILP", round(z, 4))
answer = res[(False, True)]
check(answer)''',
viz='''labels = ["weak LP", "strong LP", "MILP"]
vals = [res[(False, True)], res[(True, True)], res[(True, False)]]
plt.figure(figsize=(5, 3.4)); plt.bar(labels, vals, color=["#b9b5a2", "#2a6f97", "#3d8b5f"])
for i, v in enumerate(vals): plt.text(i, v + .5, f"{v:g}", ha="center")
plt.title("same integer solutions, very different LP bounds"); plt.ylabel("cost"); plt.show()''',
answer=22.5),
]
