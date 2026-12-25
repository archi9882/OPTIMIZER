"""主幹一：用導數資訊（梯度類）。"""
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

NODES = [GD, MOM, ADAM, NEWTON, BFGS, INTERIOR, ADMM]
