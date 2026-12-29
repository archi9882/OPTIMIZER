"""主幹三：無梯度（黑箱）。樹冠：混合與現代方法。"""
import math

import numpy as np

from .viz import A, C, E, P, Plane, R, T

rosen = lambda x, y: (1 - x) ** 2 + 10 * (y - x * x) ** 2
RP = Plane((-1.8, 1.8), (-.7, 2.3), rosen, [.15, .6, 1.5, 3, 5.5, 10, 18, 32, 55])


def nm_view(ns, M):
    S = sorted(ns["S"], key=lambda q: q[0]) if ns["_p"] > 2 else ns["S"]
    out = [T("star", *RP.pt((1, .95)), "★", 18, "gold")]
    trail = M.setdefault("h", [])
    pts = [q[1] for q in ns["S"]]
    if ns["_p"] == 2:
        trail.append([tuple(map(float, q)) for q in pts])
    out += [P(f"g{i}", RP.pts(t), "muted", 1, "muted", "", .1) for i, t in enumerate(trail[:-1])]
    out.append(P("tri", RP.pts(pts), "acc", 2.5, "acc", "", .22))
    if ns["_p"] == 4:
        out += [P("ln", RP.pts([S[2][1], ns["r"]]), "green", 2, "", "5 4"), C("r", *RP.pt(ns["r"]), 7, "green")]
    for i, (_, q) in enumerate(S):
        out.append(C(f"v{i}", *RP.pt(q), 7, ["green", "gold", "ink"][i] if ns["_p"] > 1 else "acc"))
    return out


NM = dict(
    id="nm", name="Nelder–Mead", en="Downhill Simplex", year="1965", lesson="dfo-chooser.html",
    plain="三個人圍成三角形找谷底。站最高的人往對面翻過去；翻過去更低就再跨遠一點，沒用就往中間縮。",
    yes=["參數少於 5 個", "目標平滑、沒雜訊，但拿不到梯度", "想用幾行程式快速試一下"],
    no=["參數一多，三角形會變扁、卡住", "有雜訊時名次會排錯"],
    ug="每次只看三個點誰最高（黑點）。把它換掉，三角形就會一路翻滾、伸縮，往谷底移動。",
    grad="標準係數：反射 1、擴張 2、收縮 ½、縮小 ½。收斂沒有保證：McKinnon（1998）給出嚴格凸的二維函數，方法卻停在不是最低的點。",
    phd="Lagarias 等（1998）證明一維嚴格凸時會收斂，二維只有部分結果。要有保證，可改用網格自適應直接搜尋（MADS）或模型式信賴域。",
    pro="跑完後從結果重新建一個大三角形再跑一次，常能脫困。各參數先縮放到相近大小，xatol 與 fatol 依實際需要設。",
    lib='scipy.optimize.minimize(f, x0, method="Nelder-Mead", options={"xatol": 1e-4})',
    quiz=dict(q="Nelder–Mead 用到了目標值的哪個資訊？", opts=["坡度", "三個點誰高誰低", "二階導數"], a=1, why="它只比較高低來決定怎麼翻，不需要坡度，所以能用在黑盒子上。"),
    code='''
import numpy as np

def f(p):
    return (1 - p[0])**2 + 10 * (p[1] - p[0]**2)**2

pts = [np.array(p) for p in [(-1.4, 1.9), (-1.6, 1.2), (-1.0, 1.6)]]
S = [(f(p), p) for p in pts]                 #@1
for k in range(1, 46):
    S.sort(key=lambda q: q[0])               #@2
    if S[2][0] - S[0][0] < 1e-5:
        break
    worst = S[2][1]
    mid = (S[0][1] + S[1][1]) / 2            #@3
    r = mid + (mid - worst)                  #@4
    if f(r) < S[0][0]:                       # 比最好的還好：再跨遠一點
        e = mid + 2 * (mid - worst)
        S[2] = min((f(e), e), (f(r), r), key=lambda q: q[0])    #@5
    elif f(r) < S[1][0]:                     # 普通好：就翻過去
        S[2] = (f(r), r)                     #@6
    else:                                    # 沒變好：往中間縮
        near = r if f(r) < S[2][0] else worst
        c = (mid + near) / 2
        if f(c) < min(f(r), S[2][0]):
            S[2] = (f(c), c)                 #@7
        else:                                # 還是不行：整個往最好的點縮
            S = [S[0]] + [(f(q), q) for q in ((S[0][1] + p) / 2 for _, p in S[1:])]  #@7
print("最好的點：", S[0][1].round(3), " f =", round(S[0][0], 5))
''',
    pseudo=["放三個點，圍成三角形", "重複：依高低排好（最好、次差、最差）", "    算「最好」和「次差」的中點", "    反射：把最差的點翻到對面", "    翻過去比最好的還好：擴張，再跨遠一點", "    翻過去還可以：就用它換掉最差的點", "    翻過去沒變好：往中間收縮"],
    cap={1: "三個點圍成一個三角形。", 2: "第 {k} 輪：綠點最好、黃點次差、黑點最差。最好的 f = {S[0][0]:.4f}。", 3: "先找出綠點和黃點的中點。", 4: "把黑點翻到對面，得到綠色的新點，f = {f(r):.3f}。",
         5: "大成功！再往前跨遠一點看看，三角形拉長。", 6: "有進步，用新點換掉最差的點。", 7: "翻過去沒有變好，三角形往內縮小。"},
    vars=["k", ("最好 f", "S[0][0]"), ("最好的點", "S[0][1]"), ("最差 f", "S[2][0]"), ("f(r)", "f(r)")],
    fold=("'k' in globals() and k > 4", {2}),
    view=nm_view, base=RP.base,
)

bowl = lambda x, y: (x - 1.3) ** 2 + 1.5 * (y + .8) ** 2 + .8 * (x - 1.3) * (y + .8)
HP = Plane((-4, 4), (-3, 3), bowl, [.2, .8, 2, 4, 7, 11, 17, 25, 36])


def pat_view(ns, M):
    x, s = np.array(ns["x"], float), float(ns["step"])
    h = M.setdefault("h", [])
    if not h or h[-1] != tuple(x):
        h.append(tuple(x))
    out = [T("star", *HP.pt((1.3, -.9)), "★", 18, "gold")]
    if len(h) > 1:
        out.append(P("path", HP.pts(h), "acc", 2.5))
    for i, d in enumerate([(1, 0), (0, 1), (-1, 0), (0, -1)]):
        q = x + s * np.array(d)
        out += [P(f"a{i}", HP.pts([x, q]), "blue", 1.5), C(f"b{i}", *HP.pt(q), 5, "blue")]
    if ns["_p"] in (3, 4) and "trial" in ns:
        out.append(C("tr", *HP.pt(ns["trial"]), 8, "gold" if not (ns["_p"] == 3 and not ns["_in"]) else "muted"))
    return out + [C("now", *HP.pt(x), 7, "ink")]


PATTERN = dict(
    id="pattern", name="模式搜尋", en="Pattern / Compass Search", year="1961",
    plain="摸黑找路：東南西北各伸手探一下，哪邊低就往哪邊走；四邊都不低，就把手縮短一半再探。",
    yes=["目標是黑盒子，參數不多", "想要簡單又有收斂保證的方法", "多台電腦可同時探不同方向"],
    no=["斜斜的窄山谷會走成鋸齒", "參數多時，每輪要探 2n 次，太慢"],
    ug="步伐一開始很大，先抓大方向；找不到更低的就減半，最後步伐很小時就停。",
    grad="平滑函數的收斂理由：只要探測方向能「正向張成」整個空間，至少有一個方向是下坡（與 −g 的夾角夠小），步伐夠小時就會成功。",
    phd="Torczon（1997）證明廣義模式搜尋全域收斂到駐點；Audet–Dennis（2006）的 MADS 讓方向越來越密，連不平滑的函數也有保證。最壞複雜度是 O(n²ε⁻²) 次評估。",
    pro="變數單位差很多時，每個方向給自己的步伐。NOMAD 是成熟的 MADS 軟體，支援黑箱限制，適合一次要跑好幾分鐘的模擬。",
    lib="import PyNomad; PyNomad.optimize(bb, x0, lb, ub, params)",
    quiz=dict(q="四個方向都沒有更低時，為什麼要縮短步伐？", opts=["為了省時間", "可能是步伐太大，跨過了谷底", "因為已經找到答案"], a=1, why="站在谷底附近時，大步會跨到對面山坡。縮小步伐才能看清楚附近。"),
    code='''
def f(x, y):
    return (x - 1.3)**2 + 1.5 * (y + 0.8)**2 + 0.8 * (x - 1.3) * (y + 0.8)

x, step = (-3.0, 2.0), 1.6                       #@1
while step > 0.05:                               #@2
    for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
        trial = (x[0] + step*dx, x[1] + step*dy)
        if f(*trial) < f(*x):                    #@3
            x = trial                            #@4
            break
    else:                                        # 四個方向都沒有更低
        step = step / 2                          #@5
print("最好的點：", x, " f =", round(f(*x), 4))
''',
    pseudo=["選起點 x 和步伐 step", "重複，直到步伐夠小：", "    依序探四個方向：比較低嗎？", "        是：馬上移過去", "    四個方向都不低：步伐減半"],
    cap={1: "從 (-3, 2) 開始，步伐 1.6。藍點是要探的四個位置。", 2: "開始新的一輪，步伐 {step:g}。", 3: lambda n: f"探 ({n['trial'][0]:.2f}, {n['trial'][1]:.2f})，" + ("比較低！" if n["_in"] else "沒有比較低。"), 4: "移到 ({x[0]:.2f}, {x[1]:.2f})，f = {f(*x):.3f}。", 5: "四邊都沒有更低。步伐減半，變成 {step:g}。"},
    vars=["x", "step", "trial", ("f(x)", "f(*x)"), ("f(trial)", "f(*trial)")],
    fold=("step < 1.6 or len(M.get('h', [])) > 3", {4, 5}),
    view=pat_view, base=HP.base,
)

bof = lambda x: np.sin(3 * x) + .3 * (x - 1.2) ** 2
BP = Plane((0, 4), (-1.6, 3.4), xl="x（要調的旋鈕）", yl="f(x)", B=100)
_gx = np.linspace(0, 4, 81)
BP.base = [P("", [(BP.X(x), BP.Y(bof(x))) for x in _gx], "muted", 1.5, "", "4 4")] + BP.base + [T("", BP.L + 6, 346, "值得試的程度 EI", 12, "green", "start")]


def bo_view(ns, M):
    out = []
    if "mu" in ns and len(ns["mu"]):
        g, mu, sd = ns["grid"], ns["mu"], ns["sd"]
        i = np.arange(0, len(g), 4)
        band = [(BP.X(g[k]), BP.Y(mu[k] + 2 * sd[k])) for k in i] + [(BP.X(g[k]), BP.Y(mu[k] - 2 * sd[k])) for k in i[::-1]]
        out += [P("band", band, "", 0, "blue", "", .18), P("mu", [(BP.X(g[k]), BP.Y(mu[k])) for k in i], "blue", 2.5)]
        if "ei" in ns and ns["_p"] != 3:
            e = ns["ei"] / max(ns["ei"].max(), 1e-12)
            out.append(P("ei", [(BP.X(g[0]), 388)] + [(BP.X(g[k]), 388 - 34 * e[k]) for k in i] + [(BP.X(g[-1]), 388)], "green", 1.5, "green", "", .3))
            if ns["_p"] == 5:
                out.append(P("nx", [(BP.X(ns["new"]), 20), (BP.X(ns["new"]), 388)], "green", 1.5, "", "5 4"))
    b = int(np.argmin(ns["Y"]))
    return out + [C(f"o{k}", BP.X(x), BP.Y(y), 8 if k == b else 6, "acc" if k == b else "ink") for k, (x, y) in enumerate(zip(ns["X"], ns["Y"]))]


BO = dict(
    id="bo", name="貝氏最佳化", en="Bayesian Optimization (GP + EI)", year="1975／1998", lesson="dfo-chooser.html",
    plain="老師傅試菜：每試一次就更新心裡的地圖，下一次挑「看起來會好」或「完全沒把握」的地方試。",
    yes=["試一次很貴（幾小時、幾千元）", "總共只能試幾十到幾百次", "旋鈕少於 20 個左右"],
    no=["試一次只要 0.1 秒時，自己的計算反而更慢", "旋鈕上百個，地圖幾乎空白"],
    ug="藍線是目前猜的地形，淺藍帶是「沒把握的範圍」，試過的地方帶子就會縮起來。綠色越高，代表越值得試。",
    grad="代理模型是高斯過程，期望改善 EI = (y* − μ)Φ(z) + σφ(z)，z = (y* − μ)/σ：第一項是利用，第二項是探索。每步要分解 n×n 矩陣，O(n³)。",
    phd="GP-UCB 有次線性的遺憾上界，速率由最大資訊增益決定（Srinivas 等，2010）。高維可用 TuRBO、SAASBO；EI 的數值消失問題可用 LogEI 改善（Ament 等，2023）。",
    pro="前 5 到 10 點先用 Sobol 均勻撒。有雜訊就讓模型估雜訊，並重複量測最好的點。一定要和隨機搜尋比，贏不了表示設定有問題。",
    lib="import optuna; optuna.create_study(sampler=optuna.samplers.GPSampler()).optimize(objective, 40)",
    quiz=dict(q="淺藍帶很寬的地方，代表什麼？", opts=["那裡的值很高", "那裡還沒試過，沒把握", "那裡有雜訊"], a=1, why="附近沒有試過的點，模型就不確定。這種地方可能藏著更好的答案，所以有時值得去看一眼。"),
    code='''
import numpy as np
from scipy.stats import norm

def f(x):                                    # 假裝每算一次都很貴
    return np.sin(3 * x) + 0.3 * (x - 1.2)**2

def kern(a, b):                              # 兩點越近，高度越相似
    return 2 * np.exp(-(a[:, None] - b)**2 / (2 * 0.45**2))

X = np.array([0.4, 2.4])
Y = f(X)                                     #@1
grid = np.linspace(0, 4, 201)
for k in range(1, 8):                        #@2
    K = kern(X, X) + 1e-6 * np.eye(len(X))
    Ks = kern(grid, X)
    mu = Y.mean() + Ks @ np.linalg.solve(K, Y - Y.mean())
    var = 2 - np.sum(Ks * np.linalg.solve(K, Ks.T).T, axis=1)
    sd = np.sqrt(np.maximum(var, 1e-10))     #@3
    z = (Y.min() - mu) / sd
    ei = (Y.min() - mu) * norm.cdf(z) + sd * norm.pdf(z)    #@4
    new = grid[ei.argmax()]                  #@5
    X = np.append(X, new)
    Y = np.append(Y, f(new))                 #@6
print("最好的 x：", X[Y.argmin()].round(3), " f =", Y.min().round(3))
''',
    pseudo=["先試幾個點", "重複，直到次數用完：", "    用高斯過程猜出地形 μ 和不確定度 σ", "    每個位置算「期望能改善多少」EI", "    挑 EI 最高的位置", "    真的去試一次，把結果加進資料"],
    cap={1: "灰色虛線是真正的地形，演算法看不到。先試兩個點。", 2: "第 {k} 次嘗試開始，手上有 {len(X)} 筆資料。", 3: "更新地圖：藍線是猜的地形，淺藍帶是沒把握的範圍。", 4: "綠色曲線：每個位置「期望能改善多少」。", 5: "綠色最高的地方是 x = {new:.2f}，下一次就試這裡。", 6: "試了，得到 f = {Y[-1]:.3f}。目前最好是 {Y.min():.3f}（橘點）。"},
    vars=["k", ("已試次數", "len(X)"), "new", ("這次 f", "Y[-1]"), ("目前最好", "Y.min()")],
    fold=("'k' in globals() and k > 3", {4, 6}),
    view=bo_view, base=BP.base,
)

GN = ["9", "7", "8", "6", "5", "4", "3", "5", "2", "6"]


def ga_view(ns, M):
    pop = ns["pop"]
    fit = ns["fitness"]
    out = [T("h", 170, 24, "每一列是一個方案，深色 = 拿這件物品", 13, "muted"), T("h2", 440, 24, "總價值", 13, "muted")]
    par = ns.get("pa"), ns.get("pb")
    kids = ns.get("kids", []) if ns["_p"] in (3, 4, 5) else []
    rows = [(g, "p") for g in pop]
    for i, (g, kind) in enumerate(rows):
        y = 38 + i * 29
        mark = kind == "p" and ns["_p"] in (3, 4) and any(g is q for q in par)
        for j, b in enumerate(g):
            out.append(R(f"g{i}_{j}", 24 + j * 30, y, 26, 22, ("acc" if mark else "blue") if b else "#fff", "line", 1, 4))
        v = fit(g)
        out += [R(f"b{i}", 345, y + 3, max(v, 0) * 3.4, 16, "green", "", .85, 3), T(f"t{i}", 351 + max(v, 0) * 3.4, y + 16, v if v else "超重", 12, "ink", "start")]
    if ns["_p"] in (4, 5) and kids or ns["_p"] == 4:
        g = ns.get("kid")
        y = 300
        if ns["_p"] == 4 and g is not None:
            out.append(T("kt", 24, y + 14, "新的孩子：左段來自一位家長，右段來自另一位", 13, "acc", "start"))
            cut = ns["cut"]
            for j, b in enumerate(g):
                fromA = j < cut
                same = b == (ns["pa"] if fromA else ns["pb"])[j]
                out.append(R(f"k{j}", 24 + j * 30, y + 24, 26, 22, ("blue" if fromA else "purple") if b else "#fff", "line" if same else "acc", 1, 4))
            out.append(P("cut", [(24 + cut * 30 - 2, y + 18), (24 + cut * 30 - 2, y + 52)], "acc", 2.5))
            out.append(T("kv", 351, y + 40, f"總價值 {fit(g) or '超重'}", 13, "ink", "start"))
    return out


GA = dict(
    id="ga", name="遺傳演算法", en="Genetic Algorithm", year="1975",
    plain="養一群方案：好的方案有比較多機會生小孩，小孩混合爸媽的特徵，偶爾突變一下。一代一代越來越好。",
    yes=["方案能寫成一串 0/1 或順序", "目標是黑盒子，但算一次很便宜", "找到不錯的解就好"],
    no=["沒有最佳保證：下面的例子最好能到 32，它停在 29", "能寫成 MILP 或 CP-SAT 時，先用 solver", "連續變數用 CMA-ES 或 DE 通常更好"],
    ug="每一列是一種拿法。兩個方案各抽比賽選出家長，切一刀交換後半段，再隨機翻轉一兩格，就是新的孩子。",
    grad="錦標賽選擇的壓力由參賽人數決定。菁英保留讓最好的解不會變差；要保證機率 1 收斂到最佳解，還需要突變能到達任何一點（Rudolph，1994）。",
    phd="早期的「模式定理」解釋力有限。近代理論用執行時間分析：在 Jump 函數上，交配能嚴格降低期望時間。編碼與交配若不保留有用結構，效果和隨機搜尋差不多。",
    pro="把限制做進編碼或修復步驟，比單純扣分有效。加上局部搜尋（memetic）幾乎總是划算。固定亂數種子，跑 10 次以上看分布，不要只報最好的一次。",
    lib="from deap import algorithms, base, tools",
    quiz=dict(q="突變率設成 0 會怎樣？", opts=["收斂更準", "某一格全族群都一樣時，就永遠變不回來", "沒有影響"], a=1, why="交配只能重組現有的東西。大家都沒有的特徵，只能靠突變創造。"),
    code='''
import random
random.seed(5)
value  = [9, 7, 8, 6, 5, 4, 3, 5, 2, 6]
weight = [6, 5, 6, 4, 4, 3, 2, 5, 1, 5]            # 背包限重 22

def fitness(g):                                    # 超重算 0 分
    w = sum(b * x for b, x in zip(g, weight))
    return sum(b * x for b, x in zip(g, value)) if w <= 22 else 0

def pick(pop):                                     # 抽兩個，好的當家長
    return max(random.sample(pop, 2), key=fitness)

pop = [[int(random.random() < 0.4) for _ in value] for _ in range(8)]      #@1
for gen in range(1, 13):                           #@2
    kids = [max(pop, key=fitness)]                 # 最好的直接保留
    while len(kids) < len(pop):
        pa, pb = pick(pop), pick(pop)              #@3
        cut = random.randrange(1, len(value))
        kid = pa[:cut] + pb[cut:]
        kid = [1 - b if random.random() < 0.08 else b for b in kid]        #@4
        kids.append(kid)
    pop = sorted(kids, key=fitness, reverse=True)  #@5
print("最好的方案：", pop[0], " 總價值：", fitness(pop[0]))
''',
    pseudo=["隨機產生一群方案", "重複每一代（最好的一個直接保留）：", "    選擇：各抽兩個比賽，贏的當家長", "    交配：切一刀接起來；突變：偶爾翻轉一格", "    孩子們取代整個族群"],
    cap={1: "隨機產生 8 個方案。超過限重的算 0 分。", 2: "第 {gen} 代開始。", 3: "抽籤比賽，選出兩位家長（橘色）。", 4: "切在第 {cut} 格，左右接起來，再加一點突變。橘框的格子就是突變。", 5: "第 {gen} 代完成，最好的總價值 {fitness(pop[0])}。"},
    vars=[("第幾代", "gen"), ("孩子數", "len(kids)"), ("最好", "max(map(fitness, pop))"), ("平均", "sum(map(fitness, pop)) / len(pop)")],
    fold=("'gen' in globals() and (gen > 1 or ('kids' in globals() and len(kids) > 3))", {5}),
    view=ga_view, base=[],
)

ras = lambda x, y: 10 + x * x + y * y - 5 * np.cos(2 * np.pi * x / 1.6) - 5 * np.cos(2 * np.pi * y / 1.6)
GP = Plane((-4, 4), (-3.2, 3.2), ras, [2, 5, 8, 11, 14, 18, 22, 27])


def swarm(ns, M, X, best, extra=()):
    return [T("star", *GP.pt((0, -.1)), "★", 18, "gold")] + list(extra) + [C(f"p{i}", *GP.pt(p), 8 if i == best else 6, "acc" if i == best else "ink") for i, p in enumerate(X)]


def de_view(ns, M):
    X, F = ns["X"], ns["F"]
    ex = []
    if ns["_p"] in (3, 4, 5) and "a" in ns:
        a, b, c, v, u, i = ns["a"], ns["b"], ns["c"], ns.get("v"), ns.get("u"), ns["i"]
        if ns["_p"] <= 4:
            ex += [A("bc", *GP.pt(X[c]), *GP.pt(X[b]), "blue", 2.5), A("av", *GP.pt(X[a]), *GP.pt(v), "green", 2.5), C("v", *GP.pt(v), 6, "green"), T("vt", GP.pt(v)[0], GP.pt(v)[1] - 11, "v", 13, "green", "middle", 1)]
        if ns["_p"] == 4:
            ex += [C("u", *GP.pt(u), 8, "gold"), T("ut", GP.pt(u)[0] + 13, GP.pt(u)[1] + 5, "u", 14, "gold", "start", 1)]
        ex.append(E("ring", *GP.pt(X[i]), 13, 13, 0, "acc", ""))
    return swarm(ns, M, X, int(np.argmin(F)), ex)


DE = dict(
    id="de", name="差分進化", en="Differential Evolution", year="1995",
    plain="看隊友之間差多遠，就跨多大步。大家散得開時跨大步，聚在一起時自動變小步。",
    yes=["連續變數的黑盒子，幾到幾十個", "地形坑坑洞洞、有很多小山谷", "不想調太多參數"],
    no=["評估很貴時，次數不夠用", "離散或排序問題要另外設計"],
    ug="隨便挑三個隊友 a、b、c，走到 a + F × (b − c) 這個新位置試試。比原來好就搬過去，不好就留在原地。",
    grad="b − c 的分布會自動貼合族群的形狀與大小，所以步伐自動調整，不需要外部排程。F 控制步伐、CR 控制一次改幾個變數。變數互相牽動時，CR 要高。",
    phd="DE/rand/1/bin 沒有一般性的全域收斂保證，族群可能停滯。自適應版本（JADE、SHADE、L-SHADE）用成功的參數更新 F 與 CR，長年在 CEC 競賽名列前茅。",
    pro="族群取 5 到 10 倍的維度，F = 0.5 到 0.8、CR = 0.9 起步。SciPy 的版本支援 workers=-1 平行計算，最後用 L-BFGS-B 收尾（polish=True）。",
    lib="scipy.optimize.differential_evolution(f, bounds, workers=-1, updating='deferred')",
    quiz=dict(q="大家快要聚在同一點時，步伐會怎樣？", opts=["自動變小", "維持不變", "變得更大"], a=0, why="步伐來自兩個隊友的差 b − c。大家靠得近，差就小，步伐自然變小。"),
    code='''
import numpy as np
rng = np.random.default_rng(3)

def f(p):                                       # 坑坑洞洞的地形，最低點在 (0, 0)
    return 10 + p @ p - 5 * np.cos(2 * np.pi * p / 1.6).sum()

X = rng.uniform([-4, -3], [4, 3], (12, 2))
F = np.array([f(p) for p in X])                 #@1
for gen in range(1, 26):                        #@2
    for i in range(len(X)):
        a, b, c = rng.choice([j for j in range(len(X)) if j != i], 3, replace=False)
        v = X[a] + 0.6 * (X[b] - X[c])          #@3
        mask = rng.random(2) < 0.9
        mask[rng.integers(2)] = True
        u = np.where(mask, v, X[i])             #@4
        if f(u) <= F[i]:
            X[i], F[i] = u, f(u)                #@5
    best = F.min()                              #@6
print("最好的點：", X[F.argmin()].round(3), " f =", round(F.min(), 4))
''',
    pseudo=["隨機撒一群點，算好每個點的高度", "重複每一代，輪流處理每個點 i：", "    挑三個隊友 a、b、c，v ← a + F × (b − c)", "    把 v 和 i 的座標混合成 u", "    u 比較好就取代 i", "    這一代結束"],
    cap={1: "撒 12 個點。這個地形有很多小坑，最低點在星星。", 2: "第 {gen} 代開始。橘點是目前最好的。", 3: "輪到橘圈的點。藍箭頭是 b − c，綠箭頭把它乘 0.6，接在 a 後面。", 4: "混合座標後得到黃點 u，高度 {f(u):.2f}；原本是 {F[i]:.2f}。", 5: "比較好，搬過去！", 6: "第 {gen} 代結束，最好的高度 {best:.4f}。"},
    vars=[("第幾代", "gen"), ("第幾個 i", "i"), ("f(u)", "f(u)"), ("F[i]", "F[i]"), ("最好", "F.min()")],
    fold=("'gen' in globals() and (gen > 1 or ('i' in globals() and i > 3))", {6}),
    view=de_view, base=GP.base,
)


def cma_view(ns, M):
    Cc, s, m = ns["C"], ns["sigma"], ns["m"]
    w, V = np.linalg.eigh(Cc)
    kx, ky = GP2.X(1) - GP2.X(0), GP2.Y(0) - GP2.Y(1)
    rot = -math.degrees(math.atan2(V[1, 1] * ky, V[0, 1] * kx))
    out = [T("star", *GP2.pt((1, .95)), "★", 18, "gold"),
           E("el", *GP2.pt(m), 1.6 * s * math.sqrt(w[1]) * kx, 1.6 * s * math.sqrt(w[0]) * kx, rot)]
    if ns["_p"] in (3, 4) and "X" in ns:
        good = {tuple(p) for p in ns["X"][ns["order"][:4]]} if ns["_p"] == 4 else set()
        out += [C(f"p{i}", *GP2.pt(p), 6, "green" if tuple(p) in good else "ink") for i, p in enumerate(ns["X"])]
    return out + [C("m", *GP2.pt(m), 7, "acc")]


GP2 = Plane((-1.9, 1.9), (-.7, 2.1), rosen, [.15, .6, 1.5, 3, 5.5, 10, 18, 32, 55])
CMA = dict(
    id="cmaes", name="CMA-ES", en="Covariance Matrix Adaptation ES", year="1996", lesson="dfo-chooser.html",
    plain="派一群人散開去找，下一輪整群往表現好的人那邊移，隊形也順著山谷的方向拉長。",
    yes=["連續變數、5 到 100 個左右", "地形有雜訊、會跳，或山谷彎彎曲曲", "可以評估幾千次以上"],
    no=["有梯度時不要用", "平滑沒雜訊又低維時，信賴域法更省次數"],
    ug="橘色橢圓是「撒點的範圍」。每輪撒 8 個點，只看最好的 4 個（綠色），橢圓就往那邊移動、轉向、變形。",
    grad="族群從 N(m, σ²C) 抽樣。C 用 rank-1 與 rank-μ 更新學習地形的彎曲，作用類似 Hessian 的反矩陣；σ 由累積路徑長度（CSA）控制。只用名次，所以對目標做單調變換結果不變。",
    phd="可以看成在高斯分布族上做自然梯度（IGO 架構）。二次函數上觀察到線性收斂，但完整證明仍不多。高維用 sep-CMA 或 LM-CMA，把 O(n²) 記憶體降到 O(n)。",
    pro="σ₀ 設成搜尋範圍的 1/4 左右，其他參數不用動。地形有很多坑時用 BIPOP 重啟；有雜訊就把 popsize 加大。整數變數可用 cma 套件的 integer_variables。",
    lib="import cma; cma.fmin2(f, x0, sigma0=0.5)",
    quiz=dict(q="橢圓為什麼會變成斜斜的長條形？", opts=["隨機造成的", "好的點沿著山谷排列，橢圓學到了這個方向", "為了省計算"], a=1, why="C 記住「成功的方向」。山谷是斜長的，好點就沿著山谷分布，下次就多往那個方向撒。"),
    code='''
import numpy as np
rng = np.random.default_rng(5)

def f(p):
    return (1 - p[0])**2 + 10 * (p[1] - p[0]**2)**2

n, lam, mu = 2, 8, 4
w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
w /= w.sum()
mueff = 1 / (w**2).sum()
cs, cc = (mueff + 2) / (n + mueff + 5), 4 / (n + 4)
c1 = 2 / ((n + 1.3)**2 + mueff)
cmu = min(1 - c1, 2 * (mueff - 2 + 1/mueff) / ((n + 2)**2 + mueff))
chi = np.sqrt(n) * (1 - 1/(4*n) + 1/(21*n*n))          # 隨機向量的平均長度

m, sigma, C = np.array([-1.2, 1.4]), 0.35, np.eye(2)   #@1
ps = pc = np.zeros(2)
for k in range(1, 46):                                 #@2
    D, B = np.linalg.eigh(C)
    Z = rng.standard_normal((lam, n))
    X = m + sigma * (Z * np.sqrt(D)) @ B.T             #@3
    order = np.argsort([f(p) for p in X])              #@4
    y = (X[order[:mu]] - m) / sigma
    step = w @ y
    m = m + sigma * step                               #@5
    ps = (1-cs) * ps + np.sqrt(cs*(2-cs)*mueff) * (B / np.sqrt(D)) @ B.T @ step
    pc = (1-cc) * pc + np.sqrt(cc*(2-cc)*mueff) * step
    C = (1-c1-cmu) * C + c1 * np.outer(pc, pc) + cmu * (w * y.T) @ y    #@6
    sigma *= np.exp(cs / (1 + cs) * (np.linalg.norm(ps) / chi - 1))    #@7
print("中心：", m.round(3), " f =", f(m))
''',
    pseudo=["設中心 m、範圍大小 σ、形狀 C", "重複：", "    從橢圓裡隨機撒 λ 個點", "    依高低排名，留下最好的 μ 個", "    中心 m 移到這些好點的加權平均", "    用好點的方向更新形狀 C", "    一直往同方向走就放大 σ，來回繞就縮小 σ"],
    cap={1: "橘點是中心，橢圓是撒點的範圍，一開始是圓的。", 2: "第 {k} 輪開始。", 3: "在範圍裡隨機撒 8 個點。有些會落在橢圓外面。", 4: "只留下最低的 4 個（綠點）。只看名次，不看確切數字。", 5: "中心移到 ({m[0]:.2f}, {m[1]:.2f})，f = {f(m):.4f}。", 6: "橢圓順著好點的方向變形。", 7: "範圍大小調成 σ = {sigma:.3f}。"},
    vars=[("第幾輪 k", "k"), "m", "sigma", "C", ("f(m)", "f(m)")],
    fold=("'k' in globals() and k > 3", {7}),
    view=cma_view, base=GP2.base,
)


def pso_view(ns, M):
    X, V, PB = ns["X"], ns["V"], ns["PB"]
    ex = []
    if ns["_p"] == 3:
        ex += [A(f"v{i}", *GP.pt(x), *GP.pt(x + v), "blue", 1.8) for i, (x, v) in enumerate(zip(X, V)) if np.hypot(*v) > .15]
    g = ns["PB"][int(np.argmin(ns["PF"]))]
    ex.append(E("g", *GP.pt(g), 12, 12, 0, "acc", ""))
    return [T("star", *GP.pt((0, -.1)), "★", 18, "gold")] + ex + [C(f"p{i}", *GP.pt(p), 6, "ink") for i, p in enumerate(X)]


PSO = dict(
    id="pso", name="粒子群 PSO", en="Particle Swarm Optimization", year="1995",
    plain="一群鳥找食物：每隻鳥記得自己去過最好的地方，也知道全隊找到最好的地方，兩邊都想飛過去。",
    yes=["連續變數的黑盒子，想要簡單的程式", "評估便宜，可以平行計算", "當作基準來比較"],
    no=["容易太早聚在一起，卡在小坑", "變數互相牽動時，通常輸給 CMA-ES"],
    ug="每隻鳥的新速度 = 舊速度打折 + 往自己最好的地方 + 往全隊最好的地方，後兩項乘上隨機數。",
    grad="把單一粒子看成二階線性系統，可求出參數的穩定區。Clerc–Kennedy 的收縮係數（w ≈ 0.729、c₁ = c₂ ≈ 1.494）落在穩定區內。穩定不代表收斂到最佳解。",
    phd="標準 PSO 沒有旋轉不變性，座標軸一轉，表現就變。螢火蟲、灰狼、鯨魚等後來的「仿生」方法，很多被指出只是 PSO 或進化策略換個比喻（Camacho-Villalón 等，2023）。",
    pro="先和 CMA-ES、DE 用相同評估次數比一輪，再決定要不要用。卡住時改用環狀鄰居（lbest），資訊傳得慢一點，比較不會太早聚集。",
    lib="import pyswarms as ps; ps.single.GlobalBestPSO(20, 2, {'c1': 1.49, 'c2': 1.49, 'w': 0.73}).optimize(f, 100)",
    quiz=dict(q="全隊太早聚在一個小坑，最可能的原因是？", opts=["鳥太多", "「往全隊最好的地方」這股力太強", "地形太平滑"], a=1, why="大家都往同一點衝，還沒探索完就擠在一起。調小這股力，或讓資訊只傳給鄰居，可以改善。"),
    code='''
import numpy as np
rng = np.random.default_rng(7)

def f(p):                                         # 坑坑洞洞的地形，最低點在 (0, 0)
    return 10 + p @ p - 5 * np.cos(2 * np.pi * p / 1.6).sum()

X = rng.uniform([-4, -3], [4, 3], (12, 2))
V = np.zeros_like(X)
PB, PF = X.copy(), np.array([f(p) for p in X])    #@1
for k in range(1, 31):
    G = PB[PF.argmin()]                           #@2
    r1, r2 = rng.random(X.shape), rng.random(X.shape)
    V = 0.65 * V + 1.4 * r1 * (PB - X) + 1.4 * r2 * (G - X)    #@3
    X = X + V                                     #@4
    now = np.array([f(p) for p in X])
    better = now < PF
    PB[better], PF[better] = X[better], now[better]    #@5
print("全隊最好：", PB[PF.argmin()].round(3), " f =", round(PF.min(), 4))
''',
    pseudo=["隨機放一群粒子，各自記住目前位置", "重複：找出全隊最好的位置 G", "    速度 ← 打折的舊速度 + 往自己最好 + 往 G", "    位置 ← 位置 + 速度", "    比以前好的，就更新自己的最佳紀錄"],
    cap={1: "放 12 隻鳥，速度都是 0。橘圈是全隊目前最好的位置。", 2: "第 {k} 輪：全隊最好的位置是 ({G[0]:.2f}, {G[1]:.2f})。", 3: "藍箭頭是每隻鳥的新速度。", 4: "大家照自己的速度飛一步。", 5: "{int(better.sum())} 隻鳥刷新紀錄，全隊最好 f = {PF.min():.4f}。"},
    vars=[("第幾輪 k", "k"), "G", ("刷新紀錄", "int(better.sum())"), ("全隊最好", "PF.min()")],
    fold=("'k' in globals() and k > 3", {5}),
    view=pso_view, base=GP.base,
)

tilt = lambda x, y: 2.5 * (x + y - 1) ** 2 + .15 * (x - y - 1) ** 2 + .03 * (x - y - 1) ** 4
WP = Plane((-3, 3), (-2.4, 2.6), tilt, [.08, .4, 1.2, 3, 6, 11, 18, 28, 42])


def powell_view(ns, M):
    x = tuple(map(float, ns["x"]))
    h = M.setdefault("h", [])
    if not h or np.hypot(h[-1][0] - x[0], h[-1][1] - x[1]) > 1e-9:
        h.append(x)
    out = [T("star", *WP.pt((1, -.12)), "★", 18, "gold"), T("dt", 420, 30, "旋鈕（方向）清單", 12, "muted")]
    for i, d in enumerate(ns["dirs"]):
        u = np.array(d) / np.hypot(*d) * 20
        cx = 390 + 60 * i
        on = ns["_p"] == 3 and np.allclose(d, ns.get("d", (9, 9)))
        out += [R(f"db{i}", cx - 25, 38, 50, 50, "#fff", "acc" if on else "line", .95, 8), A(f"da{i}", cx - u[0], 63 + u[1], cx + u[0], 63 - u[1], "acc" if on else "blue", 3)]
    if ns["_p"] in (3, 4, 5):
        d = np.array(ns["d"] if ns["_p"] == 3 else ns["whole"], float)
        if np.hypot(*d) > 1e-9:
            d = d / np.hypot(*d)
            out.append(P("ln", WP.pts([np.array(x) - 9 * d, np.array(x) + 9 * d]), "green" if ns["_p"] != 3 else "gold", 2, "", "6 5"))
    if len(h) > 1:
        out.append(P("path", WP.pts(h), "acc", 2.5))
    return out + [C(f"h{i}", *WP.pt(p), 4, "acc") for i, p in enumerate(h)] + [C("now", *WP.pt(x), 7, "ink")]


POWELL = dict(
    id="powell", name="Powell 法", en="Powell's Conjugate Direction", year="1964",
    plain="一次只轉一個旋鈕，轉到最好再換下一個；走完一輪後，把整輪的總方向也當成新的旋鈕。",
    yes=["平滑的黑盒子，拿不到梯度", "2 到 10 個參數"],
    no=["有雜訊時，直線搜尋會被騙"],
    ug="一開始的旋鈕是「左右」和「上下」。山谷是斜的，只轉這兩個會走成鋸齒。走完一輪，看總共往哪裡移動，這個斜方向就是更好用的新旋鈕。",
    grad="n 個變數的二次函數，精確線搜尋下，n 輪後得到 n 個互相共軛的方向，就到達最低點，過程不需要梯度。每輪要做 n + 1 次直線搜尋。",
    phd="原始版本每輪都換掉最舊的方向，方向可能變得幾乎線性相依，搜尋就困在子空間裡；Powell 自己加了是否替換的判斷，Brent（1973）改用定期重設方向。他後來的 NEWUOA、BOBYQA 改走二次插值模型。",
    pro="需要限制式時，改用 Powell 後來設計的 COBYLA 或 SciPy 的 COBYQA。各參數先縮放到差不多的大小。有上下界時，SciPy 的 Powell 可以直接給 bounds。",
    lib='scipy.optimize.minimize(f, x0, method="Powell")',
    quiz=dict(q="為什麼要把「整輪的總方向」加進清單？", opts=["湊滿方向數量", "它順著斜斜的山谷，一次就能走很遠", "它一定是最陡的方向"], a=1,
              why="左右、上下都不順著山谷，只能小步走鋸齒。整輪的總移動剛好指出山谷的走向。"),
    code="""
import numpy as np
from scipy.optimize import minimize_scalar

def f(p):                                    # 斜斜的山谷，最低點在 (1, 0)
    a, b = p[0] + p[1] - 1, p[0] - p[1] - 1
    return 2.5 * a**2 + 0.15 * b**2 + 0.03 * b**4

def best_step(x, d):                         # 沿著方向 d，走多遠最低？
    return minimize_scalar(lambda t: f(x + t * d)).x

x = np.array([-2.5, 1.8])
dirs = [np.array([1.0, 0.0]), np.array([0.0, 1.0])]      #@1
for k in range(1, 20):                       #@2
    start = x
    for d in dirs:
        x = x + best_step(x, d) * d          #@3
    whole = x - start                        #@4
    if np.linalg.norm(whole) < 1e-4:
        break
    x = x + best_step(x, whole) * whole      #@5
    dirs = dirs[1:] + [whole]                #@6
print("最好的點：", x.round(4), " f =", round(f(x), 6), " 輪數：", k)
""",
    pseudo=["選起點 x，方向清單 = 各個座標軸", "重複每一輪：", "    依序沿每個方向，走到那條線的最低點", "    整輪的總方向 ← 現在位置 − 這輪起點；很小就停", "    沿著總方向再走一次", "    丟掉最舊的方向，把總方向放進清單"],
    cap={1: "從 ({x[0]:.1f}, {x[1]:.1f}) 出發。清單裡只有「左右」和「上下」兩個旋鈕。", 2: "第 {k} 輪開始。", 3: "沿著黃色虛線找最低點，走到 ({x[0]:.2f}, {x[1]:.2f})，f = {f(x):.4f}。", 4: lambda n: f"這一輪總共移動了 ({n['whole'][0]:.3f}, {n['whole'][1]:.3f})，就是綠色虛線的方向。" if np.hypot(*n["whole"]) > 1e-4 else "這一輪幾乎沒有移動，可以停了。",
         5: "沿著總方向再走一次，到 ({x[0]:.2f}, {x[1]:.2f})，f = {f(x):.4f}。", 6: "丟掉最舊的旋鈕，換上剛才的總方向（看右上角）。"},
    vars=["k", "x", ("目前方向 d", "d"), ("總方向", "whole"), "dirs", ("f(x)", "f(x)")],
    view=powell_view, base=WP.base,
)

tpf = lambda x: np.sin(3 * x) + .3 * (x - 1.2) ** 2
TPP = Plane((0, 4), (-1.6, 3.4), xl="x（要調的旋鈕）", yl="f(x)", B=130)
TPP.base = [P("", [(TPP.X(x), TPP.Y(tpf(x))) for x in np.linspace(0, 4, 81)], "muted", 1.5, "", "4 4")] + TPP.base + [P("", [(TPP.L, 384), (TPP.R, 384)], "muted", 1)]


def tpe_view(ns, M):
    X, Y = ns["X"], ns["Y"]
    p = ns["_p"]
    n = ns.get("n_good", 0) if p in (3, 4, 5, 6) else 0
    good = set(np.argsort(Y[:len(ns["good"]) + len(ns["rest"])])[:n].tolist()) if n else set()
    out = []
    if p in (4, 5, 6):
        g = np.linspace(0, 4, 81)
        l_, r_ = ns["density"](g, ns["good"]), ns["density"](g, ns["rest"])
        top = max(l_.max(), r_.max())
        for key, v, col in (("rr", r_, "muted"), ("ll", l_, "green")):
            out.append(P(key, [(TPP.X(0), 384)] + [(TPP.X(a), 384 - 66 * b / top) for a, b in zip(g, v)] + [(TPP.X(4), 384)], col, 2, col, "", .22))
        out += [T("lt", TPP.L + 6, 316, "綠：好的一堆 l(x)　灰：其他 g(x)", 12, "muted", "start")]
    if p == 5:
        out += [C(f"c{i}", TPP.X(c), 384, 4, "gold") for i, c in enumerate(ns["cand"])]
    if p in (5, 6):
        out.append(P("nx", [(TPP.X(ns["new"]), 20), (TPP.X(ns["new"]), 384)], "acc", 1.8, "", "5 4"))
    b = int(np.argmin(Y))
    return out + [C(f"o{i}", TPP.X(x), TPP.Y(y), 7 if i in good or i == b else 5, "acc" if i == b else "green" if i in good else "ink") for i, (x, y) in enumerate(zip(X, Y))]


TPE = dict(
    id="tpe", name="TPE", en="Tree-structured Parzen Estimator", year="2011",
    plain="把試過的設定分成「好的一堆」和「其他」，下次挑比較像好的那堆的設定。",
    yes=["機器學習調參，有類別、有條件式參數", "幾十到上千次試驗"],
    no=["旋鈕少又連續、評估很貴時，高斯過程通常更省次數"],
    ug="綠色是「好的那堆」常出現的位置，灰色是「其他」常出現的位置。先從綠色裡抽幾個候選（黃點），再挑綠色高、灰色低的那一個去試。",
    grad="高斯過程估計 p(y|x)，TPE 反過來估計 p(x|y)：l(x) = p(x | y < y*)、g(x) = p(x | y ≥ y*)。原論文推導，最大化期望改善等同於最大化 l(x)/g(x)。每次試驗的成本隨資料量近似線性增加。",
    phd="Song 等（2022）指出，密度比對應的其實是改善機率（PI），不是期望改善，所以會偏向利用。原版各維度獨立估計，看不到參數間的交互作用；多變量核密度版本（BOHB、Optuna 的 multivariate=True）可以改善。",
    pro="Optuna 單目標的預設取樣器就是 TPE。搭配提早停止（pruner），可以省下很多時間。學習率這類跨好幾個數量級的參數，記得用 log=True。",
    lib="optuna.create_study(sampler=optuna.samplers.TPESampler())",
    quiz=dict(q="某個位置綠色很高，灰色也很高，值得試嗎？", opts=["很值得，綠色高就好", "不一定，好的壞的都常出現在那裡", "一定不值得"], a=1,
              why="看的是比值 l/g。兩邊都高，表示這裡有好有壞；綠色高、灰色低的位置才最有希望。"),
    code="""
import numpy as np
rng = np.random.default_rng(23)

def f(x):                                     # 假裝是「訓練一次模型」的誤差
    return np.sin(3 * x) + 0.3 * (x - 1.2)**2

def density(x, pts, width=0.3):               # 在每個點上放一座小山，加起來
    bumps = np.exp(-(np.asarray(x)[:, None] - pts)**2 / (2 * width**2))
    return (bumps.sum(axis=1) / (width * 2.507) + 0.25) / (len(pts) + 1)

X = rng.uniform(0, 4, 8)
Y = f(X)                                      #@1
for k in range(1, 23):                        #@2
    n_good = max(2, len(X) // 4)
    order = np.argsort(Y)
    good, rest = X[order[:n_good]], X[order[n_good:]]         #@3
    cand = rng.choice(good, 12) + rng.normal(0, 0.3, 12)
    cand = np.clip(cand, 0, 4)                #@4
    score = density(cand, good) / density(cand, rest)
    new = cand[score.argmax()]                #@5
    X = np.append(X, new)
    Y = np.append(Y, f(new))                  #@6
print("最好的 x：", X[Y.argmin()].round(3), " f =", Y.min().round(3))
""",
    pseudo=["先隨機試幾個點", "重複，直到次數用完：", "    依成績分兩堆：前 1/4 是「好的」，剩下是「其他」", "    兩堆各畫一條密度曲線 l 和 g，從 l 抽出候選點", "    挑 l ÷ g 最大的候選點", "    真的去試一次，把結果加進資料"],
    cap={1: "灰色虛線是真正的地形，演算法看不到。先隨機試 8 個點。", 2: "第 {k} 次嘗試開始，手上有 {len(X)} 筆資料。", 3: "分兩堆：最好的 {n_good} 個是「好的」（橘點和綠點，橘點是第一名），其他 {len(rest)} 個是黑點。", 4: "畫出兩條密度曲線，再從綠色那條抽 {len(cand)} 個候選。",
         5: "黃點是候選。綠色高、灰色低的是 x = {new:.2f}，就試這裡。", 6: "試了，得到 f = {Y[-1]:.3f}。目前最好是 {Y.min():.3f}。"},
    vars=["k", ("已試次數", "len(X)"), "good", ("這次試 x", "new"), ("這次 f", "Y[-1]"), ("目前最好", "Y.min()")],
    fold=("'k' in globals() and k > 3", {6}),
    view=tpe_view, base=TPP.base,
)

CITY = [(.8, 1), (2.6, 3.4), (4.6, 1.3), (5.6, 3.9), (7.5, .9), (8.7, 3.2), (3.9, 5), (7.3, 5.2)]
cxy = lambda i: (30 + CITY[i][0] * 48, 380 - CITY[i][1] * 62)


def aco_view(ns, M):
    S_, p = ns["scent"], ns["_p"]
    n = len(CITY)
    top = max(3.0, float(S_.max()))
    out = []
    for i in range(n):
        for j in range(i):
            v = float(S_[i, j]) / top
            out.append(P(f"s{j}{i}", [cxy(j), cxy(i)], "gold", round(1 + 11 * v, 1), "", "", round(.12 + .7 * v, 2)))
    if p in (3, 4) and "tour" in ns:
        t = list(ns["tour"])
        q = [cxy(i) for i in (t + t[:1] if p == 4 else t)]
        out += [P("tour", q, "acc", 2.5)] if len(q) > 1 else []
    if p in (2, 5, 6) and ns.get("best"):
        out.append(P("best", [cxy(i) for i in ns["best"] + ns["best"][:1]], "green", 2, "", "6 4"))
    for i in range(n):
        x, y = cxy(i)
        on = p == 3 and i == ns["tour"][-1]
        out += [C(f"n{i}", x, y, 13, "acc" if on else "ink"), T(f"t{i}", x, y + 5, "ABCDEFGH"[i], 13, "#fff", "middle", 1)]
    bl = ns.get("best_len", float("inf"))
    return out + [T("bl", 14, 24, "還沒有路線" if bl == float("inf") else f"目前最短：{bl:.2f}", 15, "green", "start", 1), T("lg", 506, 24, "黃線越粗 = 氣味越濃", 12, "muted", "end")]


ACO = dict(
    id="aco", name="蟻群 ACO", en="Ant Colony Optimization", year="1992",
    plain="螞蟻走過會留下氣味。短的路來回快、氣味濃，後面的螞蟻就越來越多人走。",
    yes=["路線與順序問題，例如 TSP", "路網會一直變動"],
    no=["靜態的大型 TSP，LKH 與 Concorde 強得多"],
    ug="八個城市都要走一次再回來。每隻螞蟻選下一站時，近的、氣味濃的機率高。走完後，路線越短，留下的氣味越多；舊氣味會慢慢揮發。",
    grad="選 j 的機率 ∝ τᵢⱼ^α × (1/dᵢⱼ)^β：τ 是氣味，1/d 是距離偏好。揮發率 ρ 控制忘記的速度。每一輪 m 隻螞蟻的成本是 O(mn²)。",
    phd="MAX–MIN 螞蟻系統（Stützle–Hoos，2000）把氣味限制在上下界之間，避免太早停滯。Gutjahr（2000）與 Stützle–Dorigo（2002）對特定變形給出機率收斂到最佳解的證明，但沒有實用的速度保證。",
    pro="一定要加上局部搜尋（例如 2-opt）才有競爭力。它是少數機制獨立的仿生方法。路網改變時不用重來，舊氣味可以當成熱啟動。",
    lib="# 沒有主流標準套件；路線問題先試 OR-Tools routing",
    quiz=dict(q="如果氣味完全不揮發，會怎樣？", opts=["更快找到最短路", "早期亂走的路線會一直留著影響，不容易改變", "螞蟻會停下來"], a=1,
              why="揮發讓沒人走的路慢慢被忘記。不揮發的話，一開始隨便走的路線也會一直吸引後面的螞蟻。"),
    code="""
import numpy as np
rng = np.random.default_rng(3)
city = np.array([(0.8, 1), (2.6, 3.4), (4.6, 1.3), (5.6, 3.9),
                 (7.5, 0.9), (8.7, 3.2), (3.9, 5), (7.3, 5.2)])
n = len(city)
dist = np.linalg.norm(city[:, None] - city, axis=2) + 1e-9 * np.eye(n)

def length(tour):                               # 走一圈再回到起點
    return sum(dist[a, b] for a, b in zip(tour, tour[1:] + tour[:1]))

scent = np.ones((n, n))                         # 每條路的氣味
best, best_len = None, np.inf                   #@1
for k in range(1, 21):                          #@2
    tours = []
    for ant in range(8):
        tour = [int(rng.integers(n))]
        while len(tour) < n:
            i = tour[-1]
            p = scent[i] / dist[i]**2           # 氣味濃、距離近，機率就高
            p[tour] = 0                         # 去過的不再去
            tour.append(int(rng.choice(n, p=p / p.sum())))    #@3
        tours.append(tour)                      #@4
        if length(tour) < best_len - 1e-9:
            best, best_len = tour, length(tour)
    scent = scent * 0.7                         #@5
    for tour in tours:
        for a, b in zip(tour, tour[1:] + tour[:1]):
            scent[a, b] += 2 / length(tour)
            scent[b, a] = scent[a, b]
    average = sum(map(length, tours)) / 8       #@6
print("最短路線：", ["ABCDEFGH"[i] for i in best], " 長度：", round(best_len, 3))
""",
    pseudo=["每條路的氣味都一樣", "重複每一輪，派出 8 隻螞蟻：", "    選下一站：機率 ∝ 氣味 ÷ 距離²，去過的不去", "    走完一圈，記下路線與長度", "    所有氣味揮發三成", "    每隻螞蟻沿路補氣味：路線越短，補得越多"],
    cap={1: "八個城市，每條路的氣味都一樣淡。", 2: "第 {k} 輪，派出 8 隻螞蟻。", 3: "第 {ant + 1} 隻螞蟻選了 {'ABCDEFGH'[tour[-1]]}。近的、氣味濃的比較容易被選到。", 4: "第 {ant + 1} 隻走完一圈，長度 {length(tour):.2f}。",
         5: "舊氣味揮發三成，沒人走的路會越來越淡。", 6: "第 {k} 輪結束。這輪平均長度 {average:.2f}，目前最短 {best_len:.2f}（綠色虛線）。"},
    vars=[("第幾輪 k", "k"), ("第幾隻螞蟻", "ant + 1"), ("路線", "' '.join('ABCDEFGH'[i] for i in tour)"), ("平均長度", "average"), ("最短", "best_len")],
    fold=("'k' in globals() and (k > 2 or ('ant' in globals() and (k > 1 or ant > 1) and _p in (3, 4)))", {6}),
    view=aco_view, base=[],
)


def fire_view(ns, M):
    X, B = ns["X"], ns["B"]
    b = int(np.argmin(B))
    out = [T("star", *GP.pt((0, -.1)), "★", 18, "gold")]
    if ns["_p"] in (3, 4):
        i, j = ns["i"], ns["j"]
        old = np.array(ns["old"])
        if ns["_p"] == 3:
            out.append(P("lk", [GP.pt(X[i]), GP.pt(X[j])], "gold", 2.5, "", "5 4"))
        else:
            out += [C("ob", *GP.pt(old), 5, "muted"), A("mv", *GP.pt(old), *GP.pt(X[i]), "acc", 2.5)] if np.hypot(*(np.array(GP.pt(old)) - GP.pt(X[i]))) > 6 else []
        out.append(E("ring", *GP.pt(X[i]), 14, 14, 0, "acc", ""))
    top, low = float(max(B)), float(min(B))
    return out + [C(f"p{i}", *GP.pt(p), round(4 + 7 * (top - float(v)) / max(top - low, 1e-9), 1), "acc" if i == b else "gold", "ink") for i, (p, v) in enumerate(zip(X, B))]


FIRE = dict(
    id="firefly", name="螢火蟲", en="Firefly Algorithm", year="2008",
    plain="亮的螢火蟲吸引暗的，越近吸引力越強。",
    yes=["讀舊論文時需要看懂它"],
    no=["新專案不建議當首選：研究指出它和 PSO 的機制高度重疊"],
    ug="每個點是一隻螢火蟲，位置越低就越亮（畫得越大）。暗的會往每一隻比牠亮的飛一段，離得越遠，看到的光越弱，飛得越少，再加一點亂飛。",
    grad="移動量 β₀·exp(−γr²)·(xⱼ − xᵢ) 加上隨機擾動。γ → 0 時，每隻都被所有更亮的同伴等量吸引，接近 PSO；γ 很大時，誰也看不到誰，退化成隨機漫步。每代要比較 O(n²) 對。",
    phd="Camacho-Villalón 等（2020、2023）逐項拆解後認為，它可以用 PSO 既有的元件描述，比喻沒有帶來新機制。成績也對 γ 與座標尺度很敏感：變數範圍改變，exp(−γr²) 就要重調。",
    pro="先用 CMA-ES 或 DE。要用它，就必須在相同評估次數下贏過這兩個。注意每代移動次數會隨族群平方成長，別只比「代數」。",
    lib="# 建議改用 scipy.optimize.differential_evolution",
    quiz=dict(q="最亮的那隻螢火蟲會怎麼動？", opts=["飛向第二亮的", "沒有比牠亮的，所以留在原地", "飛得最快"], a=1,
              why="只有「比我亮」才會吸引我。最亮的沒有目標，留在原地；有些版本會讓牠亂飛一小段。"),
    code="""
import numpy as np
rng = np.random.default_rng(12)

def f(p):                                       # 坑坑洞洞的地形，最低點在 (0, 0)
    return 10 + p @ p - 5 * np.cos(2 * np.pi * p / 1.6).sum()

X = rng.uniform([-4, -3], [4, 3], (12, 2))
B = np.array([f(p) for p in X])                 # 越低的越亮  #@1
noise = 0.5
for k in range(1, 31):                          #@2
    for i in range(12):
        for j in range(12):
            if B[j] < B[i]:                     # j 比較亮，i 飛過去
                old = X[i].copy()               #@3
                r2 = ((X[j] - X[i])**2).sum()
                pull = 0.6 * np.exp(-0.15 * r2)
                X[i] += pull * (X[j] - X[i]) + noise * rng.uniform(-0.5, 0.5, 2)
                B[i] = f(X[i])                  #@4
    noise = noise * 0.88                        #@5
print("最好的點：", X[B.argmin()].round(3), " f =", round(B.min(), 4))
""",
    pseudo=["隨機放一群螢火蟲，位置越低越亮", "重複每一輪：", "    兩兩比較：j 比 i 亮嗎？", "        是：i 往 j 飛一段（越近吸引力越強），加一點亂飛", "    這一輪結束，亂飛的幅度縮小"],
    cap={1: "放 12 隻螢火蟲。圓越大代表越亮，也就是位置越低。橘色是最亮的。", 2: "第 {k} 輪開始，亂飛的幅度是 {noise:.2f}。", 3: "第 {i + 1} 隻（橘圈）看到第 {j + 1} 隻比較亮。", 4: lambda n: (f"吸引力 {n['pull']:.2f}：飛過去一段" if n["pull"] > .03 else "離太遠，幾乎看不到光，只剩下亂飛") + f"，高度變成 {n['B'][n['i']]:.2f}。", 5: "第 {k} 輪結束，最好的高度 {B.min():.4f}。"},
    vars=[("第幾輪 k", "k"), ("第幾隻 i", "i + 1"), ("被誰吸引 j", "j + 1"), ("吸引力", "pull"), ("最好", "B.min()")],
    fold=("'k' in globals() and (k > 1 or len(M.setdefault('n', [])) > 9 or (_p == 4 and M['n'].append(1)))", {5}),
    view=fire_view, base=GP.base,
)

gwf = lambda x, y: 10 + (x - 1.7) ** 2 + (y + .9) ** 2 - 5 * np.cos(2 * np.pi * (x - 1.7) / 1.6) - 5 * np.cos(2 * np.pi * (y + .9) / 1.6)
WGP = Plane((-4, 4), (-3.2, 3.2), gwf, [2, 5, 8, 11, 14, 18, 22, 27])
WGP.base = WGP.base + [P("", [(WGP.X(0) - 6, WGP.Y(0)), (WGP.X(0) + 6, WGP.Y(0))], "muted", 1.5), P("", [(WGP.X(0), WGP.Y(0) - 6), (WGP.X(0), WGP.Y(0) + 6)], "muted", 1.5), T("", WGP.X(0) + 8, WGP.Y(0) - 6, "原點", 11, "muted", "start")]


def gwo_view(ns, M):
    X, p = ns["X"], ns["_p"]
    lead = list(ns["lead"]) if "lead" in ns and p in (3, 4) else []
    out = [T("star", *WGP.pt((1.7, -1)), "★", 18, "gold")]
    if p == 4:
        i = ns["i"]
        old = ns["old"]
        out += [P(f"g{q}", [WGP.pt(old), WGP.pt(np.clip(g, [-4.4, -3.6], [4.4, 3.6]))], "gold", 1.8, "", "5 4") for q, g in enumerate(ns["goals"])]
        out += [C("ob", *WGP.pt(old), 5, "muted"), A("mv", *WGP.pt(old), *WGP.pt(X[i]), "acc", 3)]
    cols = ["acc", "green", "purple"]
    L = {int(k): q for q, k in enumerate(lead)} if p == 3 else {}
    pts = [C(f"p{i}", *WGP.pt(x), 8 if i in L else 6, cols[L[i]] if i in L else "ink") for i, x in enumerate(X)]
    if p == 4:
        pts += [C(f"L{q}", *WGP.pt(x), 8, cols[q]) for q, x in enumerate(ns["leaders"])]
    return out + pts


GWO = dict(
    id="gwo", name="灰狼 GWO", en="Grey Wolf Optimizer", year="2014",
    plain="三隻帶頭狼的位置決定狼群往哪裡走。",
    yes=["讀舊論文時需要看懂它"],
    no=["新專案不建議當首選：研究指出它是 PSO 的變形", "原版會偏向座標原點，答案剛好在原點時成績會虛高"],
    ug="每輪選出最好的三隻狼。其他的狼各自算出「三隻帶頭狼希望我去的位置」，走到三個位置的平均。a 從 2 慢慢降到 0，前期到處找，後期往中間收。",
    grad="每隻帶頭狼給的位置是 L − A·|C·L − x|，A 在 [−a, a]、C 在 [0, 2] 均勻抽樣。|A| > 1 時可能遠離帶頭狼（探索），|A| < 1 時靠近（利用）。",
    phd="C·L 不具平移不變性：乘法以座標原點為中心，所以把最低點搬離原點，成績就會變差（Niu 等，2019）。Camacho-Villalón 等（2020、2023）指出它的更新式可以改寫成 PSO 的特例。",
    pro="看到論文只在「最佳解在原點」的函數上比較，要特別小心。這個動畫故意把最低點放在 (1.7, −0.9)。做公平比較時，要用平移、旋轉過的測試函數。",
    lib="# 建議改用 cma.fmin2",
    quiz=dict(q="怎麼檢查一個方法有沒有偏向原點？", opts=["多跑幾代", "把最低點搬到別的位置，再比一次成績", "增加狼的數量"], a=1,
              why="地形完全一樣，只是整個平移，公平的方法成績應該差不多。若明顯變差，就是占了原點的便宜。"),
    code="""
import numpy as np
rng = np.random.default_rng(9)
center = np.array([1.7, -0.9])                  # 最低點故意不放在原點

def f(p):                                       # 坑坑洞洞的地形
    q = p - center
    return 10 + q @ q - 5 * np.cos(2 * np.pi * q / 1.6).sum()

X = rng.uniform([-4, -3], [4, 3], (12, 2))
best = min(X, key=f).copy()                     #@1
for k in range(1, 31):
    a = 2 - 2 * k / 30                          #@2
    lead = np.argsort([f(p) for p in X])[:3]
    leaders = X[lead].copy()                    #@3
    for i in range(len(X)):
        old, goals = X[i].copy(), []
        for L in leaders:
            A = a * rng.uniform(-1, 1, 2)
            C = rng.uniform(0, 2, 2)
            goals.append(L - A * np.abs(C * L - old))
        X[i] = np.clip(np.mean(goals, axis=0), [-4, -3], [4, 3])      #@4
    best = min([best, *X], key=f).copy()        #@5
print("最好的點：", best.round(3), " f =", round(f(best), 4))
""",
    pseudo=["隨機放一群狼", "重複每一輪，a 從 2 慢慢降到 0：", "    選出最好的三隻當帶頭狼", "    每隻狼：算出三隻帶頭狼給的位置，走到三者的平均", "    記住看過最好的位置"],
    cap={1: "放 12 隻狼。最低點在星星，不在原點（十字）。", 2: "第 {k} 輪，a = {a:.2f}。" , 3: "選出三隻帶頭狼：橘色第一、綠色第二、紫色第三。", 4: "第 {i + 1} 隻狼：三條黃虛線是三隻帶頭狼給的位置，牠走到三者的平均。", 5: "第 {k} 輪結束，看過最好的高度是 {f(best):.4f}。"},
    vars=[("第幾輪 k", "k"), "a", ("第幾隻 i", "i + 1"), ("最好的點", "best"), ("最好", "f(best)")],
    fold=("'k' in globals() and (k > 3 or ('i' in globals() and i > 2 and _p == 4))", {5}),
    view=gwo_view, base=WGP.base,
)

saf = lambda x: .12 * (x - 7) ** 2 + 1.6 * np.sin(2.1 * x) + 2
SP = Plane((0, 10), (0, 9), xl="x", yl="高度 f(x)", Rm=70)
SP.base = [P("", [(SP.X(x), SP.Y(saf(x))) for x in np.linspace(0, 10, 101)], "blue", 2.5)] + SP.base


def sa_view(ns, M):
    x, Tt = ns["x"], ns["T"]
    h = 300 * min(1, Tt / 3)
    out = [R("tb", 478, 40, 20, 300, "soft", "line", 1, 10), R("tf", 478, 340 - h, 20, h, "acc", "", .85, 10), T("tt", 488, 362, f"溫度 {Tt:.2f}", 11, "acc")]
    b = ns.get("best", x)
    out.append(T("bs", SP.X(b), SP.Y(saf(b)) + 24, "▲ 最好", 12, "green"))
    if ns["_p"] in (3, 4, 5) and "y" in ns:
        out.append(C("y", SP.X(ns["y"]), SP.Y(saf(ns["y"])) - 8, 7, "gold"))
    return out + [C("x", SP.X(x), SP.Y(saf(x)) - 8, 9, "ink")]


SA = dict(
    id="sa", name="模擬退火", en="Simulated Annealing", year="1983",
    plain="燒紅的鐵慢慢冷卻。熱的時候到處亂跳，連上坡也肯走；越冷越老實，最後停在低谷。",
    yes=["離散或連續的黑盒子都可以", "只要會「改一點點」，就能套用", "排程、路線、佈置，想快速得到不錯的解"],
    no=["降溫太快，等於普通的下坡法", "想要最佳性證明時不適合"],
    ug="往下坡一定走。往上坡則擲骰子：溫度越高、上坡越矮，越可能答應。這樣才能爬出小坑。",
    grad="接受機率 exp(−Δ/T) 使固定溫度下的穩態是波茲曼分布。溫度夠慢地以 c/log k 下降時，機率收斂到全域最佳（Hajek，1988）；實務上用等比降溫，沒有這個保證。",
    phd="Hajek 的條件：c 不小於最深局部谷的深度。平行回火（parallel tempering）讓多個溫度交換狀態，混合更快，也是統計物理與貝氏計算的常用工具。",
    pro="初始溫度設成「一開始約八成的壞移動會被接受」。鄰域設計比降溫公式重要：排程用交換與插入。記得另外存下看過最好的解。",
    lib="scipy.optimize.dual_annealing(f, bounds)",
    quiz=dict(q="溫度一開始就設成接近 0，會怎樣？", opts=["更快找到最佳解", "只走下坡，卡在第一個小坑", "永遠停不下來"], a=1, why="溫度很低時，上坡幾乎都被拒絕，就變成單純往下走，出不了小坑。"),
    code='''
import math, random
random.seed(11)

def f(x):                                      # 有好幾個谷，最低的在 x ≈ 8.2
    return 0.12 * (x - 7)**2 + 1.6 * math.sin(2.1 * x) + 2

x = best = 2.2
T = 3.0                                        #@1
for k in range(1, 46):                         #@2
    y = min(10, max(0, x + random.gauss(0, 1.1)))    #@3
    delta = f(y) - f(x)
    p = 1.0 if delta <= 0 else math.exp(-delta / T)  #@4
    if random.random() < p:
        x = y                                  #@5
    if f(x) < f(best):
        best = x
    T = T * 0.91                               #@6
print("最好的 x：", round(best, 3), " f =", round(f(best), 3))
''',
    pseudo=["選起點 x，溫度 T 設高一點", "重複：", "    在附近隨機挑一個點 y", "    變好：一定接受；變差 Δ：接受機率 exp(−Δ/T)", "    擲骰子，通過就搬到 y", "    記住最好的解，溫度乘 0.91"],
    cap={1: "從左邊的小山谷出發，溫度 3，很熱。", 2: "第 {k} 次嘗試。", 3: "在附近隨機挑到 y = {y:.2f}（黃點）。", 4: lambda n: f"y 比較低，一定接受。" if n["delta"] <= 0 else f"y 比較高，高出 {n['delta']:.2f}。接受機率 {n['p']:.0%}。", 5: "搬到 x = {x:.2f}，高度 {f(x):.2f}。", 6: "溫度降到 {T:.2f}。目前最好的高度 {f(best):.3f}。"},
    vars=["k", "x", "y", "T", ("接受機率 p", "p"), ("最好", "f(best)")],
    fold=("'k' in globals() and k > 4", {6}),
    view=sa_view, base=SP.base,
)

TP, TD, TW = {"A": 4, "B": 3, "C": 6, "D": 2, "E": 5}, {"A": 9, "B": 5, "C": 20, "D": 4, "E": 10}, {"A": 2, "B": 3, "C": 1, "D": 4, "E": 3}


def tabu_view(ns, M):
    cost = ns["cost"]
    seq = ns.get("trial") if ns["_p"] == 3 else ns["seq"]
    hist = M.setdefault("h", [])
    if ns["_p"] in (1, 5):
        hist.append(cost(ns["seq"]))
    sx = lambda t: 30 + t * 23
    out = [T("t", 30, 28, f"順序 {' → '.join(seq)}　加權延遲 = {cost(seq)}", 15, "ink", "start", 1)]
    t = 0
    pal = {"A": "blue", "B": "green", "C": "gold", "D": "purple", "E": "muted"}
    out += [P(f"g{x}", [(sx(x), 60), (sx(x), 130)], "line", 1) for x in range(0, 21, 5)] + [T(f"gt{x}", sx(x), 146, x, 11, "muted") for x in range(0, 21, 5)]
    for j in seq:
        e = t + TP[j]
        late = max(0, e - TD[j])
        out += [R("j" + j, sx(t), 66, TP[j] * 23 - 2, 46, pal[j], "acc" if late else "", 1, 6), T("n" + j, sx(t) + TP[j] * 11.5, 86, j, 15, "#fff", "middle", 1),
                T("l" + j, sx(t) + TP[j] * 11.5, 104, f"晚 {late}" if late else "準時", 11, "#fff")]
        t = e
    left = [(k, v - ns.get("k", 0) - (ns["_p"] >= 5)) for k, v in ns["tabu"].items()]
    out.append(T("tl", 30, 176, "禁忌清單：" + ("、".join(f"{a}{b} 剩 {n} 輪" for (a, b), n in left if n > 0) or "空的"), 13, "acc", "start"))
    out += [P("ax", [(40, 200), (40, 370), (500, 370)], "muted", 1.2), T("ay", 500, 208, "每一輪的加權延遲", 11, "muted", "end"), T("axx", 500, 388, "輪數", 11, "muted", "end")]
    top = max(max(hist), 60)
    pts = [(40 + i * 34, 370 - 145 * v / top) for i, v in enumerate(hist)]
    if len(pts) > 1:
        out.append(P("hp", pts, "blue", 2.5))
    b = hist.index(min(hist))
    out += [C(f"h{i}", *p, 5, "acc" if i == b else "blue") for i, p in enumerate(pts)]
    out += [T(f"hv{i}", p[0], p[1] - 10, v, 11, "acc" if i == b else "muted") for i, (p, v) in enumerate(zip(pts, hist))]
    return out


TABU = dict(
    id="tabu", name="禁忌搜尋", en="Tabu Search", year="1986",
    plain="找路時帶一本小冊子，記下剛走過的路，短期內不准走回頭路。就算要先變差，也要離開原地。",
    yes=["排程、排班、路線這類「交換兩個」的問題", "一次改動的影響能很快算出來", "想要比隨機方法更穩定的結果"],
    no=["連續變數不好定義「剛做過的動作」", "需要最佳性證明時，改用 CP-SAT 或 MILP"],
    ug="五張工單排在一台機器上，每輪試著交換相鄰兩張，挑最好的一個，就算比現在差也換。剛換過的兩張，接下來三輪不能再換。",
    grad="禁忌清單避免短循環。例外規則（aspiration）：若能打破歷史最佳紀錄，禁忌也可以破例。清單太短會繞圈，太長會綁手綁腳。",
    phd="Job-shop 的 N5、N6 鄰域只交換關鍵路徑區塊邊界的工序，因為其他交換不會馬上讓完工時間變短。TS/PR、i-TSAB 結合路徑重連，長年是 JSP 標竿的頂尖方法。",
    pro="先用派工規則給好的起點。用增量計算，不要每次重算整張排程。清單長度約 7，或隨機在一個範圍內變動。長時間沒進步時，從菁英解重新開始。",
    lib="# 沒有標準套件，通常自己寫；OR-Tools 的 routing 內建 TABU_SEARCH 選項",
    quiz=dict(q="為什麼連「變差」的交換也要接受？", opts=["程式寫錯了", "不這樣就離不開小坑", "為了省時間"], a=1, why="站在小坑裡，每一步都是上坡。先忍一下往上爬，再用禁忌清單防止滑回來，才能到更低的地方。"),
    code='''
time = {"A": 4, "B": 3, "C": 6, "D": 2, "E": 5}        # 加工時間
due  = {"A": 9, "B": 5, "C": 20, "D": 4, "E": 10}      # 交期
wt   = {"A": 2, "B": 3, "C": 1, "D": 4, "E": 3}        # 重要程度

def cost(seq):                                         # 加權總延遲
    t = total = 0
    for j in seq:
        t += time[j]
        total += wt[j] * max(0, t - due[j])
    return total

seq, tabu = list("CAEBD"), {}
best = seq                                             #@1
for k in range(1, 13):                                 #@2
    moves = []
    for i in range(len(seq) - 1):
        trial = seq[:i] + [seq[i+1], seq[i]] + seq[i+2:]
        pair = tuple(sorted((seq[i], seq[i+1])))
        c = cost(trial)                                #@3
        if tabu.get(pair, 0) <= k or c < cost(best):   # 禁忌，除非破紀錄
            moves.append((c, trial, pair))
    c, seq, pair = min(moves)                          #@4
    tabu[pair] = k + 4                                 #@5
    if c < cost(best):
        best = seq                                     #@6
print("最好的順序：", best, " 加權延遲：", cost(best))
''',
    pseudo=["從一個排程開始，禁忌清單是空的", "重複：", "    試每一種「交換相鄰兩張」，算出結果", "    從不禁忌的交換裡，挑最好的一個（變差也可以）", "    把這一對記進禁忌清單", "    破紀錄就存起來"],
    cap={1: "一開始的順序很糟，加權延遲 {cost(seq)}。橘框是會遲交的工單。", 2: "第 {k} 輪。", 3: "試試交換 {pair[0]} 和 {pair[1]}：加權延遲會是 {c}。", 4: "最好的選擇是交換 {pair[0]} 和 {pair[1]}，換成 {c}。", 5: "{pair[0]}{pair[1]} 記進禁忌清單，接下來三輪不准再換。目前 {c}。", 6: "破紀錄！最好的加權延遲是 {c}。"},
    vars=[("第幾輪 k", "k"), "seq", ("這次交換", "pair"), ("結果 c", "c"), ("最好", "cost(best)")],
    fold=("'k' in globals() and k > 2", {5}),
    view=tabu_view, base=[],
)

JP, JD = [2, 2, 3, 5, 4, 3, 6, 2], [14, 16, 5, 17, 16, 25, 23, 4]
JC = ["blue", "green", "gold", "purple", "muted", "acc", "ink", "bark"]


def job_row(key, seq, y, h, sx=11.6, x0=26, hot=()):
    out, t = [], 0
    for j in seq:
        e = t + JP[j]
        out += [R(f"{key}r{j}", x0 + t * sx, y, JP[j] * sx - 2, h, JC[j], "acc" if j in hot else "", 1 if e <= JD[j] else .55, 4),
                T(f"{key}t{j}", x0 + (t + JP[j] / 2) * sx - 1, y + h / 2 + 5, "ABCDEFGH"[j], 12, "#fff", "middle", 1)]
        t = e
    return out


def mem_view(ns, M):
    pop, cost, p = ns["pop"], ns["cost"], ns["_p"]
    top = M.setdefault("top", max(map(cost, pop)))
    out = [T("h", 180, 22, "每一列是一種加工順序（淡色 = 遲交）", 13, "muted"), T("h2", 440, 22, "加權延遲", 13, "muted")]
    par = (ns.get("pa"), ns.get("pb")) if p == 3 else ()
    for i, s in enumerate(pop):
        y = 34 + i * 33
        c = cost(s)
        out += job_row(f"p{i}", s, y, 24)
        if any(s is q for q in par):
            out.append(R(f"pk{i}", 21, y - 4, 345, 32, "none", "acc", 0, 6))
        out += [R(f"b{i}", 376, y + 4, 92 * c / top, 16, "green", "", .8, 3), T(f"c{i}", 382 + 92 * c / top, y + 17, c, 12, "ink", "start")]
    if p in (3, 4, 5) and "kid" in ns:
        out += [P("sep", [(20, 246), (500, 246)], "line", 1.5), T("kt", 26, 268, "新的孩子", 13, "acc", "start", 1), *job_row("k", ns["kid"], 278, 32, hot=ns["swap"] if p == 4 else ()),
                T("kc", 440, 300, f"加權延遲 {cost(ns['kid'])}", 14, "acc", "middle", 1)]
        tr = M.setdefault("tr", [])
        if p == 3:
            tr.clear()
        if p in (3, 4):
            tr.append(cost(ns["kid"]))
        out.append(T("tr", 26, 344, "練習紀錄：" + " → ".join(map(str, tr)), 13, "ink", "start"))
    return out


MEMETIC = dict(
    id="memetic", name="混合啟發式", en="Memetic / Hybrid Metaheuristics", year="1989",
    plain="族群負責看遠，局部搜尋負責看近：每個孩子出生後，先自己練到最好再加入。",
    yes=["大型排程、車輛路線", "單一方法一直卡住"],
    no=["程式與參數變多，要用消融實驗證明每一塊都有用"],
    ug="八張工單排一台機器，讓加權延遲最小。先像遺傳演算法一樣混合爸媽的順序，再讓孩子不斷試「交換相鄰兩張」，有變好就換，直到換哪裡都沒用。全部 40320 種排法裡，最好的加權延遲是 10。",
    grad="練完的結果直接寫回孩子的基因，叫 Lamarck 式；只用成績、不改基因，叫 Baldwin 式。關鍵是分配計算量：局部搜尋太深，能跑的代數就變少。改用任意兩張交換，鄰域就從 n − 1 種變成 O(n²) 種，這時增量計算很重要。",
    phd="Sudholt（2009）證明局部搜尋的深度與頻率只要稍微改變，執行時間就可能從多項式變成指數。車輛路線的 HGS（Vidal 等，2012）還加上不可行解的懲罰與多樣性管理，是這類方法的代表。",
    pro="常見組合：GA 加禁忌搜尋；或用 MILP 解局部（matheuristic、大鄰域搜尋）。先確認單獨的局部搜尋加上多次重啟就贏不了，再加族群。",
    lib="# PyVRP：車輛路線的混合遺傳搜尋",
    quiz=dict(q="和純遺傳演算法相比，多了哪一步？", opts=["突變", "孩子加入族群前，先用局部搜尋改到不能再好", "淘汰最差的"], a=1,
              why="交配找到有希望的區域，局部搜尋把那個區域挖到底。兩個工作分開做，通常比只靠交配快很多。"),
    code="""
import random
random.seed(47)
time   = [2, 2, 3, 5, 4, 3, 6, 2]                   # 工單 A 到 H 的加工時間
due    = [14, 16, 5, 17, 16, 25, 23, 4]            # 交期
weight = [5, 3, 5, 2, 5, 2, 4, 5]                   # 重要程度

def cost(seq):                                      # 加權總延遲
    t = total = 0
    for j in seq:
        t += time[j]
        total += weight[j] * max(0, t - due[j])
    return total

def cross(pa, pb):                                  # 中段照抄 pa，其他照 pb 的順序補
    i, j = sorted(random.sample(range(9), 2))
    rest = [x for x in pb if x not in pa[i:j]]
    return rest[:i] + pa[i:j] + rest[i:]

pop = [random.sample(range(8), 8) for _ in range(6)]        #@1
for gen in range(1, 13):                            #@2
    pa, pb = random.sample(pop, 2)
    kid = cross(pa, pb)                             #@3
    better = True
    while better:                                   # 局部搜尋：交換相鄰兩張，變好就換
        better = False
        for i in range(7):
            new = kid[:i] + [kid[i+1], kid[i]] + kid[i+2:]
            if cost(new) < cost(kid):
                kid, better, swap = new, True, (new[i], new[i+1])       #@4
    worst = max(pop, key=cost)
    if kid not in pop and cost(kid) < cost(worst):
        pop[pop.index(worst)] = kid                 #@5
    pop = sorted(pop, key=cost)                     #@6
print("最好的順序：", ["ABCDEFGH"[j] for j in pop[0]], " 加權延遲：", cost(pop[0]))
""",
    pseudo=["隨機產生一群順序", "重複每一代：", "    選兩位家長，交配出一個孩子", "    局部搜尋：交換相鄰兩張工單，變好就換，直到不能再好", "    孩子贏過最差的，就取代它", "    依成績排好，進入下一代"],
    cap={1: "隨機產生 6 種加工順序，右邊是加權延遲，越短越好。", 2: "第 {gen} 代開始。", 3: "選出兩位家長（橘框），混合出一個孩子，加權延遲 {cost(kid)}。", 4: "孩子自己練習：交換 {'ABCDEFGH'[swap[0]]} 和 {'ABCDEFGH'[swap[1]]}，加權延遲降到 {cost(kid)}。",
         5: "練到不能再好了。它贏過族群裡最差的，取代牠的位置。", 6: "第 {gen} 代結束，最好的加權延遲是 {cost(pop[0])}。"},
    vars=[("第幾代", "gen"), ("孩子", "' '.join('ABCDEFGH'[j] for j in kid)"), ("孩子的延遲", "cost(kid)"), ("最好", "min(map(cost, pop))"), ("平均", "sum(map(cost, pop)) / len(pop)")],
    fold=("'gen' in globals() and gen > 3", {3, 5, 6}),
    view=mem_view, base=[],
)

LGP = Plane((-4, 4), (-3.2, 3.2), ras, [2, 5, 8, 11, 14, 18, 22, 27], Rm=150)
LGP.base = LGP.base + [T("", 446, 30, "記憶（成功過的設定）", 12, "muted"), T("", 400, 52, "F", 13, "blue", "middle", 1), T("", 470, 52, "CR", 13, "purple", "middle", 1)]


def lsh_view(ns, M):
    X, F_, p = ns["X"], ns["fit"], ns["_p"]
    out = [T("star", *LGP.pt((0, -.1)), "★", 18, "gold")]
    b = int(np.argmin(F_))
    for i in range(4):
        y = 64 + i * 34
        on = p == 3 and i == ns.get("r") or p == 6 and i == (ns["k"] - 1) % 4
        out += [R(f"mk{i}", 372, y - 2, 142, 28, "cream" if on else "none", "", 1 if on else 0, 6)]
        for q, (m, col) in enumerate(((ns["MF"], "blue"), (ns["MCR"], "purple"))):
            out += [R(f"m{q}{i}", 376 + 70 * q, y + 3, 62, 18, "#fff", "line", 1, 4), R(f"v{q}{i}", 376 + 70 * q, y + 3, 62 * float(m[i]), 18, col, "", .75, 4), T(f"t{q}{i}", 407 + 70 * q, y + 17, f"{float(m[i]):.2f}", 11, "ink")]
    out += [T("nt", 446, 236, f"人數：{len(X)}", 15, "acc", "middle", 1), T("ft", 446, 262, f"最好 f = {float(F_.min()):.4f}", 13, "green", "middle", 1)]
    if p in (4, 5):
        i = ns["i"]
        x0 = ns["old"]
        out += [E("ring", *LGP.pt(x0), 13, 13, 0, "acc", ""), A("mv", *LGP.pt(x0), *LGP.pt(ns["u"]), "acc", 2.5)]
        if p == 4:
            out += [C("u", *LGP.pt(ns["u"]), 7, "gold"), P("tb", [LGP.pt(x0), LGP.pt(X[ns["pb"]])], "green", 1.8, "", "5 4")]
    return out + [C(f"p{int(q)}", *LGP.pt(x), 8 if i == b else 6, "acc" if i == b else "ink") for i, (q, x) in enumerate(zip(ns["name"], X))]


LSHADE = dict(
    id="lshade", name="L-SHADE", en="Success-History Adaptive DE", year="2014",
    plain="差分進化加上記憶：記住哪些步伐設定成功過，人數也隨時間慢慢減少。",
    yes=["連續黑盒子，評估次數充足", "不想手調 F 與 CR"],
    no=["評估很貴，只能試幾百次"],
    ug="右邊是一本筆記，記著最近成功的 F（步伐）和 CR（一次改幾個變數）。每個點先從筆記抽一組設定，試著往好的隊友靠過去；成功了，就把設定寫回筆記。人數從 18 個慢慢減到 4 個。",
    grad="變異用 current-to-pbest/1：v = xᵢ + F(x_pbest − xᵢ) + F(x_r1 − x_r2)。F 從柯西分布抽，長尾可避免步伐太早變小；CR 從常態分布抽。記憶用改善量加權的 Lehmer 平均更新，會偏向較大的 F。",
    phd="族群線性縮減把前期的探索換成後期的收斂，等於內建計算預算，所以必須事先知道總評估次數。它贏得 CEC 2014 競賽，jSO、LSHADE-cnEpSin 等都以它為底。收斂理論仍然很少，大多靠實驗支持。",
    pro="它是 CEC 競賽的常用底座。論文宣稱新方法更強時，先看有沒有和它比。常用起點：初始人數約 18 × 維度，最後剩 4 個，前 11% 當 pbest。",
    lib="# pip install mealpy 或 pyade-python 有實作",
    quiz=dict(q="為什麼人數要慢慢減少？", opts=["省記憶體", "前期多人才看得廣，後期把次數集中在最好的地方", "避免太多點重疊"], a=1,
              why="總評估次數固定。後期人少，每個點就能分到更多代數，收斂得更準。"),
    code="""
import numpy as np
rng = np.random.default_rng(3)

def f(p):                                       # 坑坑洞洞的地形，最低點在 (0, 0)
    return 10 + p @ p - 5 * np.cos(2 * np.pi * p / 1.6).sum()

lo, hi, N0, gens = np.array([-4, -3]), np.array([4, 3]), 18, 40
X = rng.uniform(lo, hi, (N0, 2))
fit, name = np.array([f(p) for p in X]), np.arange(N0)
MF, MCR = np.full(4, 0.5), np.full(4, 0.5)      #@1
for k in range(1, gens + 1):                    #@2
    good, gain = [], []
    Xn, fn = X.copy(), fit.copy()
    for i in range(len(X)):
        r = int(rng.integers(4))
        F = np.clip(MF[r] + 0.1 * np.tan(np.pi * (rng.random() - 0.5)), 0.05, 1)
        CR = np.clip(rng.normal(MCR[r], 0.1), 0, 1)       #@3
        pb = int(rng.choice(np.argsort(fit)[:max(2, len(X) // 9)]))
        a, b = rng.choice([j for j in range(len(X)) if j != i], 2, replace=False)
        v = X[i] + F * (X[pb] - X[i]) + F * (X[a] - X[b])
        mask = rng.random(2) < CR
        mask[rng.integers(2)] = True
        old, u = X[i], np.clip(np.where(mask, v, X[i]), lo, hi)      #@4
        if f(u) < fit[i]:
            Xn[i], fn[i] = u, f(u)
            good.append((F, CR))
            gain.append(fit[i] - fn[i])         #@5
    X, fit = Xn, fn
    if good:                                    # 改善越多的設定，權重越大
        w, (Fs, CRs) = np.array(gain) / sum(gain), np.array(good).T
        MF[(k - 1) % 4] = (w @ Fs**2) / (w @ Fs)
        MCR[(k - 1) % 4] = (w @ CRs**2) / max(w @ CRs, 1e-9)         #@6
    N = round(N0 - (N0 - 4) * k / gens)
    keep = np.sort(np.argsort(fit)[:N])
    X, fit, name = X[keep], fit[keep], name[keep]         #@7
print("最好的點：", X[fit.argmin()].round(4), " f =", round(fit.min(), 6))
""",
    pseudo=["隨機撒 18 個點；記憶裡的 F、CR 都先填 0.5", "重複每一代，輪流處理每個點 i：", "    從記憶抽一格，產生自己的 F 和 CR", "    往前幾名的隊友靠，再加上兩個隊友的差，混合成 u", "    u 比較好就取代，並記下這組 F、CR", "    用成功的設定更新記憶的一格", "    人數減少：最差的退場"],
    cap={1: "撒 18 個點，和差分進化同一個地形。右邊的筆記還是預設值 0.5。", 2: "第 {k} 代開始，現在有 {len(X)} 個點。", 3: "第 {i + 1} 個點抽到筆記第 {r + 1} 格，得到 F = {F:.2f}、CR = {CR:.2f}。", 4: "橘圈的點往好的隊友（綠虛線）靠，再加上隊友的差，試試黃點，高度 {f(u):.2f}。", 5: "比原本好，記下這組設定，等這一代結束再一起搬。",
         6: "這一代有 {len(good)} 次成功，更新筆記第 {(k - 1) % 4 + 1} 格。", 7: "第 {k} 代結束，剩 {len(X)} 個點，最好的高度 {fit.min():.5f}。"},
    vars=[("第幾代", "k"), ("人數", "len(X)"), "F", "CR", ("成功次數", "len(good)"), ("最好", "fit.min()")],
    fold=("'k' in globals() and (k > 3 or (_p in (3, 4, 5) and (k > 1 or i > 3)))", {7}),
    view=lsh_view, base=LGP.base,
)

ZP = Plane((0, 1.05), (0, 5), xl="目標一 f₁（越左越好）", yl="目標二 f₂（越下越好）")
ZP.base = [P("", [ZP.pt((x, 1 - math.sqrt(x))) for x in np.linspace(0, 1, 41)], "gold", 3)] + ZP.base


def nsga_view(ns, M):
    P_ = ns["U"] if ns["_p"] in (3, 4) else ns["P"]
    Fv = [ns["f"](p) for p in P_]
    out = [T("pf", *ZP.pt((.78, .75)), "真正的 Pareto 前緣", 12, "gold")]
    fr = ns.get("fronts") if ns["_p"] == 4 else None
    col = {}
    if fr:
        for r, g in enumerate(fr):
            for i in g:
                col[i] = ["acc", "blue", "green", "purple"][r] if r < 4 else "line"
        out.append(P("f0", [ZP.pt(Fv[i]) for i in sorted(fr[0], key=lambda i: Fv[i][0])], "acc", 1.8))
    elif ns["_p"] in (1, 5, 2):
        nd = [i for i in range(len(Fv)) if not any(ns["dominates"](Fv[j], Fv[i]) for j in range(len(Fv)))]
        col = {i: "acc" for i in nd}
        out.append(P("f0", [ZP.pt(Fv[i]) for i in sorted(nd, key=lambda i: Fv[i][0])], "acc", 1.8))
    if ns["_p"] == 3:
        col = {i: "ink" if i < len(ns["P"]) else "green" for i in range(len(Fv))}
    return out + [C(f"p{i}", *ZP.pt(v), 6, col.get(i, "ink")) for i, v in enumerate(Fv)]


NSGA = dict(
    id="nsga2", name="NSGA-II", en="Multi-objective GA", year="2002",
    plain="買手機又要便宜又要好用，沒有唯一答案。它給你一整排選擇：每一支都沒有別支能「兩樣都贏」。",
    yes=["兩到三個互相衝突的目標", "想看整條取捨曲線再決定", "目標是黑盒子或不平滑"],
    no=["目標超過三個時，幾乎沒人能支配誰，改用 NSGA-III", "模型是 MILP 時，用 ε-constraint 更精確"],
    ug="如果 A 兩個目標都不輸 B，而且至少一個贏，就說 A 支配 B。沒被任何人支配的，就是第一層（橘色），優先留下。",
    grad="先比層級，同一層再比擁擠距離：周圍越空的越優先，讓解散得均勻。排序成本 O(MN²)。品質常用超體積（hypervolume）衡量。",
    phd="擁擠距離在三個以上目標時失效，已有執行時間下界證明（Zheng–Doerr，2024）。替代方案有分解法 MOEA/D、指標式 SMS-EMOA 與參考點式 NSGA-III。",
    pro="給主管看時不要丟整條曲線：標出膝點（再省一點就要付出很多的地方）和兩個極端，三個選項就夠討論。族群至少 100，跑多次合併前緣。",
    lib='from pymoo.algorithms.moo.nsga2 import NSGA2; minimize(problem, NSGA2(pop_size=100), ("n_gen", 200))',
    quiz=dict(q="方案 A（成本 3、延遲 5），方案 B（成本 4、延遲 2），誰支配誰？", opts=["A 支配 B", "B 支配 A", "互相不支配"], a=2, why="A 成本贏、延遲輸，兩邊各有勝負，所以都會留在選單上，由人決定。"),
    code='''
import numpy as np
rng = np.random.default_rng(2)

def f(p):                                   # 兩個都要越小越好
    g = 1 + 4 * p[1]
    return p[0], g * (1 - np.sqrt(p[0] / g))

def dominates(a, b):                        # a 兩個都不輸，而且不完全一樣
    return a[0] <= b[0] and a[1] <= b[1] and tuple(a) != tuple(b)

def sort_fronts(F):                         # 一層一層剝：沒被支配的先剝下來
    left, fronts = set(range(len(F))), []
    while left:
        top = [i for i in left if not any(dominates(F[j], F[i]) for j in left)]
        fronts.append(top)
        left -= set(top)
    return fronts

def crowding(F, front):                     # 左右鄰居離得越遠，分數越高
    s = sorted(front, key=lambda i: F[i][0])
    d = {s[0]: np.inf, s[-1]: np.inf}
    for a, i, b in zip(s, s[1:], s[2:]):
        d[i] = abs(F[a][0] - F[b][0]) + abs(F[a][1] - F[b][1])
    return d

N = 16
P = rng.random((N, 2))                                  #@1
for gen in range(1, 31):                                #@2
    pa, pb = P[rng.integers(N, size=N)], P[rng.integers(N, size=N)]
    t = rng.random((N, 1))
    kids = t * pa + (1 - t) * pb + rng.normal(0, 0.08, (N, 2))
    U = np.vstack([P, np.clip(kids, 0, 1)])             #@3
    F = [f(p) for p in U]
    fronts = sort_fronts(F)                             #@4
    keep = []
    for front in fronts:
        d = crowding(F, front)
        keep += sorted(front, key=lambda i: -d[i])
    P = U[keep[:N]]                                     #@5
print("第一層有幾個：", len(sort_fronts([f(p) for p in P])[0]))
''',
    pseudo=["隨機產生一群方案", "重複每一代：", "    交配加突變，和爸媽合併成 2N 個", "    分層：沒被支配的是第一層，拿掉後再找第二層…", "    依層級、再依「周圍夠不夠空」，留下 N 個"],
    cap={1: "每個點是一個方案。黃線是理論上最好的取捨。橘點是目前沒被支配的。", 2: "第 {gen} 代開始。", 3: "生出 16 個孩子（綠點），和爸媽放在一起比。", 4: "分成 {len(fronts)} 層。橘色是第一層，共 {len(fronts[0])} 個。", 5: "第 {gen} 代留下 16 個，越來越靠近黃線。"},
    vars=[("第幾代", "gen"), ("層數", "len(fronts)"), ("第一層個數", "len(fronts[0])")],
    fold=("'gen' in globals() and gen > 2", {5}),
    view=nsga_view, base=ZP.base,
)


def q_view(ns, M):
    Q, s, x0, y0 = ns["Q"], 88, 40, 44
    out = [T("ep", 40, 26, f"第 {ns.get('ep', 0)} 回合", 15, "ink", "start", 1), T("lg", 480, 26, "箭頭 = 目前認為最好的走法", 12, "muted", "end")]
    top = max(1e-9, max(Q.values()))
    for r in range(4):
        for c in range(5):
            wall, goal = (r, c) in ns["walls"], (r, c) == ns["goal"]
            qs = [Q[(r, c), a] for a in range(4)]
            v = max(qs)
            out.append(R(f"c{r}{c}", x0 + c * s + 2, y0 + r * s + 2, s - 4, s - 4, "ink" if wall else "gold" if goal else "#fff", "line", 1, 8))
            if not wall and not goal:
                if v > 0:
                    out.append(R(f"h{r}{c}", x0 + c * s + 2, y0 + r * s + 2, s - 4, s - 4, "green", "", round(.08 + .6 * v / top, 2), 8))
                    dx, dy = [(0, -1), (1, 0), (0, 1), (-1, 0)][qs.index(v)]
                    cx, cy = x0 + c * s + s / 2, y0 + r * s + s / 2 - 6
                    out.append(A(f"a{r}{c}", cx - dx * 13, cy - dy * 13, cx + dx * 15, cy + dy * 15, "green", 3))
                    out.append(T(f"v{r}{c}", x0 + c * s + s / 2, y0 + r * s + s - 12, f"{v:.2f}", 12, "ink"))
            if goal:
                out.append(T("goal", x0 + c * s + s / 2, y0 + r * s + 52, "終點", 16, "#fff", "middle", 1))
    if "s" in ns:
        p = ns["s2"] if ns["_p"] == 4 else ns["s"]
        out.append(C("me", x0 + p[1] * s + s / 2, y0 + p[0] * s + s / 2, 13, "acc"))
    return out


QL = dict(
    id="qlearn", name="強化學習", en="Q-Learning", year="1989",
    plain="小狗學走迷宮：一開始亂走，碰到獎勵才知道剛剛那步不錯。經驗會從終點一格一格往回傳。",
    yes=["一連串的決定，前面會影響後面", "沒有公式，但有模擬器可以練習", "上線時要馬上做決定，來不及求解"],
    no=["規則寫得清楚的靜態問題，solver 更準更快", "沒有模擬器、試錯又很貴"],
    ug="Q 是一張「在這格、往這邊走有多好」的表。走一步後，用「拿到的獎勵 + 下一格最好的分數 × 0.9」來修正這一格。",
    grad="Q-learning 是貝爾曼最優方程式的隨機逼近。每個狀態動作都被無限次拜訪、學習率滿足 Σα = ∞、Σα² < ∞ 時，機率 1 收斂（Watkins–Dayan，1992）。",
    phd="函數逼近、自舉、異策略三者同時出現時可能發散（deadly triad）。用在組合最佳化時，常學「建構規則」或求解器的分支策略；跨規模、跨分布的泛化是主要難題。",
    pro="派工場景先拿 EDD、SPT 當基準，RL 要能穩定贏過它們才值得維護。獎勵設計要小心，模型會鑽漏洞。上線前保留可行性檢查與規則備援。",
    lib='from stable_baselines3 import PPO; PPO("MlpPolicy", env).learn(100_000)',
    quiz=dict(q="第一回合走到終點前，表格為什麼幾乎都是 0？", opts=["程式有錯", "只有終點有獎勵，還沒碰到就沒有東西可以學", "學習率太大"], a=1, why="獎勵只在終點。第一次碰到時，只有終點旁邊那格會被更新，之後才一格一格往回傳。"),
    code='''
import random
random.seed(1)
walls, goal = {(1, 1), (1, 3), (2, 1)}, (0, 4)
move = [(-1, 0), (0, 1), (1, 0), (0, -1)]              # 上、右、下、左

def step(s, a):                                        # 環境：走一步，回傳新位置和獎勵
    r, c = s[0] + move[a][0], s[1] + move[a][1]
    if not (0 <= r < 4 and 0 <= c < 5) or (r, c) in walls:
        r, c = s                                       # 撞牆就留在原地
    return (r, c), 1.0 if (r, c) == goal else 0.0

Q = {((r, c), a): 0.0 for r in range(4) for c in range(5) for a in range(4)}   #@1
for ep in range(1, 41):
    s = (3, 0)                                         #@2
    while s != goal:
        qs = [Q[s, a] for a in range(4)]
        greedy = [a for a in range(4) if qs[a] == max(qs)]
        a = random.randrange(4) if random.random() < 0.2 else random.choice(greedy)   #@3
        s2, reward = step(s, a)                        #@4
        target = reward + 0.9 * max(Q[s2, b] for b in range(4))
        Q[s, a] += 0.5 * (target - Q[s, a])            #@5
        s = s2
    last = ep                                          #@6
print("起點的分數：", round(max(Q[(3, 0), a] for a in range(4)), 3))
''',
    pseudo=["Q 表全部填 0", "重複每一回合：回到起點", "    八成選目前分數最高的方向，兩成亂走", "    走一步，看到新位置和獎勵", "    分數往「獎勵 + 0.9 × 下一格最高分」靠近一半", "    走到終點，這回合結束"],
    cap={1: "黑色是牆，黃色是終點。什麼都還不會，所有分數都是 0。", 2: "第 {ep} 回合，回到左下角的起點。", 3: "選擇往「{'上右下左'[a]}」走。", 4: lambda n: "走到終點，拿到 1 分！" if n["reward"] else ("撞到牆，留在原地。" if n["s2"] == n["s"] else f"走到第 {n['s2'][0]} 列、第 {n['s2'][1]} 欄，沒有獎勵。"), 5: "修正這一步的分數：Q = {Q[s,a]:.3f}。", 6: "第 {ep} 回合結束。分數從終點往回傳得更遠了。"},
    vars=[("第幾回合", "ep"), ("位置 s", "s"), ("動作 a", "'上右下左'[a]"), "reward", ("Q[s, a]", "Q[s, a]")],
    fold=("'s' in globals() and not (ep == 1 and len(M.setdefault('n', [])) < 1 and (M.setdefault('k', []).append(1) or len(M['k']) < 14)) and not (ep == 1 and 'reward' in globals() and reward)", {6}),
    view=q_view, base=[],
)

NODES = [NM, PATTERN, POWELL, BO, TPE, GA, DE, CMA, PSO, ACO, FIRE, GWO, SA, TABU, MEMETIC, LSHADE, NSGA, QL]
