"""主幹一：用導數資訊（梯度類）。"""
import math

import numpy as np

from .viz import A, C, E, P, Plane, R, T, clip_poly

valley = lambda x, y: x * x / 2 + 4 * y * y
VP = Plane((-5, 2), (-2, 2), valley, [.1, .5, 1.2, 2.5, 4.5, 7.5, 11.5, 16, 21])


def walker(plane, goal=(0, 0), extra=None):
    """畫走過的路徑與目前位置；extra(ns) 可多畫箭頭。"""
    def view(ns, M):
        h = M.setdefault("h", [])
        pos = (float(ns["x"]), float(ns["y"])) if np.ndim(ns["x"]) == 0 else tuple(map(float, ns["x"]))
        if not h or h[-1] != pos:
            h.append(pos)
        g = plane.pt(goal)
        out = [T("goal", g[0], g[1] + 6, "★", 18, "gold")]
        if len(h) > 1:
            out.append(P("path", plane.pts(h), "acc", 2.5))
        out += [C(f"h{i}", *plane.pt(p), 3, "acc") for i, p in enumerate(h[:-1])]
        if extra:
            out += extra(ns, pos)
        return out + [C("now", *plane.pt(pos), 7, "ink")]
    return view


def arrow_to(plane, vec, color="green", label="下一步", scale=1.0):
    def ex(ns, pos):
        d = vec(ns)
        if d is None:
            return []
        q = plane.pt((pos[0] + d[0] * scale, pos[1] + d[1] * scale))
        p = plane.pt(pos)
        if np.hypot(q[0] - p[0], q[1] - p[1]) < 9:
            return []
        return [A("arr", *p, *q, color, 3), T("arrt", q[0], q[1] - 9, label, 12, color, "middle", 1)]
    return ex


GD = dict(
    id="gd", name="梯度下降", en="Gradient Descent", year="1847", lesson="optimizers.html",
    plain="蒙著眼下山：用腳探出哪邊最陡，就往下坡踏一步，再探一次。",
    yes=["目標可微分，算得出梯度", "參數很多，每一步都要便宜", "只要夠好的解，不要求小數點後很多位"],
    no=["山谷又窄又長時會左右彈，走得很慢", "目標有跳階、算不出梯度"],
    ug="梯度指向「上升最快」的方向，所以往反方向走。學習率 lr 是步伐大小：太小走不完，太大會彈出山谷。",
    grad="目標是凸函數且梯度 L-Lipschitz 時，取 lr = 1/L，誤差以 O(1/k) 下降；若再加上 μ-強凸，誤差每步至少乘上 (1 − μ/L)。條件數 L/μ 越大越慢。",
    phd="只用一階資訊的方法，在平滑凸問題上最快也只能到 O(1/k²)，Nesterov 加速剛好達到這個下界。非凸時只保證走到梯度接近 0 的點，不保證是谷底。",
    pro="先把每個變數縮放到差不多的大小，常常比換演算法更有效。學習率從 0.1、0.01、0.001 掃一遍，畫損失曲線來選。",
    lib="torch.optim.SGD(model.parameters(), lr=0.1)",
    quiz=dict(q="動畫裡 y 方向為什麼左右彈來彈去？", opts=["梯度算錯了", "y 方向比較陡，同樣的 lr 對它來說太大步", "起點選得不好"], a=1,
              why="y 方向的坡度是 8y，x 方向只有 x。同一個 lr 乘上去，y 一步就跨過谷底到對面。"),
    code='''
def grad(x, y):                 # f(x, y) = x²/2 + 4y² 的梯度
    return x, 8 * y

x, y, lr = -4.5, 1.6, 0.22      #@1
for k in range(1, 16):          #@2
    gx, gy = grad(x, y)         #@3
    x = x - lr * gx
    y = y - lr * gy             #@4
print("最後位置：", round(x, 3), round(y, 3))
''',
    pseudo=["選起點 x 和學習率 lr", "重複 k = 1, 2, …：", "    算出目前位置的梯度 g", "    x ← x − lr × g（往下坡走）"],
    cap={1: "從 ({x:.1f}, {y:.1f}) 出發，目標是星星。學習率 lr = {lr}。", 2: "第 {k} 次迭代開始。",
         3: "這裡的梯度是 ({gx:.2f}, {gy:.2f})。綠色箭頭是它的反方向，也就是下坡。", 4: "走一步，到了 ({x:.2f}, {y:.2f})，高度 f = {x*x/2+4*y*y:.3f}。"},
    vars=["k", "x", "y", "gx", "gy", ("f(x, y)", "x*x/2 + 4*y*y")],
    fold=("'k' in globals() and k > 3", {4}),
    view=walker(VP, extra=arrow_to(VP, lambda n: (-n["lr"] * n["gx"], -n["lr"] * n["gy"]) if n["_p"] == 3 else None)),
    base=VP.base,
)

MOM = dict(
    id="momentum", name="Momentum", en="Heavy-ball Momentum", year="1964", lesson="optimizers.html",
    plain="換成一顆有重量的球：左右晃動會互相抵銷，往前的速度會一路累積。",
    yes=["山谷又窄又長，梯度下降一直左右彈", "訓練影像模型等深度網路"],
    no=["慣性太大會衝過頭，要再繞回來", "多一個參數 β 要調"],
    ug="速度 v 記住以前的方向。每一步先把舊速度打折（乘 β），再加上新的下坡力道，然後照速度走。",
    grad="在強凸二次函數上，選最好的 lr 與 β，收斂率從 (κ−1)/(κ+1) 進步到 (√κ−1)/(√κ+1)，κ 是條件數。κ = 100 時大約快 10 倍。",
    phd="Polyak 動量在一般強凸函數上可能不收斂，存在反例；Nesterov 版本把梯度改在「先走一步」的位置算，才有全域的加速保證。",
    pro="β 先用 0.9。加大 β 時，等效步長約放大 1/(1−β) 倍，所以 lr 要跟著調小。",
    lib="torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9, nesterov=True)",
    quiz=dict(q="β = 0 時，Momentum 會變成什麼？", opts=["停在原地", "普通的梯度下降", "牛頓法"], a=1, why="舊速度乘 0 就不見了，只剩這一步的梯度，就是梯度下降。"),
    code='''
def grad(x, y):                     # f(x, y) = x²/2 + 4y² 的梯度
    return x, 8 * y

x, y = -4.5, 1.6                    #@1
vx, vy, lr, beta = 0, 0, 0.07, 0.7  #@2
for k in range(1, 26):              #@3
    gx, gy = grad(x, y)             #@4
    vx = beta * vx - lr * gx
    vy = beta * vy - lr * gy        #@5
    x, y = x + vx, y + vy           #@6
print("最後位置：", round(x, 3), round(y, 3))
''',
    pseudo=["選起點 x", "速度 v ← 0，設定 lr 與慣性 β", "重複 k = 1, 2, …：", "    算出梯度 g", "    v ← β × v − lr × g（舊速度打折，加上下坡力道）", "    x ← x + v（照速度走）"],
    cap={1: "球放在 ({x:.1f}, {y:.1f})。", 2: "一開始靜止。β = {beta}：每一步保留七成的舊速度。", 3: "第 {k} 次迭代開始。",
         4: "算出梯度 ({gx:.2f}, {gy:.2f})。這次不直接照它走。", 5: "新速度 = 舊速度打折 + 下坡力道 = ({vx:.2f}, {vy:.2f})，就是綠色箭頭。", 6: "照速度移動到 ({x:.2f}, {y:.2f})，高度 f = {x*x/2+4*y*y:.3f}。"},
    vars=["k", "x", "y", "vx", "vy", ("f(x, y)", "x*x/2 + 4*y*y")],
    fold=("'k' in globals() and k > 3", {6}),
    view=walker(VP, extra=arrow_to(VP, lambda n: (n["vx"], n["vy"]) if n["_p"] == 5 else None, label="速度 v")),
    base=VP.base,
)

ADAM = dict(
    id="adam", name="Adam", en="Adaptive Moment Estimation", year="2014", lesson="optimizers.html",
    plain="每個旋鈕各自決定步伐：一直很陡的方向走小步，一直很平的方向走大步，再加上慣性。",
    yes=["深度學習的第一個嘗試", "各參數的梯度大小差很多", "梯度有雜訊或很稀疏"],
    no=["參數少又平滑時，BFGS 通常更快更準", "想要權重衰減時，請用 AdamW"],
    ug="m 是梯度的平均（往哪走），v 是梯度平方的平均（平常多陡）。用 m ÷ √v 當步伐，每個方向的步伐就差不多大。",
    grad="m、v 從 0 開始，前幾步會偏小，所以除以 (1 − βᵗ) 修正。梯度固定不變時，每步大小約等於 lr，與梯度大小無關。",
    phd="原論文的收斂證明有漏洞：Reddi 等（2018）給出 Adam 不收斂的凸問題，並提出 AMSGrad。實務上仍常用，部分原因是資料的雜訊型態和反例不同。",
    pro="常用起點 lr = 3e-4 或 1e-3，β 用預設值。訓練大模型時加上暖身（warm-up）與學習率衰減。",
    lib="torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)",
    quiz=dict(q="第一步時，x 和 y 的坡度差很多，Adam 兩個方向走的距離如何？", opts=["y 走得遠很多", "幾乎一樣遠", "只有 x 會動"], a=1, why="第一步修正後 m̂ = g、v̂ = g²，相除只剩正負號，所以兩邊都剛好走 lr。"),
    code='''
def grad(x, y):                         # f(x, y) = x²/2 + 4y² 的梯度
    return x, 8 * y

x, y, lr, b1, b2 = -4.5, 1.6, 0.5, 0.8, 0.95      #@1
mx = my = vx = vy = 0.0                 #@2
for t in range(1, 31):                  #@3
    gx, gy = grad(x, y)                 #@4
    mx = b1 * mx + (1 - b1) * gx
    my = b1 * my + (1 - b1) * gy        #@5
    vx = b2 * vx + (1 - b2) * gx ** 2
    vy = b2 * vy + (1 - b2) * gy ** 2   #@6
    c1, c2 = 1 - b1 ** t, 1 - b2 ** t   #@7
    x -= lr * (mx / c1) / ((vx / c2) ** 0.5 + 1e-8)
    y -= lr * (my / c1) / ((vy / c2) ** 0.5 + 1e-8)     #@8
print("最後位置：", round(x, 3), round(y, 3))
''',
    pseudo=["選起點 x，設定 lr、β₁、β₂", "平均值 m ← 0，v ← 0", "重複 t = 1, 2, …：", "    算出梯度 g", "    m ← β₁m + (1−β₁)g（平均方向）", "    v ← β₂v + (1−β₂)g²（平均陡度）", "    算修正係數：m̂ = m/(1−β₁ᵗ)，v̂ = v/(1−β₂ᵗ)", "    x ← x − lr × m̂ / √v̂"],
    cap={1: "和梯度下降同一個起點、同一座山谷。", 2: "兩本帳都從 0 開始：m 記方向，v 記陡度。", 3: "第 {t} 次迭代開始。", 4: "梯度 ({gx:.2f}, {gy:.2f})：y 方向陡得多。",
         5: "更新平均方向 m = ({mx:.2f}, {my:.2f})。", 6: "更新平均陡度 v = ({vx:.2f}, {vy:.2f})。", 7: "帳本剛開張，數字偏小，除以 {c1:.2f} 和 {c2:.2f} 補回來。", 8: "走到 ({x:.2f}, {y:.2f})，高度 f = {x*x/2+4*y*y:.3f}。"},
    vars=["t", "x", "y", "mx", "my", "vx", "vy"],
    fold=("'t' in globals() and t > 2", {8}),
    view=walker(VP), base=VP.base,
)

boyd = lambda x, y: np.exp(x + 3 * y - .1) + np.exp(x - 3 * y - .1) + np.exp(-x - .1)
NP = Plane((-2.6, 1), (-1.1, 1.1), boyd, [2.6, 2.8, 3.2, 3.8, 4.6, 6, 8, 11, 15, 20])
NEWTON = dict(
    id="newton", name="牛頓法", en="Newton's Method", year="17 世紀",
    plain="不只摸坡度，還摸「坡度怎麼變」。在腳下套一個碗，直接跳到碗底。",
    yes=["參數不多（幾百以內）又平滑", "需要很高的精確度", "當作內點法、SQP 的核心步驟"],
    no=["參數很多時，二階導數表太大，算不動", "離谷底太遠或非凸時，可能跳錯方向"],
    ug="二階導數（Hessian，H）描述地形彎多少。解方程式 H d = −g，就得到跳到碗底的一步 d。",
    grad="靠近解時是二次收斂：正確的位數每步大約加倍。每步要解一個 n×n 線性方程組，成本 O(n³)。離解較遠時要用回溯線搜尋縮短步伐。",
    phd="對自協和（self-concordant）函數，迭代次數有不依賴條件數的上界，這是內點法多項式時間證明的基礎。非凸時可用信賴域或三次正則化，避開鞍點。",
    pro="別自己求反矩陣，用 Cholesky 解方程組；分解失敗就表示 H 不是正定，要加上 λI。H 很稀疏時可以做到上百萬個變數。",
    lib='scipy.optimize.minimize(f, x0, jac=grad, hess=hess, method="trust-exact")',
    quiz=dict(q="如果地形剛好是一個完美的碗（二次函數），牛頓法要走幾步？", opts=["1 步", "10 步左右", "看起點而定"], a=0, why="套上去的碗和地形一模一樣，一跳就到碗底。"),
    code='''
import numpy as np

# f = e^(x+3y-0.1) + e^(x-3y-0.1) + e^(-x-0.1)
def parts(p):
    x, y = p
    return np.exp([x + 3*y - 0.1, x - 3*y - 0.1, -x - 0.1])

def f(p):
    return parts(p).sum()

J = np.array([[1, 3], [1, -3], [-1, 0]])
x = np.array([-2.2, 0.9])                #@1
for k in range(1, 9):                    #@2
    e = parts(x)
    g = J.T @ e                          #@3
    H = J.T @ (e[:, None] * J)           #@4
    d = np.linalg.solve(H, -g)           #@5
    if -g @ d < 1e-9:
        break
    t = 1.0
    while f(x + t * d) > f(x) + 0.1 * t * (g @ d):
        t = t / 2                        #@6
    x = x + t * d                        #@7
print("解：", x.round(4), " f =", round(f(x), 4))
''',
    pseudo=["選起點 x", "重複：", "    算梯度 g（坡度）", "    算 Hessian H（彎曲程度）", "    解 H d = −g，得到跳躍方向 d；d 已經很小就停止", "    若跳完沒有明顯變低，步長 t 減半再試", "    x ← x + t × d"],
    cap={1: "從 ({x[0]:.1f}, {x[1]:.1f}) 出發。", 2: "第 {k} 次迭代開始。", 3: "坡度 g = ({g[0]:.2f}, {g[1]:.2f})。", 4: "再算彎曲程度 H。這是梯度下降沒有用到的資訊。",
         5: "套上一個碗，碗底在綠色箭頭的尖端。", 6: "跳太遠，沒有變低。步長減半，變成 {t}。", 7: "跳到 ({x[0]:.3f}, {x[1]:.3f})，f = {f(x):.6f}。"},
    vars=["k", "x", "g", "d", "t", ("f(x)", "f(x)")],
    fold=("'k' in globals() and k > 2", {5, 7}),
    view=walker(NP, (-.3466, 0), arrow_to(NP, lambda n: n["d"] if n["_p"] == 5 else (n["t"] * n["d"] if n["_p"] == 6 else None), label="碗底")),
    base=NP.base,
)

rosen = lambda x, y: (1 - x) ** 2 + 10 * (y - x * x) ** 2
RP = Plane((-1.8, 1.6), (-.7, 2), rosen, [.15, .6, 1.5, 3, 5.5, 10, 18, 32, 55])
BFGS = dict(
    id="bfgs", name="BFGS", en="Quasi-Newton BFGS", year="1970",
    plain="不直接量彎曲程度，而是邊走邊猜：比較前後兩次坡度的變化，就知道這條路有多彎。",
    yes=["平滑、參數幾十到幾千個", "有梯度，但二階導數很難算", "想要比梯度下降快很多"],
    no=["梯度有雜訊時，猜出來的彎曲會亂掉", "參數上萬時改用 L-BFGS，省記憶體"],
    ug="s 是走了多遠，y 是坡度變了多少。用 s 和 y 修正一張「彎曲地圖」B，下一步就能像牛頓法一樣跳。",
    grad="更新式滿足割線條件 B⁺y = s（這裡 B 近似 H⁻¹）。只要 sᵀy > 0，B 就保持正定；Wolfe 線搜尋可以保證這件事。局部收斂是超線性。",
    phd="凸問題配 Wolfe 線搜尋有全域收斂證明（Powell，1976）；非凸時存在不收斂的例子（Dai，2002；Mascarenhas，2004），但實務上很少遇到。",
    pro="SciPy 的 minimize 在沒有限制時，預設就是 BFGS。一定要提供梯度，不然它用差分估計，又慢又不準。",
    lib='scipy.optimize.minimize(f, x0, jac=grad, method="L-BFGS-B", bounds=bounds)',
    quiz=dict(q="BFGS 靠什麼猜出地形的彎曲？", opts=["每一步都算二階導數", "前後兩次梯度的差", "隨機試幾個點"], a=1, why="走了 s 之後，梯度變了 y。y 和 s 的比例就是彎曲程度，不必算二階導數。"),
    code='''
import numpy as np

def f(p):                                    # 彎曲的山谷，最低點在 (1, 1)
    return (1 - p[0])**2 + 10 * (p[1] - p[0]**2)**2

def grad(p):
    return np.array([-2*(1 - p[0]) - 40*p[0]*(p[1] - p[0]**2), 20*(p[1] - p[0]**2)])

x = np.array([-1.0, 1.6])                    #@1
B, g, I = np.eye(2), grad(x), np.eye(2)      #@2
for k in range(1, 40):                       #@3
    d = -B @ g                               #@4
    t = 1.0
    while f(x + t*d) > f(x) + 1e-4 * t * (g @ d):
        t = t / 2
    s = t * d
    x = x + s                                #@5
    y = grad(x) - g
    g = g + y                                #@6
    if np.linalg.norm(g) < 1e-5:
        break
    if s @ y > 1e-12:
        r = 1 / (s @ y)
        B = (I - r*np.outer(s, y)) @ B @ (I - r*np.outer(y, s)) + r*np.outer(s, s)   #@7
print("解：", x.round(4), " 迭代次數：", k)
''',
    pseudo=["選起點 x", "彎曲地圖 B ← 單位矩陣，算梯度 g", "重複，直到梯度夠小：", "    d ← −B g（用地圖修正下坡方向）", "    線搜尋找步長 t；s ← t × d；x ← x + s", "    y ← 新梯度 − 舊梯度", "    用 s 和 y 更新地圖 B"],
    cap={1: "彎彎的山谷，最低點在 (1, 1)。從 ({x[0]:.1f}, {x[1]:.1f}) 出發。", 2: "地圖 B 一開始是空白的，所以第一步等於梯度下降。", 3: "第 {k} 次迭代開始。",
         4: "用地圖修正後的方向是綠色箭頭（只畫方向）。", 5: "步長 t = {t:.3g}，走到 ({x[0]:.2f}, {x[1]:.2f})，f = {f(x):.4f}。", 6: "比較新舊梯度：坡度變了多少，就代表這條路有多彎。", 7: "把這次的發現寫進地圖 B。下一步會跳得更準。"},
    vars=["k", "x", "g", "B", "t", ("f(x)", "f(x)")],
    fold=("'k' in globals() and k > 2", {5}),
    view=walker(RP, (1, 1), arrow_to(RP, lambda n: n["d"] / np.linalg.norm(n["d"]) * .55 if n["_p"] == 4 else None, label="方向 d")),
    base=RP.base,
)

# 內點法（障礙法）：max 3x + 2y
LA = np.array([[1, 1], [1, 3], [1, 0], [-1, 0], [0, -1]], float)
Lb = np.array([4, 6, 3, 0, 0], float)
IP = Plane((-.4, 4.4), (-.4, 2.6), xl="x", yl="y")
IPOLY = clip_poly(LA, Lb, (-1, 9, -1, 9))
IP.base = [P("", IP.pts(IPOLY), "blue", 2, "blue", "", .16)] + IP.base


def ip_view(ns, M):
    h = M.setdefault("h", [])
    p = tuple(map(float, ns["x"]))
    if ns["_p"] in (1, 5):
        h.append(p)
    c = 3 * p[0] + 2 * p[1]
    ln = [(-1, (c + 3) / 2), (5, (c - 15) / 2)]
    out = [P("obj", IP.pts(ln), "gold", 2, "", "6 4"), T("star", *IP.pt((3, .93)), "★", 18, "gold")]
    if len(h) > 1:
        out.append(P("path", IP.pts(h), "acc", 2.5))
    out += [C(f"h{i}", *IP.pt(q), 4, "acc") for i, q in enumerate(h)]
    return out + [C("now", *IP.pt(p), 7, "ink")]


INTERIOR = dict(
    id="interior", name="內點法", en="Interior-Point (Barrier) Method", year="1984",
    plain="牆壁會發出推力，越靠近越強。球在房間中央往目標滾，再慢慢把推力關小，最後貼到最好的牆角。",
    yes=["大型 LP、QP、凸問題", "限制很多、矩陣很稀疏", "需要可靠的對偶值與最佳性證明"],
    no=["要反覆小改再重解時，單純形法比較容易熱啟動", "答案在內部逼近，要多一步才會落在頂點"],
    ug="用 −log(離牆距離) 當推力：靠近牆就變無限大，所以永遠不會撞牆。參數 t 越大，推力相對越小，解就越靠近真正的答案。",
    grad="每個 t 對應一個中心點，連起來叫中央路徑。障礙法的對偶間隙剛好是 m/t（m 是限制數），所以 t 每次乘固定倍數，間隙就等比縮小。",
    phd="短步法需要 O(√m log(1/ε)) 次牛頓迭代。實務求解器用 Mehrotra 預測校正的原始對偶法，不論規模，常常 20 到 60 次就結束。",
    pro="Gurobi 用 Method=2 指定內點法（barrier），結束後會做 crossover 換成頂點解。只要目標值、不需要頂點時，設 Crossover=0 可以省很多時間。",
    lib='scipy.optimize.linprog(-c, A_ub=A, b_ub=b, method="highs-ipm")',
    quiz=dict(q="為什麼不一開始就把 t 設得很大？", opts=["電腦存不下大數字", "推力太弱、牆邊地形太陡，牛頓法很難走", "會找到比較差的答案"], a=1, why="t 很大時地形在牆邊突然變陡，從遠處出發幾乎走不動。慢慢加大，每次都從附近出發，就很順。"),
    code='''
import numpy as np
c = np.array([3.0, 2.0])                       # 最大化 3x + 2y
A = np.array([[1, 1], [1, 3], [1, 0], [-1, 0], [0, -1]], float)
b = np.array([4, 6, 3, 0, 0], float)           # 限制：A x ≤ b

def phi(x, t):                                 # 要最小化的函數：−t·目標 + 牆壁推力
    s = b - A @ x
    return np.inf if s.min() <= 0 else -t * (c @ x) - np.log(s).sum()

x, t = np.array([0.4, 1.4]), 0.3               #@1
while len(b) / t > 0.01:                       #@2
    for _ in range(30):
        s = b - A @ x                          #@3
        g = -t * c + A.T @ (1 / s)
        H = A.T @ ((1 / s**2)[:, None] * A)
        d = np.linalg.solve(H, -g)             #@4
        if -g @ d < 1e-6:
            break
        a = 1.0
        while phi(x + a*d, t) > phi(x, t) + 0.1 * a * (g @ d):
            a = a / 2
        x = x + a * d                          #@5
    t = t * 3                                  #@6
print("解：", x.round(3), " 目標值：", round(c @ x, 3))
''',
    pseudo=["從房間內部一點 x 出發，t 先取小", "重複，直到誤差上限 m/t 夠小：", "    算離每面牆的距離 s = b − Ax", "    用牛頓法算出方向 d（目標拉力 + 牆壁推力）", "    x ← x + a × d，不可撞牆", "    t ← 3t（推力關小一點）"],
    cap={1: "藍色區域是可行範圍。從裡面的 ({x[0]:.1f}, {x[1]:.1f}) 出發，不走邊。", 2: "t = {t:.2f}，離最佳值最多還差 {len(b)/t:.3g}。", 3: "離五面牆的距離：{fmt(s.round(2))}。",
         4: "目標往右上拉，牆往內推，合起來的方向是 ({d[0]:.2f}, {d[1]:.2f})。", 5: "走到 ({x[0]:.3f}, {x[1]:.3f})，目標值 {c@x:.3f}。", 6: "站穩了，把 t 加大到 {t:.2f}，牆的推力相對變弱。"},
    vars=["t", "x", "s", ("目標值", "c @ x"), ("誤差上限 m/t", "len(b)/t")],
    fold=("t > 0.5", {5, 6}),
    view=ip_view, base=IP.base,
)

QF = lambda x, y: .5 * (x - 3) ** 2 + 2 * (y - 2.2) ** 2
AP = Plane((-1, 4), (-1.2, 3), QF, [.15, .6, 1.4, 2.6, 4.4, 7, 11, 16])
AP.base = [E("", AP.X(0), AP.Y(0), AP.X(1.5) - AP.X(0), AP.Y(0) - AP.Y(1.5), 0, "green", "green"), T("", AP.X(0), AP.Y(-.35), "允許範圍", 13, "green", "middle", 1)] + AP.base


def admm_view(ns, M):
    h = M.setdefault("h", [])
    x, z = tuple(map(float, ns["x"])), tuple(map(float, ns["z"]))
    if ns["_p"] in (1, 5):
        h.append((x, z))
    out = [T("star", *AP.pt((3, 2.1)), "★", 18, "gold")]
    if len(h) > 1:
        out += [P("px", AP.pts([a for a, _ in h]), "blue", 1.5, "", "4 3"), P("pz", AP.pts([b for _, b in h]), "acc", 1.5, "", "4 3")]
    px, pz = AP.pt(x), AP.pt(z)
    out += [P("gap", [px, pz], "muted", 2)]
    if ns["_p"] == 4:
        out.append(C("aim", *AP.pt(ns["x"] + ns["u"]), 5, "gold"))
    return out + [C("x", *px, 9, "blue"), C("z", *pz, 9, "acc"), T("tx", px[0], px[1] - 14, "x", 15, "blue", "middle", 1), T("tz", pz[0] - 14, pz[1] + 18, "z", 15, "acc", "middle", 1)]


ADMM = dict(
    id="admm", name="ADMM", en="Alternating Direction Method of Multipliers", year="1975",
    plain="兩個人各管一件事：一個只管省錢，一個只管守規矩。每輪各自提案，再用「欠帳本」逼他們講好。",
    yes=["目標 = 兩塊各自好解的部分", "資料分散在很多台機器", "LASSO、影像還原、大型凸問題，中等精度就夠"],
    no=["要很高的精確度時，後段收斂慢", "參數 ρ 沒調好會拖很久"],
    ug="把變數複製成 x 和 z 兩份。x 顧目標、z 顧限制，u 記錄兩份一直以來差多少。差距歸零時，就同時滿足兩邊。",
    grad="凸問題對任何 ρ > 0 都收斂，一般是 O(1/k)。監看兩個殘差：原始殘差 ‖x − z‖ 與對偶殘差 ρ‖zᵏ − zᵏ⁻¹‖，兩者都小才能停。",
    phd="ADMM 等於把 Douglas–Rachford 分裂法用在對偶問題上。直接推廣到三塊以上不一定收斂（Chen 等，2016），需要加修正步或強凸條件。",
    pro="QP 求解器 OSQP 的核心就是 ADMM。原始殘差遠大於對偶殘差時加大 ρ，反過來就縮小。需要高精度時，最後再做一次 polishing。",
    lib="import osqp; m = osqp.OSQP(); m.setup(P, q, A, l, u); m.solve()",
    quiz=dict(q="u 這本「欠帳本」什麼時候會停止變動？", opts=["x 和 z 變成同一點時", "跑滿 100 次時", "z 碰到邊界時"], a=0, why="u 每輪加上 x − z。兩個人意見一致，差就是 0，帳本自然不動了。"),
    code='''
import numpy as np
q = np.array([1.0, 4.0])                     # 目標：½(x−3)² + 2(y−2.2)²
a = np.array([3.0, 2.2])
rho, radius = 1.0, 1.5                       # 限制：必須在半徑 1.5 的圓裡

x = z = u = np.zeros(2)                      #@1
for k in range(1, 26):                       #@2
    x = (q * a + rho * (z - u)) / (q + rho)  #@3
    v = x + u
    z = v * min(1, radius / np.linalg.norm(v))   #@4
    u = u + x - z                            #@5
    if np.linalg.norm(x - z) < 1e-3:
        break
print("解：", z.round(3), " 迭代次數：", k)
''',
    pseudo=["x、z、欠帳 u 都從 0 開始", "重複，直到 x 和 z 夠接近：", "    x ← 讓目標變小，但別離 z − u 太遠", "    z ← 把 x + u 拉回允許範圍內最近的點", "    u ← u + (x − z)（把差距記帳）"],
    cap={1: "藍點 x 只想靠近星星，橘點 z 只能待在綠色圓裡。", 2: "第 {k} 輪開始。", 3: "x 往星星靠，停在 ({x[0]:.2f}, {x[1]:.2f})。", 4: "把 x + u（黃點）拉回圓內，得到 z = ({z[0]:.2f}, {z[1]:.2f})。", 5: "兩人還差 {np.linalg.norm(x-z):.3f}，記進帳本 u = ({u[0]:.2f}, {u[1]:.2f})。"},
    vars=["k", "x", "z", "u", ("‖x − z‖", "np.linalg.norm(x-z)")],
    fold=("'k' in globals() and k > 3", {5}),
    view=admm_view, base=AP.base,
)

# ── 每個方向各有一本「里程表」的方法：右上角畫出里程表與步伐
def meters(rows, x=332, y=24):
    """rows: [(名稱, 數值, 滿格值, 顏色)]，畫成一排小長條。"""
    out = [R("mb", x - 10, y - 14, 182, 14 + 21 * len(rows), "#fff", "line", .92, 8)]
    for i, (name, v, top, col) in enumerate(rows):
        yy = y + 21 * i
        out += [T(f"mt{i}", x, yy + 5, name, 12, col, "start", 1), R(f"mr{i}", x + 62, yy - 5, 62 * min(1, max(0, v) / top) + 1, 11, col, "", .8, 3),
                T(f"mv{i}", x + 166, yy + 5, f"{v:.2f}", 11, "muted", "end")]
    return out


ADAGRAD = dict(
    id="adagrad", name="AdaGrad", en="Adaptive Gradient", year="2011", lesson="optimizers.html",
    plain="常走的路越走越小步，少走的路保留大步。每個旋鈕有自己的里程表。",
    yes=["資料很稀疏，例如文字與推薦系統", "凸問題，想少調學習率"],
    no=["訓練很久時，步伐會縮到幾乎不動"],
    ug="G 把每一次的「梯度平方」加起來，像里程表，只會增加。步伐是 lr × g ÷ √G：里程越多，步伐越小。x 和 y 各看各的里程表。",
    grad="線上凸最佳化的遺憾（regret，和事後最佳解的累積差距）是 O(√T)，而且上界由各座標的梯度大小決定，所以稀疏特徵特別有利。等效學習率約以 1/√k 遞減，不必自己排程。",
    phd="完整版用梯度外積矩陣的平方根當預處理器，成本太高，實務只留對角線；Shampoo 走的是中間路線。平滑非凸問題上，AdaGrad-Norm 不必知道 Lipschitz 常數，也有 O(log T/√T) 的收斂率（Ward 等，2019）。",
    pro="里程表只增不減，所以後期會停住。深度網路通常改用 Adam 或 AdamW；稀疏的嵌入表與線性模型仍然值得試。",
    lib="torch.optim.Adagrad(params, lr=0.01)",
    quiz=dict(q="為什麼 AdaGrad 的步伐越來越小？", opts=["學習率 lr 被改小了", "G 只會增加，除以 √G 後就越來越小", "梯度算不準了"], a=1,
              why="lr 從頭到尾都一樣。變大的是分母 √G，因為平方不會是負數，加了就回不去。"),
    code="""
def grad(x, y):                     # f(x, y) = x²/2 + 4y² 的梯度
    return x, 8 * y

x, y, lr = -4.5, 1.6, 1.2           #@1
Gx = Gy = 0.0                       #@2
for k in range(1, 25):              #@3
    gx, gy = grad(x, y)             #@4
    Gx = Gx + gx ** 2
    Gy = Gy + gy ** 2               #@5
    x = x - lr * gx / Gx ** 0.5
    y = y - lr * gy / Gy ** 0.5     #@6
print("最後位置：", round(x, 3), round(y, 3))
""",
    pseudo=["選起點 x 和學習率 lr", "里程表 G ← 0，每個方向一個", "重複 k = 1, 2, …：", "    算出梯度 g", "    G ← G + g²（各方向分開累加）", "    x ← x − lr × g / √G"],
    cap={1: "和梯度下降同一個起點、同一座山谷。lr = {lr}，可以設得比較大。", 2: "兩個里程表都歸零：一個給 x 方向，一個給 y 方向。", 3: "第 {k} 次迭代開始。", 4: "梯度 ({gx:.2f}, {gy:.2f})。",
         5: "里程表往上加。看右上角：√G 變成 {Gx**.5:.2f} 和 {Gy**.5:.2f}，只增不減。", 6: "除以里程表再走，到了 ({x:.2f}, {y:.2f})。x 方向的等效學習率剩 {lr/Gx**.5:.3f}。"},
    vars=["k", "x", "y", "gx", "gy", "Gx", "Gy", ("f(x, y)", "x*x/2 + 4*y*y")],
    fold=("'k' in globals() and k > 3", {6}),
    view=walker(VP, extra=lambda ns, pos: meters([("√G　x", ns.get("Gx", 0) ** .5, 16, "blue"), ("√G　y", ns.get("Gy", 0) ** .5, 16, "green")])),
    base=VP.base,
)

RVP = Plane((-5, 4), (-2.6, 2.6))


def rms_view(ns, M):
    goal = ns.get("goal", (0, 0))
    h = M.setdefault("h", [])
    pos = (float(ns["x"]), float(ns["y"]))
    if not h or h[-1] != pos:
        h.append(pos)
    kx, ky = RVP.X(1) - RVP.X(0), RVP.Y(0) - RVP.Y(1)
    out = [E(f"r{i}", *RVP.pt(goal), math.sqrt(2 * v) * kx, math.sqrt(v / 4) * ky, 0, "blue", "") for i, v in enumerate((.4, 1.6, 4.2))]
    out += [T("goal", RVP.X(goal[0]), RVP.Y(goal[1]) + 6, "★", 18, "gold"), P("path", RVP.pts(h if len(h) > 1 else h * 2), "acc", 2.5)]
    out += [C(f"h{i}", *RVP.pt(p), 3, "acc") for i, p in enumerate(h[:-1])]
    out += meters([("√v　x", ns.get("vx", 0) ** .5, 8, "blue"), ("√v　y", ns.get("vy", 0) ** .5, 8, "green")])
    return out + [C("now", *RVP.pt(pos), 7, "ink")]


RMSPROP = dict(
    id="rmsprop", name="RMSProp", en="Root Mean Square Propagation", year="2012", lesson="optimizers.html",
    plain="里程表會慢慢忘記舊的紀錄，所以步伐不會一直縮小。",
    yes=["目標會隨時間改變，例如強化學習", "循環神經網路"],
    no=["一般深度學習，Adam 多了慣性，通常更穩"],
    ug="v 是「最近的梯度平方」的平均：每一步先把舊的打九折，再加入一成新的。動畫中途星星會搬家，v 忘得掉過去，所以還追得上。",
    grad="v 是指數移動平均，記憶長度約 1/(1−ρ)：ρ = 0.9 大約記得最近 10 步。分母不再無限增加，所以 lr 固定時會在谷底附近小幅來回；要停準，就得讓 lr 衰減。",
    phd="Hinton 在課堂投影片提出，沒有正式論文。Reddi 等（2018）的不收斂反例也適用於它；Shi 等（2021）證明 ρ 夠接近 1 時，一般情況會收斂到有界的範圍；模型能完全擬合資料時，會收斂到臨界點。",
    pro="可以把它想成「沒有慣性的 Adam」。先試 lr = 1e-3、衰減率 0.99。強化學習的梯度分布一直在變，是它最常出現的地方。",
    lib="torch.optim.RMSprop(params, lr=1e-3, alpha=0.99)",
    quiz=dict(q="星星搬家以後，為什麼 RMSProp 還走得動？", opts=["它會重設學習率", "舊的梯度紀錄會慢慢忘掉，分母不會一直變大", "它知道星星要搬去哪裡"], a=1,
              why="舊紀錄每一步都打九折，很快就淡掉。AdaGrad 的里程表只增不減，搬家後就只能走小步。"),
    code="""
goal = (0.0, 0.0)                       # 谷底的位置，中途會搬家

def grad(x, y):                         # f = (x − a)²/2 + 4(y − b)² 的梯度
    return x - goal[0], 8 * (y - goal[1])

x, y, lr, rho = -4.5, 1.6, 0.3, 0.9     #@1
vx = vy = 0.0                           #@2
for k in range(1, 41):                  #@3
    if k == 21:
        goal = (2.5, -1.2)              #@4
    gx, gy = grad(x, y)
    vx = rho * vx + (1 - rho) * gx ** 2
    vy = rho * vy + (1 - rho) * gy ** 2     #@5
    x = x - lr * gx / (vx ** 0.5 + 1e-8)
    y = y - lr * gy / (vy ** 0.5 + 1e-8)    #@6
print("最後位置：", round(x, 3), round(y, 3), " 谷底：", goal)
""",
    pseudo=["選起點 x，設定 lr 與衰減率 ρ", "平均值 v ← 0", "重複 k = 1, 2, …：", "    （示範用：第 21 步時谷底搬家）", "    v ← ρv + (1−ρ)g²（忘掉一點舊的，加入新的）", "    x ← x − lr × g / √v"],
    cap={1: "同樣的山谷，從 ({x:.1f}, {y:.1f}) 出發。ρ = {rho}：舊紀錄每次打九折。", 2: "一開始還沒有紀錄。", 3: "第 {k} 次迭代開始。", 4: "谷底突然搬到 ({goal[0]}, {goal[1]})！看它追不追得上。",
         5: "更新「最近有多陡」：√v 是 {vx**.5:.2f} 和 {vy**.5:.2f}。它可以變大，也可以變小。", 6: "走到 ({x:.2f}, {y:.2f})，離谷底 {((x-goal[0])**2+(y-goal[1])**2)**.5:.2f}。"},
    vars=["k", "x", "y", "vx", "vy", ("谷底", "goal")],
    fold=("'k' in globals() and k > 2 and k != 21", {6}),
    view=rms_view, base=RVP.base,
)

WP = Plane((-2, 4), (-.6, 2.4), lambda x, y: (x - 3) ** 2 / 2, [.05, .4, 1.1, 2.2, 3.7, 5.6, 8, 10.6], xl="w₁（有用的權重）", yl="w₂（沒用到的權重）")
ADAMW = dict(
    id="adamw", name="AdamW", en="Adam with Decoupled Weight Decay", year="2017", lesson="optimizers.html",
    plain="Adam 加上獨立的「瘦身」規則：每一步都讓權重縮小一點，不和步伐計算混在一起。",
    yes=["訓練 Transformer 的常用預設", "需要權重衰減來避免過度擬合"],
    no=["參數很少又平滑的問題，BFGS 更合適"],
    ug="動畫裡 w₂ 對損失完全沒有影響，梯度永遠是 0，Adam 不會動它。瘦身規則每一步把它乘 0.94，沒用的權重就慢慢變小。代價是有用的 w₁ 也被拉住，停在比 3 小一點的地方。",
    grad="對 SGD 來說，「損失加上 L2 懲罰」和「權重衰減」等價；對 Adam 不等價，因為 L2 的梯度會被 √v 縮放，梯度大的權重反而衰減得少。AdamW 把衰減搬到外面，每個權重的縮小比例都一樣。",
    phd="AdamW 不再是最小化「損失 + L2」。Xie–Li（2024）指出，全批次下若收斂，它會走向 ‖w‖∞ ≤ 1/λ 限制下的 KKT 點。Zhuang 等（2022）則從近端更新與尺度無關性解釋它的優勢。",
    pro="偏差項（bias）與正規化層的參數通常不做權重衰減。衰減量是 lr × λ，所以改 lr 或排程時，衰減強度也跟著變。",
    lib="torch.optim.AdamW(params, lr=3e-4, weight_decay=0.01)",
    quiz=dict(q="w₂ 的梯度一直是 0，為什麼它還會變小？", opts=["Adam 的慣性", "瘦身規則直接把權重乘上小於 1 的數，和梯度無關", "程式的誤差"], a=1,
              why="這就是「解耦」：衰減不經過梯度，也不經過 √v，所以沒有梯度的權重一樣會縮小。"),
    code="""
def grad(w1, w2):                       # 損失 = (w1 − 3)²/2，w2 完全沒有用到
    return w1 - 3, 0.0

w1, w2, lr, wd = -1.5, 2.0, 0.3, 0.2    #@1
b1, b2 = 0.8, 0.95
m1 = m2 = v1 = v2 = 0.0                 #@2
for t in range(1, 31):                  #@3
    g1, g2 = grad(w1, w2)               #@4
    w1 = w1 - lr * wd * w1
    w2 = w2 - lr * wd * w2              #@5
    m1, m2 = b1 * m1 + (1 - b1) * g1, b1 * m2 + (1 - b1) * g2
    v1, v2 = b2 * v1 + (1 - b2) * g1 ** 2, b2 * v2 + (1 - b2) * g2 ** 2     #@6
    c1, c2 = 1 - b1 ** t, 1 - b2 ** t
    w1 = w1 - lr * (m1 / c1) / ((v1 / c2) ** 0.5 + 1e-8)
    w2 = w2 - lr * (m2 / c1) / ((v2 / c2) ** 0.5 + 1e-8)    #@7
print("最後的權重：", round(w1, 3), round(w2, 3))
""",
    pseudo=["選起點 w，設定 lr 與衰減係數 λ", "平均值 m ← 0，v ← 0", "重複 t = 1, 2, …：", "    算出損失的梯度 g（不加懲罰項）", "    瘦身：w ← w − lr × λ × w", "    照 Adam 更新 m 和 v", "    w ← w − lr × m̂ / √v̂"],
    cap={1: "橫軸的 w₁ 有用，最好在 3；縱軸的 w₂ 沒用到，放哪裡損失都一樣。", 2: "兩本帳從 0 開始，和 Adam 相同。", 3: "第 {t} 次迭代開始。", 4: "梯度 ({g1:.2f}, {g2:.0f})。w₂ 沒有梯度，Adam 不會動它。",
         5: "先瘦身：兩個權重都縮小 {lr*wd:.0%}，變成 ({w1:.2f}, {w2:.2f})。", 6: "更新 Adam 的兩本帳。", 7: "照 Adam 走一步，到了 ({w1:.2f}, {w2:.2f})，損失 {(w1-3)**2/2:.3f}。"},
    vars=["t", "w1", "w2", "g1", "m1", "v1", ("損失", "(w1-3)**2/2")],
    fold=("'t' in globals() and t > 3", {7}),
    view=lambda ns, M: walker(WP, (3, 0))({**ns, "x": ns["w1"], "y": ns["w2"]}, M), base=WP.base,
)


def lb_extra(ns, pos):
    mem, out, p = ns.get("mem", []), [], np.array(pos)
    if ns["_p"] in (3, 4, 5, 6, 8):
        q = p.copy()
        for i, (s, _) in enumerate(reversed(mem)):
            out.append(P(f"mem{i}", RP.pts([q, q - s]), "gold", 6, "", "", .55))
            q = q - s
    out += [R("mg", 322, 14, 160, 48, "#fff", "line", .92, 8), T("mt", 332, 30, "記憶（只留最近 3 步）", 12, "gold", "start", 1)]
    out += [R(f"mb{i}", 332 + 46 * i, 38, 40, 16, "gold" if i < len(mem) else "#fff", "gold", .75, 4) for i in range(3)]
    if ns["_p"] == 6:
        d = ns["d"] / np.linalg.norm(ns["d"]) * .55
        out += [A("arr", *RP.pt(p), *RP.pt(p + d), "green", 3), T("arrt", RP.X(p[0] + d[0]), RP.Y(p[1] + d[1]) - 9, "方向 d", 12, "green", "middle", 1)]
    return out


LBFGS = dict(
    id="lbfgs", name="L-BFGS", en="Limited-memory BFGS", year="1980",
    plain="BFGS 要存一整張彎曲地圖；L-BFGS 只記最近十幾步，要用時再臨時拼出來。",
    yes=["上萬到上百萬個參數，而且平滑", "邏輯斯迴歸、物理反問題"],
    no=["用小批次資料訓練，梯度有雜訊"],
    ug="記憶裡每一筆是「走了多遠 s」和「坡度變多少 y」。先從新到舊、再從舊到新各掃一遍，就能算出方向，從頭到尾沒有存過大表格。",
    grad="雙迴圈遞迴每步約 4mn 次乘法，記憶體 O(mn)，m 是記住的步數；BFGS 是 O(n²)。強凸時是線性收斂，不像 BFGS 有超線性。起始縮放 γ = sᵀy / yᵀy 很關鍵，少了它通常要多走很多步。",
    phd="凸二次函數配精確線搜尋時，L-BFGS 的迭代點和共軛梯度相同。隨機梯度下 y 會被雜訊污染；多批次 L-BFGS（Berahas 等，2016）改用前後批次的重疊樣本計算 y。",
    pro="記 10 到 20 步就夠。有上下界時用 L-BFGS-B。PyTorch 版本要傳入 closure，並打開 strong_wolfe 線搜尋，否則很容易發散。",
    lib='scipy.optimize.minimize(f, x0, jac=grad, method="L-BFGS-B", options={"maxcor": 10})',
    quiz=dict(q="參數有 100 萬個時，為什麼不用 BFGS？", opts=["BFGS 算不出梯度", "地圖有 100 萬 × 100 萬格，記憶體裝不下", "BFGS 只能用在二次函數"], a=1,
              why="10¹² 個數字大約要 8 TB。L-BFGS 記 10 步，只要 2000 萬個數字，約 160 MB。"),
    code="""
import numpy as np

def f(p):                                    # 彎曲的山谷，最低點在 (1, 1)
    return (1 - p[0])**2 + 10 * (p[1] - p[0]**2)**2

def grad(p):
    return np.array([-2*(1 - p[0]) - 40*p[0]*(p[1] - p[0]**2), 20*(p[1] - p[0]**2)])

x, mem, m = np.array([-1.0, 1.6]), [], 3     #@1
g = grad(x)
for k in range(1, 60):                       #@2
    q, alphas = g, []
    for s, y in reversed(mem):               # 從最新的記憶掃到最舊的
        alphas.append((s @ q) / (s @ y))
        q = q - alphas[-1] * y
    gamma = (s @ y) / (y @ y) if mem else 1.0    #@3
    r = gamma * q                            #@4
    for (s, y), a in zip(mem, reversed(alphas)):     # 再從最舊的掃回最新的
        r = r + (a - (y @ r) / (s @ y)) * s  #@5
    d = -r                                   #@6
    t = 1.0
    while f(x + t*d) > f(x) + 1e-4 * t * (g @ d):
        t = t / 2
    new = x + t * d
    s, y = new - x, grad(new) - g
    x, g = new, g + y                        #@7
    if np.linalg.norm(g) < 1e-5:
        break
    if s @ y > 1e-12:
        mem = (mem + [(s, y)])[-m:]          #@8
print("解：", x.round(4), " 迭代次數：", k)
""",
    pseudo=["選起點 x，記憶是空的", "重複，直到梯度夠小：", "    q ← g；記憶從新到舊掃一遍，逐筆修正 q", "    r ← γ × q（用最近一步估計整體縮放）", "    記憶從舊到新再掃一遍，逐筆修正 r", "    方向 d ← −r", "    線搜尋找步長 t，走一步，算出這一步的 s 和 y", "    把 (s, y) 放進記憶，太舊的丟掉"],
    cap={1: "和 BFGS 同一座彎曲山谷，從 ({x[0]:.1f}, {x[1]:.1f}) 出發。記憶最多放 {m} 步。", 2: "第 {k} 次迭代開始。梯度大小 {np.linalg.norm(g):.3g}。",
         3: lambda n: f"從新到舊掃過 {len(n['mem'])} 筆記憶（黃色線段），把梯度修正成 q。" if n["mem"] else "記憶還是空的，q 就是梯度。", 4: "乘上縮放係數 γ = {gamma:.3g}。",
         5: "從舊到新掃回來，用一筆記憶修正 r，現在是 ({r[0]:.2f}, {r[1]:.2f})。", 6: "得到方向 d（綠色箭頭，只畫方向）。全程沒有存過大表格。", 7: "步長 t = {t:.3g}，走到 ({x[0]:.2f}, {x[1]:.2f})，f = {f(x):.4f}。",
         8: "把這一步存進記憶，現在有 {len(mem)} 筆。滿了就丟掉最舊的。"},
    vars=["k", "x", "g", "d", "t", ("記住幾步", "len(mem)"), ("f(x)", "f(x)")],
    fold=("'k' in globals() and k > 4", {7}),
    view=walker(RP, (1, 1), lb_extra), base=RP.base,
)

bumpy = lambda x, y: x ** 4 / 4 - x * x + .3 * x + 2 * (y - .4 * x * x) ** 2
TP = Plane((-2.4, 2.4), (-.9, 2.1), bumpy, [-1.3, -1.1, -.8, -.4, 0, .7, 1.8, 3.5, 6, 10])


def tr_extra(ns, pos):
    r, p = ns["radius"], np.array(pos)
    kx, ky = TP.X(1) - TP.X(0), TP.Y(0) - TP.Y(1)
    out = [E("ring", *TP.pt(pos), r * kx, r * ky, 0, "gold", "gold")]
    if ns["_p"] in (4, 5):
        q = p + ns["d"]
        out += [A("arr", *TP.pt(p), *TP.pt(q), "green", 3), C("try", *TP.pt(q), 6, "green")]
    return out


TRUST = dict(
    id="trust", name="信賴域法", en="Trust-Region Method", year="1944 起",
    plain="手上有一張附近的地圖，但只相信一小圈。地圖準，圈就放大；不準，圈就縮小。",
    yes=["非凸、彎曲方向有正有負", "非線性最小平方（Levenberg–Marquardt）"],
    no=["每步都要解一個小問題，超大規模時要用近似解"],
    ug="黃圈是「相信地圖的範圍」。每次只在圈裡找地圖上最低的點，再真的去量高度。實際下降和預測差不多，就放大圈；差太多，就縮小圈，甚至不走。",
    grad="子問題的最佳條件是 (H + λI)d = −g、H + λI ⪰ 0、λ(Δ − ‖d‖) = 0，所以 H 不正定也解得出來（Moré–Sorensen，1983）。大規模時用 Steihaug 截斷共軛梯度，只需要 H 乘向量。",
    phd="適當條件下收斂到滿足二階必要條件的點，能離開嚴格鞍點。標準版要讓梯度小於 ε，最壞需要 O(ε⁻²) 次迭代；TRACE（Curtis 等，2017）與三次正則化（ARC）可改進到 O(ε^(−3/2))。",
    pro="看「實際下降 ÷ 預測下降」的比值來調整半徑：大於 0.75 放大，小於 0.25 縮小。曲線擬合直接用 least_squares，它會利用殘差結構，不必自己算 Hessian。",
    lib='scipy.optimize.least_squares(residual, x0, method="trf")',
    quiz=dict(q="實際下降只有預測的 10%，下一步該怎麼做？", opts=["把圈放大，走快一點", "把圈縮小，因為地圖在這個範圍不準", "換一個起點"], a=1,
              why="比值小代表地圖和真實地形差很多。縮小範圍後，地圖會變準，因為曲面在小範圍內看起來都像二次函數。"),
    code="""
import numpy as np

def f(p):                                   # 兩個谷，中間隔著鞍點
    x, y = p
    return x**4 / 4 - x**2 + 0.3 * x + 2 * (y - 0.4 * x**2)**2

def grad(p):
    x, y = p
    e = y - 0.4 * x**2
    return np.array([x**3 - 2 * x + 0.3 - 3.2 * x * e, 4 * e])

def hess(p):
    x, y = p
    return np.array([[3 * x**2 - 2 - 3.2 * y + 3.84 * x**2, -3.2 * x], [-3.2 * x, 4]])

def solve_in_circle(g, H, radius):          # 圈內讓地圖最低的一步
    lam = max(0.0, 1e-6 - np.linalg.eigvalsh(H)[0])     # 先讓 H + λI 正定
    step = lambda s: np.linalg.solve(H + s * np.eye(2), -g)
    if np.linalg.norm(step(lam)) <= radius:
        return step(lam)
    lo, hi = lam, lam + np.linalg.norm(g) / radius + 1
    for _ in range(60):                     # λ 越大，步伐越短：二分搜尋
        lam = (lo + hi) / 2
        if np.linalg.norm(step(lam)) > radius:
            lo = lam
        else:
            hi = lam
    return step(hi)

x, radius = np.array([-0.3, 1.8]), 0.4      #@1
for k in range(1, 30):                      #@2
    g, H = grad(x), hess(x)                 #@3
    if np.linalg.norm(g) < 1e-6:
        break
    d = solve_in_circle(g, H, radius)       #@4
    predict = -(g @ d + d @ H @ d / 2)
    ratio = (f(x) - f(x + d)) / predict     #@5
    if ratio > 0.1:
        x = x + d                           #@6
    if ratio < 0.25:
        radius = radius / 4
    elif ratio > 0.75 and np.linalg.norm(d) > 0.99 * radius:
        radius = radius * 2
    last = ratio                            #@7
print("解：", x.round(4), " f =", round(f(x), 4), " 迭代次數：", k)
""",
    pseudo=["選起點 x 和信賴半徑 Δ", "重複，直到梯度夠小：", "    用梯度 g 和 Hessian H 畫一張附近的地圖", "    在半徑 Δ 的圈內，找地圖上最低的一步 d", "    比值 ρ ← 實際下降 ÷ 預測下降", "    ρ 夠大才真的走過去", "    ρ < 0.25：圈縮小；ρ > 0.75 而且走到圈邊：圈放大"],
    cap={1: "從 ({x[0]:.1f}, {x[1]:.1f}) 出發，黃圈半徑 {radius}。星星是最低的谷，右邊還有一個比較高的谷。", 2: "第 {k} 次迭代開始，半徑 {radius:.3g}。",
         3: lambda n: f"畫地圖。H 的特徵值是 {fmt2(np.linalg.eigvalsh(n['H']))}，" + ("有負的：這裡像馬鞍，牛頓法可能走錯方向。" if np.linalg.eigvalsh(n["H"])[0] < 0 else "都是正的，像一個碗。"),
         4: "圈內地圖最低的地方在綠點，要走 {np.linalg.norm(d):.3g}。", 5: lambda n: f"真的去量：實際下降是預測的 {n['ratio']:.0%}。" if n["ratio"] > 0 else "真的去量：地圖說會變低，結果反而變高！", 6: "可以接受，走到 ({x[0]:.2f}, {x[1]:.2f})，f = {f(x):.4f}。",
         7: lambda n: ("地圖不準，" + ("這一步也不走，" if n["ratio"] <= .1 else "") + f"圈縮小到 {n['radius']:.3g}。") if n["ratio"] < .25 else f"半徑調整後是 {n['radius']:.3g}。"},
    vars=["k", "x", ("半徑", "radius"), "d", ("比值 ρ", "ratio"), ("f(x)", "f(x)")],
    fold=("'k' in globals() and k > 5", {6, 7}),
    view=walker(TP, (-1.485, .85), tr_extra), base=TP.base,
)
fmt2 = lambda v: "、".join(f"{x:.2f}" for x in v)

CA, Cb = np.array([[2.0, 2.0], [2.0, 3.2]]), np.array([1.0, 2.0])
cgf = lambda x, y: .5 * (2 * x * x + 4 * x * y + 3.2 * y * y) - x - 2 * y
CP = Plane((-3.2, 2), (-1.2, 3.2), cgf, [-.6, -.45, -.1, .5, 1.5, 3, 5.5, 9, 14, 20])
_z = [np.array([-2.2, 2.6])]
for _ in range(12):                                  # 對照組：最陡下降（精確線搜尋）
    _r = Cb - CA @ _z[-1]
    _z.append(_z[-1] + (_r @ _r) / (_r @ CA @ _r) * _r)
CP.base = CP.base + [P("", CP.pts(_z), "muted", 1.8, "", "4 4"), T("", 506, 26, "灰虛線：最陡下降，一直轉彎", 12, "muted", "end")]


def cg_extra(ns, pos):
    if "p" not in ns or ns["_p"] not in (3, 4, 5, 9):
        return []
    q = np.array(pos) + ns["p"] / max(np.linalg.norm(ns["p"]), 1e-9) * .8
    return [A("arr", *CP.pt(pos), *CP.pt(q), "green", 3), T("arrt", CP.X(q[0]) + 6, CP.Y(q[1]) - 8, "方向 p", 12, "green", "start", 1)] if np.linalg.norm(ns["p"]) > 1e-8 else []


CG = dict(
    id="cg", name="共軛梯度", en="Conjugate Gradient", year="1952",
    plain="每次選的方向都不會弄壞前面的成果，所以每個方向只要走一次。",
    yes=["超大型稀疏的對稱正定線性方程組", "只能算「矩陣乘向量」時"],
    no=["矩陣不對稱或不正定，要改用 GMRES 或 MINRES"],
    ug="解 Ax = b，等於找一個碗的碗底。最陡下降會一直轉彎；共軛梯度把新方向混入一點舊方向，兩個變數就只要走兩步。",
    grad="方向彼此 A-共軛：pᵢᵀA pⱼ = 0。第 k 步是在 Krylov 子空間裡讓誤差的 A-範數最小，誤差上界 2((√κ−1)/(√κ+1))ᵏ。A 只有 r 種不同的特徵值時，r 步就結束。",
    phd="浮點誤差會讓殘差失去正交性，所以「n 步結束」在實務上不成立；Greenbaum（1989）證明，有限精度的 CG 等同於對一個特徵值聚成小團的較大矩陣做精確 CG。非線性版本有 Fletcher–Reeves、Polak–Ribière。",
    pro="成敗在預處理器（preconditioner）。先試對角線縮放，再試不完全 Cholesky 或代數多重網格。看相對殘差 ‖r‖/‖b‖ 決定何時停，通常遠少於 n 步。",
    lib="scipy.sparse.linalg.cg(A, b, M=preconditioner)",
    quiz=dict(q="100 萬個未知數的稀疏方程組，CG 每一步主要在做什麼？", opts=["求反矩陣", "一次矩陣乘向量，加上幾次內積", "排序"], a=1,
              why="它從頭到尾只需要 A 乘上一個向量。A 大多是 0 時，這一步很便宜，也不必把 A 分解。"),
    code="""
import numpy as np
A = np.array([[2.0, 2.0], [2.0, 3.2]])       # 對稱、正定
b = np.array([1.0, 2.0])

x = np.array([-2.2, 2.6])                   #@1
r = b - A @ x                                #@2
p = r                                        #@3
while np.linalg.norm(r) > 1e-9:              #@4
    alpha = (r @ r) / (p @ A @ p)            #@5
    x = x + alpha * p                        #@6
    new = r - alpha * (A @ p)                #@7
    beta = (new @ new) / (r @ r)             #@8
    p = new + beta * p
    r = new                                  #@9
print("解：", x.round(4), " 檢查 A x =", (A @ x).round(4))
""",
    pseudo=["選起點 x", "殘差 r ← b − A x（還差多少，也就是下坡方向）", "第一個方向 p ← r", "重複，直到殘差夠小：", "    α ← 沿著 p 走到最低點要走多遠", "    x ← x + α × p", "    算出新的殘差", "    β ← 新殘差² ÷ 舊殘差²", "    p ← 新殘差 + β × 舊方向（保證不弄壞前面的成果）"],
    cap={1: "解方程組 A x = b，等於找這個碗的碗底（星星）。從 ({x[0]:.1f}, {x[1]:.1f}) 出發。", 2: "還差 r = ({r[0]:.2f}, {r[1]:.2f})。這也是最陡的下坡方向。", 3: "第一步沒有舊方向可參考，直接用 r（綠色箭頭）。", 4: "殘差大小 {np.linalg.norm(r):.3f}，還不夠小，繼續。",
         5: "沿著 p 走 α = {alpha:.3f} 倍，剛好是這條線上的最低點。", 6: "走到 ({x[0]:.3f}, {x[1]:.3f})。", 7: "新的殘差是 ({fmt(new[0])}, {fmt(new[1])})，和上一個殘差互相垂直。", 8: "要混入多少舊方向？β = {beta:.3f}。",
         9: lambda n: f"新方向 p = ({n['p'][0]:.2f}, {n['p'][1]:.2f})，直接指向碗底，不像灰虛線一直轉彎。" if np.linalg.norm(n["r"]) > 1e-9 else "殘差變成 0：兩個未知數，兩步就解完了。"},
    vars=["x", ("殘差 r", "r"), ("方向 p", "p"), ("α", "alpha"), ("β", "beta"), ("‖b − A x‖", "np.linalg.norm(b - A @ x)")],
    view=walker(CP, tuple(np.linalg.solve(CA, Cb)), cg_extra), base=CP.base,
)

KP = Plane((-.6, 4.4), (-.7, 3.4), lambda x, y: (x - 3) ** 2 + (y - 3) ** 2, [.1, .5, 1.3, 2.5, 4.2, 6.5, 9.5, 13])
KG, Kh = np.array([[0, -1], [1, 1], [1, 0]], float), np.array([0, 4, 1.5])
KP.base = [P("", KP.pts(clip_poly(np.vstack([KG, [-1, 0]]), np.r_[Kh, 9], (-1, 9, -1, 9))), "green", 2, "green", "", .13)] + KP.base


def kkt_view(ns, M):
    x = tuple(map(float, ns["x"])) if "x" in ns else None
    seen = M.setdefault("h", [])
    out = [T("star", *KP.pt((3, 2.9)), "★", 18, "gold")]
    W = ns.get("W", ())
    for i in W:
        a, b = KG[i], Kh[i]
        d = np.array([-a[1], a[0]])
        q = a * b / (a @ a)
        out.append(P(f"w{i}", KP.pts([q - 9 * d, q + 9 * d]), "acc", 2.5, "", "7 5"))
    if x is None or ns["_p"] < 3:
        return out + [C(f"o{i}", *KP.pt(p), 4, "muted") for i, p in enumerate(seen)]
    if ns["_p"] == 3 and x not in seen:
        seen.append(x)
    out += [C(f"o{i}", *KP.pt(p), 4, "muted") for i, p in enumerate(seen)]
    if ns["_p"] in (5, 6):
        pull = -np.array([2 * (x[0] - 3), 2 * (x[1] - 3)]) * .28
        q = np.array(x) + pull
        out += [A("pull", *KP.pt(x), *KP.pt(q), "blue", 3), T("pt", KP.X(q[0]) + 8, KP.Y(q[1]) + 4, "下坡的力", 12, "blue", "start", 1)] if np.hypot(*pull) > .05 else []
        for i, l in zip(W, ns["lam"]):
            q = np.array(x) - float(l) * KG[i] * .28
            out += [A(f"l{i}", *KP.pt(x), *KP.pt(q), "acc", 3), T(f"lt{i}", KP.X(q[0]) - 6, KP.Y(q[1]) + 16, f"牆 {i + 1}：λ = {l:g}", 12, "acc", "end" if q[0] <= x[0] else "start", 1)]
    ok = ns["_p"] >= 5 and ns["inside"] and ns["pushing"]
    return out + [C("now", *KP.pt(x), 8, "green" if ok else "ink")]


KKT = dict(
    id="kkt", name="拉格朗日與 KKT", en="Lagrange Multipliers and KKT", year="1951", lesson="lp-vertex.html",
    plain="把限制變成「罰金」。最好的位置，往下坡的力和牆壁的推力剛好抵銷。",
    yes=["推導最佳解要滿足的條件", "想知道放寬一條限制值多少（影子價格）"],
    no=["它是條件，不是演算法；還要配合別的方法去找解"],
    ug="動畫逐一猜「哪幾面牆真的擋住我」。每次猜完要過兩關：點不能超出範圍，而且牆只能推、不能拉（λ 不能是負的）。兩關都過，就是最佳解。",
    grad="KKT 四條件：梯度平衡 ∇f + Σλᵢ∇gᵢ = 0、原始可行、λ ≥ 0、互補鬆弛 λᵢgᵢ = 0。凸問題中，滿足 KKT 就是全域最佳；反過來要成立，需要 Slater 這類約束規範（constraint qualification）。",
    phd="沒有約束規範時，最佳解可能找不到乘子，只剩較弱的 Fritz John 條件。MFCQ 成立等價於乘子集合非空且有界（Gauvin，1977）；LICQ 則保證乘子唯一。非凸問題連驗證局部最佳都是 NP-hard（Murty–Kabadi，1987）。",
    pro="檢查模型時很好用：乘子不為 0 的限制，才是真正卡住你的限制。整數規劃沒有直接的影子價格，要固定整數變數後重解 LP 才讀得到。",
    lib="constraint.Pi   # Gurobi：讀出線性限制的對偶值",
    quiz=dict(q="某條限制的乘子 λ = 0，代表什麼？", opts=["這條限制寫錯了", "放寬它一點點，也不會讓結果變好", "這條限制最重要"], a=1,
              why="λ 是放寬一單位能賺多少。0 代表它現在沒有擋住你，花錢擴充它沒有用。"),
    code="""
import numpy as np
from itertools import combinations
goal = np.array([3.0, 3.0])                       # 目標：離 (3, 3) 越近越好
A = np.array([[0, -1], [1, 1], [1, 0]], float)    # 三面牆：y ≥ 0、x + y ≤ 4、x ≤ 1.5
b = np.array([0, 4, 1.5])                         #@1

for W in [w for n in range(3) for w in combinations(range(3), n)]:    #@2
    n, Aw = len(W), A[list(W)]
    K = np.block([[2 * np.eye(2), Aw.T], [Aw, np.zeros((n, n))]])
    sol = np.linalg.solve(K, np.r_[2 * goal, b[list(W)]])
    x, lam = sol[:2], sol[2:]                     #@3
    inside = (A @ x <= b + 1e-9).all()            #@4
    pushing = lam.min(initial=0) >= 0             #@5
    if inside and pushing:
        break
best = ((x - goal)**2).sum()                      #@6
print("解：", x, " 貼著的牆：", [i + 1 for i in W], " 乘子 λ：", lam)
""",
    pseudo=["列出目標和限制 g(x) ≤ 0", "猜一組「真的有擋住」的牆 W，其他的當作不存在", "    解平衡方程式：下坡的力 = 牆的推力，得到 x 和 λ", "    檢查一：x 有沒有超出範圍？", "    檢查二：每個 λ 都 ≥ 0 嗎？（牆只能推，不能拉）", "兩關都過：這就是最佳解，λ 就是影子價格"],
    cap={1: "綠色是可行範圍，有三面牆。想盡量靠近星星。", 2: lambda n: "先猜沒有任何牆擋住。" if not n["W"] else "猜：擋住的是牆 " + "、".join(str(i + 1) for i in n["W"]) + "（橘色虛線）。",
         3: "解方程式，得到 x = ({x[0]:.2f}, {x[1]:.2f})。", 4: lambda n: "在範圍內，過第一關。" if n["inside"] else "跑到範圍外面了，這組猜錯。",
         5: lambda n: (f"λ = {fmt3(n['lam'])}，" if len(n["lam"]) else "沒有牆，不用檢查 λ。") + (("有負的：代表牆在「拉」你，放開它會更好。" if not n["pushing"] else "沒有負的。") if len(n["lam"]) else "") + ("兩關都過！" if n["inside"] and n["pushing"] else "換下一組。"),
         6: "藍箭頭（下坡的力）和橘箭頭（牆的推力）剛好抵銷。λ₂ = {lam[0]:g}：牆 2 放寬 0.1，目標值就大約少 {lam[0]*.1:g}。"},
    vars=[("猜的牆 W", "[i + 1 for i in W]"), "x", ("λ", "lam"), ("在範圍內", "inside"), ("λ 都 ≥ 0", "pushing"), ("目標值", "((x - goal)**2).sum()")],
    view=kkt_view, base=KP.base,
)
fmt3 = lambda v: "、".join(f"{x:g}" for x in v)

sqf = lambda x, y: (x - 2.4) ** 2 + 1.5 * (y - .4) ** 2
SQ = Plane((-2.2, 3.4), (-1.6, 2.6), sqf, [.15, .6, 1.5, 3, 5, 8, 12, 17, 24])
_sx = np.linspace(-2.2, 3.4, 71)
SQ.base = SQ.base + [P("", [SQ.pt((x, 1.3 * math.sin(1.4 * x) + .4)) for x in _sx], "green", 3.5), T("", SQ.X(-2.1), SQ.Y(.55), "必須站在綠線上", 12, "green", "start", 1)]


def sqp_extra(ns, pos):
    if ns["_p"] not in (3, 4) or "a" not in ns:
        return []
    p, a, h = np.array(pos), ns["a"], ns["h"]
    q = p - a * h / (a @ a)
    t = np.array([-a[1], a[0]]) / np.hypot(*a)
    out = [P("tan", SQ.pts([q - 9 * t, q + 9 * t]), "gold", 2.5, "", "7 5")]
    if ns["_p"] == 4:
        e = p + ns["d"]
        out += [A("arr", *SQ.pt(p), *SQ.pt(e), "acc", 3)] if np.hypot(*ns["d"]) > .08 else []
        out.append(C("aim", *SQ.pt(e), 6, "gold"))
    return out


SQP = dict(
    id="sqp", name="SQP", en="Sequential Quadratic Programming", year="1963",
    plain="把彎曲的問題，在腳下換成一個簡單的二次規劃，解完走一步，再換一次。",
    yes=["限制是彎曲的（非線性）、平滑、中小規模", "機械手臂與軌跡規劃，可從上一次的解熱啟動"],
    no=["限制有上萬條時，非線性內點法（IPOPT）較好"],
    ug="彎曲的綠線很難處理，就先用切線（黃色虛線）代替；彎曲的目標用一個碗代替。在切線上找碗的最低點，走過去，再畫一次新的切線。",
    grad="只有等式限制時，SQP 就是對 KKT 方程組做牛頓法，在解附近是二次收斂。二次項用拉格朗日函數的 Hessian，不是目標的 Hessian，因為限制的彎曲也要算進去；實務常用阻尼 BFGS 近似。",
    phd="用 ℓ₁ 罰函數決定步長時，可能拒絕很好的步伐（Maratos 效應），要靠二階修正或 filter 方法（Fletcher–Leyffer，2002）處理。子問題不可行時需要彈性模式，SNOPT 就是這樣做。",
    pro="起點可以不滿足限制。函數值與限制的尺度要接近，否則容易失敗。重複求解時，把上一次的解和乘子一起帶入，常常幾步就好。",
    lib='scipy.optimize.minimize(f, x0, method="SLSQP", constraints=cons)',
    quiz=dict(q="為什麼走了一步之後，點不會剛好在綠線上？", opts=["計算有誤差", "它是沿著切線走，綠線卻是彎的", "起點選錯了"], a=1,
              why="切線只在附近像綠線。越靠近答案，步伐越小，切線和綠線就越貼近，最後就會站在線上。"),
    code="""
import numpy as np

def f(p):                                         # 離 (2.4, 0.4) 越近越好
    return (p[0] - 2.4)**2 + 1.5 * (p[1] - 0.4)**2

def c(p):                                         # 必須等於 0：站在彎曲的線上
    return p[1] - 1.3 * np.sin(1.4 * p[0]) - 0.4

def merit(p):                                     # 目標 + 違反限制的罰分
    return f(p) + 6 * abs(c(p))

x, lam = np.array([-0.8, 2.0]), 0.0               #@1
for k in range(1, 30):                            #@2
    g = np.array([2 * (x[0] - 2.4), 3 * (x[1] - 0.4)])
    a = np.array([-1.82 * np.cos(1.4 * x[0]), 1.0])    # 限制的梯度
    h = c(x)                                      #@3
    H = np.diag([max(0.5, 2 + lam * 2.548 * np.sin(1.4 * x[0])), 3])
    K = np.block([[H, a[:, None]], [a, 0]])
    sol = np.linalg.solve(K, [*-g, -h])
    d, lam = sol[:2], sol[2]                      #@4
    if np.linalg.norm(d) < 1e-8:
        break
    t = 1.0
    while merit(x + t * d) > merit(x) and t > 1e-4:
        t = t / 2
    x = x + t * d                                 #@5
print("解：", x.round(4), " 限制誤差：", abs(c(x)).round(8), " 迭代次數：", k)
""",
    pseudo=["選起點 x（可以不滿足限制），乘子 λ ← 0", "重複，直到步伐夠小：", "    算目標的坡度 g；把彎曲的限制換成切線", "    解小型二次規劃：在切線上找最低點，得到 d 和 λ", "    步長 t 減半，直到「目標 + 違規罰分」有下降；x ← x + t × d"],
    cap={1: "從 ({x[0]:.1f}, {x[1]:.1f}) 出發，還沒站在綠線上。星星是目標想去的地方。", 2: "第 {k} 次迭代開始。", 3: "離綠線還差 {h:.3g}。用切線（黃色虛線）代替彎曲的線。", 4: "在切線上找到最低點（黃點），乘子 λ = {lam:.2f}。",
         5: "步長 t = {t:g}，走到 ({x[0]:.3f}, {x[1]:.3f})，目標值 {f(x):.4f}，離綠線 {abs(c(x)):.2g}。"},
    vars=["k", "x", "d", ("λ", "lam"), "t", ("目標值", "f(x)"), ("限制誤差", "abs(c(x))")],
    fold=("'k' in globals() and k > 5", {5}),
    view=walker(SQ, (2.4, .4), sqp_extra), base=SQ.base,
)

NODES = [GD, MOM, ADAGRAD, RMSPROP, ADAM, ADAMW, NEWTON, BFGS, LBFGS, TRUST, CG, KKT, INTERIOR, SQP, ADMM]
