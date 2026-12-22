"""最佳化器演進課程的練習 notebook 內容。"""

SETUP = r'''
import math
import matplotlib.pyplot as plt
from matplotlib import animation
from IPython.display import HTML, display
import numpy as np

# 本課的「狹長山谷」：左右平緩（曲率 1）、前後很陡（曲率 20），最低點在原點
H = np.array([1.0, 20.0])
f = lambda w: 0.5 * float(H @ w**2)
grad = lambda w: H * w
W0 = np.array([-8.0, 1.6])

def orth(M, steps=5):
    """Newton–Schulz：把矩陣的奇異值都推到 1 附近（Muon 官方係數）。"""
    a, b, c = 3.4445, -4.7750, 2.0315
    X = M / (np.linalg.norm(M) + 1e-12)
    for _ in range(steps):
        XXt = X @ X.T
        X = a * X + b * XXt @ X + c * XXt @ XXt @ X
    return X

# 每個函式回傳這一步的方向 d，更新一律是 w ← w − lr · d；s 是最佳化器自己的記憶
def gd(s, g, w):       return g
def momentum(s, g, w, beta=0.8):
    s["v"] = beta * s.get("v", 0) + g;                    return s["v"]
def adagrad(s, g, w):
    s["G"] = s.get("G", 0) + g**2;                        return g / (np.sqrt(s["G"]) + 1e-8)
def rmsprop(s, g, w, beta=0.9):
    s["v"] = beta * s.get("v", 0) + (1 - beta) * g**2;    return g / (np.sqrt(s["v"]) + 1e-8)
def adam(s, g, w, b1=0.9, b2=0.999):
    s["t"] = s.get("t", 0) + 1
    s["m"] = b1 * s.get("m", 0) + (1 - b1) * g
    s["v"] = b2 * s.get("v", 0) + (1 - b2) * g**2
    return (s["m"] / (1 - b1**s["t"])) / (np.sqrt(s["v"] / (1 - b2**s["t"])) + 1e-8)
def adamw(s, g, w, wd=0.05):
    return adam(s, g, w) + wd * w                         # 衰減不經過 Adam 的縮放
def muon(s, g, w, beta=0.9):
    s["v"] = beta * s.get("v", 0) + g
    return np.diag(orth(np.diag(s["v"])))                 # 把 (x, y) 看成 2×2 對角矩陣

def run(method, lr, steps=80, w0=W0, grad=grad):
    w, s, path = np.array(w0, float), {}, [np.array(w0, float)]
    for _ in range(steps):
        w = w - lr * method(s, grad(w), w)
        path.append(w)
    return np.array(path)

plt.rcParams["animation.embed_limit"] = 50

def play(draw, frames, interval=150, figsize=(6, 3.8)):
    """把 draw(ax, k) 做成可以播放、拖動的動畫。"""
    fig, ax = plt.subplots(figsize=figsize)
    def upd(k):
        ax.clear(); draw(ax, k)
    anim = animation.FuncAnimation(fig, upd, frames=frames, interval=interval)
    plt.close(fig)
    return HTML(anim.to_jshtml())

def valley(ax, H=H, title=""):
    """畫出山谷的等高線與最低點。"""
    X, Y = np.meshgrid(np.linspace(-9, 4, 200), np.linspace(-2.6, 2.6, 160))
    ax.contour(X, Y, 0.5 * (H[0] * X**2 + H[1] * Y**2), levels=[.5, 2, 5, 10, 18, 30, 46, 70, 100], colors="#2a6f97", alpha=.35, linewidths=1)
    ax.plot(0, 0, "*", color="#c98a12", ms=14); ax.set_title(title)
'''

EXERCISES = [
dict(id="e1", tier="ug", title="用 GD 走兩步",
statement="損失是 L(w) = (w − 3)²，梯度是 g = 2(w − 3)。從 w = 0 出發，學習率 0.1。走兩步之後，w 是多少？",
hint="第一步：g = 2 × (0 − 3) = −6，w = 0 − 0.1 × (−6) = 0.6。第二步用 w = 0.6 重算梯度。",
starter='''w, lr = 0.0, 0.1
for step in range(2):
    g = 2 * (w - 3)
    # TODO：用 g 更新 w
answer = None''',
solution='''w, lr = 0.0, 0.1
for step in range(2):
    g = 2 * (w - 3)
    w = w - lr * g
    print("第", step + 1, "步 w =", round(w, 4))
answer = w
check(answer)''',
viz='''# 動畫：一步一步走向 w = 3，步伐越來越短
ws = [0.0]
for _ in range(20): ws.append(ws[-1] - 0.1 * 2 * (ws[-1] - 3))
xs = np.linspace(-1, 6, 200)
def draw(ax, k):
    ax.plot(xs, (xs - 3)**2, color="#2a6f97")
    p = np.array(ws[:k + 1]); ax.plot(p, (p - 3)**2, "o-", color="#e4572e")
    ax.set_title(f"step {k}: w = {ws[k]:.3f}"); ax.set_xlabel("w"); ax.set_ylabel("loss"); ax.grid(alpha=.3)
play(draw, len(ws), 300)''',
answer=1.08),

dict(id="e2", tier="ug", title="慣性最多讓你快幾倍",
statement="一條坡度永遠是 1 的長下坡。Momentum 用 v ← 0.9v + g，每步走 η × v。走很久以後，它每一步的長度會是 GD 的幾倍？",
hint="速度不再變化時，v = 0.9v + 1。解出 v。",
starter='''# TODO：先手算 v = 0.9 v + 1，再用迴圈跑 300 步驗證
answer = None''',
solution='''answer = 1 / (1 - 0.9)          # v = 0.9v + 1  ->  0.1v = 1
v = 0.0
for _ in range(300): v = 0.9 * v + 1
assert abs(v - answer) < 1e-9    # 模擬結果一致
check(answer)''',
viz='''# 不同 beta 的極速：1 / (1 - beta)
plt.figure(figsize=(6, 3.8))
for beta, col in [(0.5, "#3d8b5f"), (0.8, "#c98a12"), (0.9, "#2a6f97")]:
    v, vs = 0.0, []
    for _ in range(60): v = beta * v + 1; vs.append(v)
    plt.plot(range(1, 61), vs, color=col, lw=2.5, label=f"beta = {beta}, limit = {1 / (1 - beta):.0f}")
plt.axhline(1, color="#6b6a63", ls="--", label="GD"); plt.xlabel("step"); plt.ylabel("step length / lr")
plt.legend(); plt.grid(alpha=.3); plt.show()''',
answer=10),

dict(id="e3", tier="ug", title="AdaGrad 第 100 步還剩多長",
statement="學習率 1，梯度每一步都是 2。AdaGrad 把梯度平方一路加總成 G，再走 g / √G。第 100 步的步長是多少？",
hint="第 100 步時 G = 100 × 2² = 400，√G = 20。",
starter='''G, g = 0.0, 2.0
for t in range(1, 101):
    G += g**2
    # TODO：算出這一步的步長
answer = None''',
solution='''G, g = 0.0, 2.0
for t in range(1, 101):
    G += g**2
    step = g / math.sqrt(G)
    if t in (1, 4, 25, 100): print("第", t, "步，步長", round(step, 4))
answer = step
check(answer)''',
viz='''# AdaGrad 的步長一路縮小；RMSProp 會忘記舊帳，停在 1 倍學習率
t = np.arange(1, 101)
plt.figure(figsize=(6, 3.8))
plt.plot(t, 1 / np.sqrt(t), color="#c98a12", lw=2.5, label="AdaGrad: 1 / sqrt(t)")
plt.plot(t, 1 / np.sqrt(1 - 0.9**t), color="#3d8b5f", lw=2.5, label="RMSProp (beta = 0.9)")
plt.scatter([100], [answer], color="#e4572e", zorder=3); plt.xlabel("step"); plt.ylabel("step length / lr")
plt.legend(); plt.grid(alpha=.3); plt.show()''',
answer=0.1),

dict(id="g1", tier="grad", title="山谷更窄，學習率上限是多少",
statement="平的方向曲率 1，陡的方向從 20 變成 40。GD 的學習率要小於多少才會收斂？",
hint="陡的方向每步倍率是 1 − 40η，它要大於 −1。",
starter='''H40 = np.array([1.0, 40.0])
# TODO：手算上限，再用 run(gd, lr, grad=lambda w: H40 * w) 在上限兩側各試一次
answer = None''',
solution='''H40 = np.array([1.0, 40.0])
answer = 2 / H40.max()                       # |1 - lr * 40| < 1  ->  lr < 2/40
for lr in [0.98 * answer, answer, 1.02 * answer]:
    end = run(gd, lr, steps=400, grad=lambda w: H40 * w)[-1]
    print(f"lr = {lr:.4f}  400 步後 |y| = {abs(end[1]):.3g}")
check(answer)''',
viz='''# 動畫：學習率從 0.01 加到 0.052，看軌跡從平順、震盪到發散
lrs = np.linspace(0.01, 0.052, 22)
def draw(ax, k):
    p = run(gd, lrs[k], steps=40, grad=lambda w: H40 * w)
    valley(ax, H40, f"lr = {lrs[k]:.3f}  (limit 0.05)")
    ax.plot(p[:, 0], p[:, 1], "o-", ms=3, color="#e4572e"); ax.set_xlim(-9, 4); ax.set_ylim(-2.6, 2.6)
play(draw, len(lrs), 300)''',
answer=0.05),

dict(id="g2", tier="grad", title="重球法每步縮成幾倍",
statement="條件數 κ = 9。GD 調到最好，每步倍率是 8/10 = 0.8。重球法調到最好，漸近倍率是多少？",
hint="把 √κ = 3 代入 (√κ − 1) / (√κ + 1)。",
starter='''mu, L = 1.0, 9.0
# TODO：代公式，再用迭代矩陣 [[1 + beta - lr*h, -beta], [1, 0]] 的譜半徑驗證
answer = None''',
solution='''mu, L = 1.0, 9.0
r = math.sqrt(L / mu)
answer = (r - 1) / (r + 1)
lr, beta = 4 / (math.sqrt(L) + math.sqrt(mu))**2, answer**2
# w_{t+1} = (1 + beta - lr*h) w_t - beta w_{t-1}；每個曲率 h 的漸近倍率是這個 2x2 矩陣的譜半徑
for h in np.linspace(mu, L, 5):
    rho = max(abs(np.linalg.eigvals([[1 + beta - lr * h, -beta], [1, 0]])))
    print(f"曲率 {h:.0f}：譜半徑 {rho:.4f}")
    assert abs(rho - answer) < 1e-6
check(answer)''',
viz='''# 誤差縮小的速度：GD 對重球法（kappa = 9）
H9 = np.array([1.0, 9.0]); g9 = lambda w: H9 * w; w0 = np.array([-8.0, 1.6])
p_gd = run(gd, 2 / 10, steps=30, grad=g9, w0=w0)
p_hb = run(lambda s, g, w: momentum(s, g, w, beta=beta), lr, steps=30, grad=g9, w0=w0)
plt.figure(figsize=(6, 3.8))
plt.semilogy(np.linalg.norm(p_gd, axis=1), color="#6b6a63", lw=2.5, label="GD, rate 0.8")
plt.semilogy(np.linalg.norm(p_hb, axis=1), color="#2a6f97", lw=2.5, label="heavy ball, rate 0.5 (asymptotic)")
plt.xlabel("step"); plt.ylabel("distance to minimum"); plt.legend(); plt.grid(alpha=.3); plt.show()''',
answer=0.5),

dict(id="g3", tier="grad", title="忘了做偏差修正，第一步會怎樣",
statement="Adam 用 β₁ = 0.9、β₂ = 0.999（忽略 ε）。如果直接用 m / √v、不做修正，第一步的長度會是有修正時的幾倍？（取到小數點後兩位）",
hint="有修正時第一步剛好是 g / |g| = 1 倍學習率。沒修正時是 0.1 / √0.001。",
starter='''b1, b2, g = 0.9, 0.999, 3.0      # g 取任何正數，答案都一樣
m, v = (1 - b1) * g, (1 - b2) * g**2
# TODO：比較 m / sqrt(v) 和修正後的步長
answer = None''',
solution='''b1, b2, g = 0.9, 0.999, 3.0
m, v = (1 - b1) * g, (1 - b2) * g**2
raw = m / math.sqrt(v)
fixed = (m / (1 - b1)) / math.sqrt(v / (1 - b2))
print("沒修正", raw, " 有修正", fixed)
answer = raw / fixed
check(answer)''',
viz='''# 梯度固定時，前 200 步的步長：沒修正會先衝高
t = np.arange(1, 201)
plt.figure(figsize=(6, 3.8))
plt.plot(t, (1 - 0.9**t) / np.sqrt(1 - 0.999**t), color="#c0392b", lw=2.5, label="no bias correction")
plt.axhline(1, color="#e4572e", lw=2.5, ls="--", label="with bias correction")
plt.xlabel("step"); plt.ylabel("step length / lr"); plt.legend(); plt.grid(alpha=.3); plt.show()''',
answer=3.1623, tol=0.01),

dict(id="d1", tier="phd", title="大梯度變成 5，平均遺憾是多少",
statement="x 限制在 [−1, 1]。損失依 5x、−x、−x 循環，Adam 用 β₁ = 0、β₂ = 1 / (1 + 5²)，學習率 α / √t。Adam 會收斂到 x = +1。平均每一輪的遺憾趨近多少？",
hint="一個循環的總損失是 (5 − 2)x。比較 x = +1 和 x = −1 的差，再除以 3 輪。",
starter='''def play_game(C, T=30000, amsgrad=False):
    """回傳 (平均遺憾, x 的軌跡)。最好的固定選擇是 x = -1。"""
    b2, x, v, vmax, regret, xs = 1 / (1 + C * C), 0.0, 0.0, 0.0, 0.0, []
    for t in range(1, T + 1):
        g = C if t % 3 == 1 else -1.0
        xs.append(x); regret += g * x - g * (-1)
        # TODO：更新 v（AMSGrad 用 vmax），再更新 x 並夾在 [-1, 1]
    return regret / T, np.array(xs)

answer = None''',
solution='''def play_game(C, T=30000, amsgrad=False):
    b2, x, v, vmax, regret, xs = 1 / (1 + C * C), 0.0, 0.0, 0.0, 0.0, []
    for t in range(1, T + 1):
        g = C if t % 3 == 1 else -1.0
        xs.append(x); regret += g * x - g * (-1)
        v = b2 * v + (1 - b2) * g * g
        vmax = max(vmax, v)
        x = x - 0.1 / math.sqrt(t) * g / math.sqrt(vmax if amsgrad else v)
        x = min(1.0, max(-1.0, x))
    return regret / T, np.array(xs)

answer = (5 - 2) * (1 - (-1)) / 3            # 一個循環差 (C - 2) * 2，除以 3 輪
r_adam, x_adam = play_game(5); r_ams, x_ams = play_game(5, amsgrad=True)
print(f"模擬：Adam 平均遺憾 {r_adam:.3f}，停在 x = {x_adam[-1]:.2f}")
print(f"模擬：AMSGrad 平均遺憾 {r_ams:.3f}，停在 x = {x_ams[-1]:.2f}")
assert abs(r_adam - answer) < 0.05
check(answer)''',
viz='''plt.figure(figsize=(6, 3.8))
plt.plot(x_adam[:6000], color="#e4572e", lw=2, label="Adam"); plt.plot(x_ams[:6000], color="#3d8b5f", lw=2, label="AMSGrad")
plt.axhline(-1, color="#3d8b5f", ls="--", label="best fixed x = -1")
plt.xlabel("round"); plt.ylabel("x"); plt.legend(); plt.grid(alpha=.3); plt.show()''',
answer=2),

dict(id="d2", tier="phd", title="很小的奇異值，五次之後變多大",
statement="某個奇異值一開始只有 σ = 0.01。套用 Muon 的多項式 σ → 3.4445σ − 4.7750σ³ + 2.0315σ⁵ 五次，會變成多少？（取到小數點後兩位）",
hint="前三次大約是 0.034、0.118、0.400，第四次會超過 1。",
starter='''s = 0.01
# TODO：重複五次 s = 3.4445*s - 4.7750*s**3 + 2.0315*s**5
answer = None''',
solution='''s = 0.01
for i in range(5):
    s = 3.4445 * s - 4.7750 * s**3 + 2.0315 * s**5
    print("第", i + 1, "次", round(s, 4))
answer = s

# 驗證：對整個矩陣做 orth，和「每個奇異值各自跑多項式」結果相同
rng = np.random.default_rng(0); M = rng.normal(size=(6, 4))
sig = np.linalg.svd(M / np.linalg.norm(M), compute_uv=False)
for _ in range(5): sig = 3.4445 * sig - 4.7750 * sig**3 + 2.0315 * sig**5
assert np.allclose(np.sort(sig), np.sort(np.linalg.svd(orth(M), compute_uv=False)), atol=1e-6)
check(answer)''',
viz='''# 動畫：不管起點多小，五次之後大多落在 1 附近
xs = np.linspace(0, 1, 400)
def draw(ax, k):
    s = xs.copy()
    for _ in range(k): s = 3.4445 * s - 4.7750 * s**3 + 2.0315 * s**5
    ax.plot(xs, s, color="#b0215f", lw=2); ax.axhline(1, color="#6b6a63", ls="--")
    ax.set_ylim(0, 1.3); ax.set_title(f"after {k} iterations"); ax.set_xlabel("initial singular value"); ax.set_ylabel("current singular value"); ax.grid(alpha=.3)
play(draw, 6, 900)''',
answer=0.6989, tol=0.01),

dict(id="d3", tier="phd", title="譜範數這把尺，最多能下降多少",
statement="梯度 G = [[3, 0], [4, 5]]。在 ‖D‖（譜範數）≤ 1 的限制下，⟨G, D⟩ 的最大值是多少？（取到小數點後兩位）",
hint="最大值是核範數 σ₁ + σ₂。(σ₁ + σ₂)² = (所有元素的平方和) + 2|行列式|。",
starter='''G = np.array([[3.0, 0.0], [4.0, 5.0]])
# TODO：用 np.linalg.svd(G) 拿到奇異值；再驗證 D = U @ Vt 真的達到這個值
answer = None''',
solution='''G = np.array([[3.0, 0.0], [4.0, 5.0]])
U, S, Vt = np.linalg.svd(G)
answer = S.sum()
D = U @ Vt
assert abs(np.sum(G * D) - answer) < 1e-9                                    # 達得到
assert abs(answer - math.sqrt(np.sum(G**2) + 2 * abs(np.linalg.det(G)))) < 1e-9  # 手算公式
rng = np.random.default_rng(0)
for _ in range(2000):                                                        # 隨機找也贏不了
    R = rng.normal(size=(2, 2)); R /= np.linalg.norm(R, 2)
    assert np.sum(G * R) <= answer + 1e-9
print("奇異值", S, " 核範數", answer, " Frobenius 範數", np.linalg.norm(G))
check(answer)''',
viz='''# G 把單位圓變成橢圓；D = U Vt 只旋轉，不拉長
a = np.linspace(0, 2 * np.pi, 200); circle = np.array([np.cos(a), np.sin(a)])
fig, axs = plt.subplots(1, 2, figsize=(8, 4))
for ax, M, name in [(axs[0], G, "G: ellipse"), (axs[1], D, "D = U Vt: circle")]:
    q = M @ circle; ax.plot(*circle, "--", color="#6b6a63"); ax.plot(*q, color="#b0215f", lw=2.5)
    for v in Vt: ax.plot([0, (M @ v)[0]], [0, (M @ v)[1]], color="#2a6f97", lw=2)
    ax.set_aspect("equal"); ax.set_title(name); ax.grid(alpha=.3)
plt.show()''',
answer=8.9443, tol=0.01),

dict(id="p1", tier="pro", title="AdamW 要多占多少記憶體",
statement="預測模型有 100 萬個參數，每個數字用 4 bytes（float32）。AdamW 要替每個參數多記 m 和 v 兩個數字。這些額外的記憶要占多少 MB？（1 MB = 100 萬 bytes）",
hint="m 和 v 的大小都和參數一樣。",
starter='''n = 1_000_000
# TODO：m 和 v 各有 n 個 float32
answer = None''',
solution='''n = 1_000_000
m, v = np.zeros(n, dtype=np.float32), np.zeros(n, dtype=np.float32)
answer = (m.nbytes + v.nbytes) / 1e6
check(answer)''',
viz='''names = ["GD", "Momentum / Muon", "AdaGrad / RMSProp", "Adam / AdamW"]; extra = [0, 4, 4, 8]
plt.figure(figsize=(6.5, 3.6)); plt.bar(names, [4] * 4, color="#b9b5a2", label="parameters")
plt.bar(names, extra, bottom=4, color="#8e44ad", label="optimizer state")
plt.ylabel("MB for 1M parameters"); plt.legend(); plt.show()''',
answer=8),

dict(id="p2", tier="pro", title="有幾個參數要留給 AdamW",
statement="預測模型：輸入 24 個特徵 → 256 → 256 → 輸出 1 個數字，三層都有偏差項。中間 256 × 256 的權重交給 Muon，其餘全部交給 AdamW。AdamW 負責幾個參數？",
hint="輸入層權重 24 × 256，偏差 256；隱藏層偏差 256；輸出層權重 256 × 1，偏差 1。",
starter='''shapes = {"input.weight": (256, 24), "input.bias": (256,), "hidden.weight": (256, 256),
          "hidden.bias": (256,), "output.weight": (1, 256), "output.bias": (1,)}
# TODO：hidden.weight 給 Muon，其餘加總
answer = None''',
solution='''shapes = {"input.weight": (256, 24), "input.bias": (256,), "hidden.weight": (256, 256),
          "hidden.bias": (256,), "output.weight": (1, 256), "output.bias": (1,)}
count = {k: math.prod(s) for k, s in shapes.items()}
muon_n = sum(n for k, n in count.items() if k.startswith("hidden") and len(shapes[k]) == 2)
answer = sum(count.values()) - muon_n
print("Muon", muon_n, " AdamW", answer, f" Muon 占 {muon_n / sum(count.values()):.1%}")
check(answer)''',
viz='''cols = ["#b0215f" if k == "hidden.weight" else "#8e44ad" for k in count]
plt.figure(figsize=(6.5, 3.6)); plt.barh(list(count), list(count.values()), color=cols); plt.gca().invert_yaxis()
plt.xscale("log"); plt.xlabel("number of parameters (log scale)"); plt.title("pink = Muon, purple = AdamW"); plt.tight_layout(); plt.show()''',
answer=6913),

dict(id="p3", tier="pro", title="第 700 步的學習率",
statement="總共訓練 1,000 步。前 100 步 warmup，從 0 直線升到最高點 0.001；之後用 cosine 降到 0：η = 0.001 × ½ (1 + cos(π × 進度))，進度從第 100 步的 0 走到第 1,000 步的 1。第 700 步的學習率是**千分之幾**？（例如 0.0005 就填 0.5）",
hint="進度 = (700 − 100) / 900 = 2/3，cos(120°) = −0.5。",
starter='''def lr_at(step, peak=0.001, warmup=100, total=1000):
    if step < warmup: return peak * step / warmup
    # TODO：cosine 下降
    return None

answer = None      # lr_at(700) * 1000''',
solution='''def lr_at(step, peak=0.001, warmup=100, total=1000):
    if step < warmup: return peak * step / warmup
    p = (step - warmup) / (total - warmup)
    return peak * 0.5 * (1 + math.cos(math.pi * p))

answer = lr_at(700) * 1000
check(answer)''',
viz='''# 為什麼要降學習率：同樣的 RMSProp，固定學習率會在谷底一直跳
def rms_run(schedule, T=200):
    w, s, loss = W0.copy(), {}, []
    for t in range(T):
        loss.append(f(w)); w = w - 0.25 * schedule(t / T) * rmsprop(s, grad(w), w)
    return loss
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
axs[0].plot([lr_at(t) for t in range(1001)], color="#2a6f97", lw=2.5); axs[0].plot(700, lr_at(700), "o", color="#e4572e"); axs[0].set_title("warmup + cosine"); axs[0].set_xlabel("step")
axs[1].semilogy(rms_run(lambda p: 1), color="#6b6a63", label="constant lr"); axs[1].semilogy(rms_run(lambda p: 0.5 * (1 + math.cos(math.pi * p))), color="#3d8b5f", label="cosine lr")
axs[1].set_title("RMSProp loss"); axs[1].set_xlabel("step"); axs[1].legend(); plt.show()''',
answer=0.25),
]
