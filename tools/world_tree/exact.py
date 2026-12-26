"""主幹二：結構特殊，可以精確求解。"""
import math

import numpy as np

from .viz import C, P, Plane, R, T, clip_poly, graph

LA = np.array([[1, 1], [1, 3], [1, 0], [-1, 0], [0, -1]], float)
Lb = np.array([4, 6, 3, 0, 0], float)
SP = Plane((-.4, 4.4), (-.4, 2.6))
SPOLY = clip_poly(LA, Lb, (-1, 9, -1, 9))
SP.base = [P("", SP.pts(SPOLY), "blue", 2, "blue", "", .16)] + SP.base


def simplex_view(ns, M):
    h = M.setdefault("h", [])
    T_, basis = ns["T"], ns["basis"]
    p = [0.0, 0.0]
    for i, j in enumerate(basis):
        if j < 2:
            p[j] = float(T_[i][-1])
    if ns["_p"] in (1, 5) and (not h or h[-1] != p):
        h.append(p)
    c = 3 * h[-1][0] + 2 * h[-1][1]
    out = [P("obj", SP.pts([(-1, (c + 3) / 2), (5, (c - 15) / 2)]), "gold", 2, "", "6 4")]
    if len(h) > 1:
        out.append(P("path", SP.pts(h), "acc", 4))
    out += [C(f"v{i}", *SP.pt(q), 5, "blue") for i, q in enumerate(SPOLY)]
    out.append(C("now", *SP.pt(h[-1]), 9, "acc"))
    out.append(T("z", SP.X(3.35), SP.Y(2.35), f"目標值 = {c:g}", 15, "gold", "middle", 1))
    return out


SNAME = ["x", "y", "s₁", "s₂", "s₃"]
SIMPLEX = dict(
    id="simplex", name="單純形法", en="Simplex Method", year="1947", lesson="lp-vertex.html",
    plain="最好的答案一定在牆角。站在一個牆角，沿著會變好的牆邊走到下一個牆角，直到沒有更好的邊。",
    yes=["目標和限制都是線性", "同一個模型要改一點、重解很多次", "想知道影子價格（多一小時產能值多少）"],
    no=["變數必須是整數時，要搭配分支定界", "超大型 LP，內點法或 PDLP 可能更快"],
    ug="產品 x 每件賺 3 元、y 賺 2 元，各種資源有上限。從「什麼都不做」開始，每次挑最賺的產品增加到不能再加。",
    grad="每個頂點對應一組基底。檢驗數（reduced cost）全部不為負時就是最佳解，這正是對偶可行的條件，最後一列也直接給出影子價格。",
    phd="Klee–Minty（1972）證明常見的換基規則最壞要指數步。平滑分析（Spielman–Teng，2004）說明為什麼實務上很快。有沒有多項式的換基規則，至今未解。",
    pro="改了右手邊（產能）後，用對偶單純形從舊基底熱啟動，常常幾步就好。Gurobi 用 Method=1 指定。數值不穩時，先檢查係數大小是否差超過 10⁶ 倍。",
    lib='scipy.optimize.linprog(-c, A_ub=A, b_ub=b, method="highs-ds")',
    quiz=dict(q="怎麼知道可以停了？", opts=["走過所有頂點", "最後一列（檢驗數）沒有負數", "走了 5 步"], a=1, why="負數代表「增加這個變數還能多賺」。沒有負數，就沒有能變好的方向。"),
    code='''
import numpy as np
# 最大化 3x + 2y；限制 x+y ≤ 4、x+3y ≤ 6、x ≤ 3（右邊三欄是鬆弛變數）
T = np.array([[ 1,  1, 1, 0, 0, 4],
              [ 1,  3, 0, 1, 0, 6],
              [ 1,  0, 0, 0, 1, 3],
              [-3, -2, 0, 0, 0, 0]], float)
basis = [2, 3, 4]                                #@1
while T[-1, :-1].min() < -1e-9:                  #@2
    j = int(T[-1, :-1].argmin())                 #@3
    ratio = [r[-1] / r[j] if r[j] > 1e-9 else np.inf for r in T[:-1]]
    i = int(np.argmin(ratio))                    #@4
    T[i] /= T[i, j]
    for r in range(len(T)):
        if r != i:
            T[r] -= T[r, j] * T[i]
    basis[i] = j                                 #@5
print("目標值：", T[-1, -1], " 基底：", basis)
''',
    pseudo=["從頂點 (0, 0) 開始，列出單純形表", "重複，只要最後一列還有負數：", "    進基：挑最負的那一欄 j（最賺）", "    出基：算比值，挑最小的那一列 i（最先用完的資源）", "    換基：做列運算，走到相鄰頂點"],
    cap={1: "站在 (0, 0)，什麼都沒做，目標值 0。", 2: "最後一列還有負數，代表還能變好。", 3: lambda n: f"增加 {SNAME[n['j']]} 最划算：每多 1 單位，目標多 {-n['T'][-1][n['j']]:g}。",
         4: lambda n: f"能加多少？三個資源的比值是 {fmtr(n['ratio'])}，第 {n['i']+1} 個最先用完。", 5: lambda n: f"走到相鄰的頂點，目標值變成 {n['T'][-1][-1]:g}。"},
    vars=[("進基 j", "j"), ("比值", "ratio"), ("出基列 i", "i"), "basis", ("檢驗數", "T[-1, :-1]"), ("目標值", "T[-1, -1]")],
    view=simplex_view, base=SP.base,
)


def fmtr(r):
    return "、".join("不受限" if v == np.inf else f"{v:g}" for v in r)


QA = np.array([[1, -2], [-1, -2], [-1, 2], [1, 0], [0, 1]], float)
Qb = np.array([-2, -6, -2, 0, 0], float)
QP_ = Plane((-.5, 4.5), (-.5, 3), lambda x, y: (x - 1) ** 2 + (y - 2.5) ** 2, [.08, .4, 1, 2, 3.4, 5.2, 7.6, 10.5])
QPOLY = clip_poly(-QA, -Qb, (-1, 9, -1, 9))
QP_.base = [P("", QP_.pts(QPOLY), "green", 2, "green", "", .13)] + QP_.base


def qp_view(ns, M):
    h = M.setdefault("h", [])
    x = tuple(map(float, ns["x"]))
    if not h or np.hypot(h[-1][0] - x[0], h[-1][1] - x[1]) > 1e-9:
        h.append(x)
    out = [T("star", *QP_.pt((1, 2.4)), "★", 18, "gold")]
    for i in ns["W"]:
        a, b = QA[i], Qb[i]
        d = np.array([-a[1], a[0]]); q = a * b / (a @ a)
        out.append(P(f"w{i}", QP_.pts([q - 9 * d, q + 9 * d]), "acc", 2.5, "", "7 5"))
    if len(h) > 1:
        out.append(P("path", QP_.pts(h), "ink", 2.5))
    if ns["_p"] == 3:
        out.append(C("aim", *QP_.pt(ns["x"] + ns["p"]), 6, "gold"))
    return out + [C("now", *QP_.pt(x), 8, "ink")]


QP = dict(
    id="qp", name="二次規劃", en="QP: Active-Set Method", year="1950 年代",
    plain="想走到碗底，但有圍牆。先猜「現在貼著哪幾面牆」，沿著牆走；發現某面牆其實在拉住你，就放開它。",
    yes=["目標是二次式、限制是線性", "投資組合（報酬與風險）", "控制問題每 0.01 秒要重解一次，可以熱啟動"],
    no=["二次項不是凸的，問題會變成 NP-hard", "限制上萬條時，內點法通常比較快"],
    ug="橘色虛線是「目前貼著的牆」。每輪在這些牆上找最低點：走得到就走過去；中途撞牆，就把那面牆也算進來。",
    grad="每輪解一個等式限制的 KKT 方程組。乘子 λ 全部不為負時滿足 KKT 條件；問題是凸的，所以就是全域最佳。λ 為負表示放開那條限制會更好。",
    phd="活動集法最壞是指數步，和單純形法同源。參數化活動集（qpOASES）沿著同倫路徑移動，讓相鄰問題只需改動幾條限制。",
    pro="Q 必須半正定：共變異矩陣估計不良時會出現小的負特徵值，加上 1e-8·I 就能解。Gurobi 遇到非凸 QP 會改用空間分支，時間差很多，要留意。",
    lib="import cvxpy as cp; cp.Problem(cp.Minimize(cp.quad_form(x, Q) + q @ x), [A @ x <= b]).solve()",
    quiz=dict(q="某面牆的乘子 λ 是負的，代表什麼？", opts=["這面牆擋住了更好的方向，要留著", "不需要貼著這面牆，放開會更好", "模型寫錯了"], a=1, why="λ 為負代表：離開牆、往可行範圍內走，目標反而會變低。所以把它從名單移除。"),
    code='''
import numpy as np
# 最小化 (x−1)² + (y−2.5)²，限制 A x ≥ b
A = np.array([[1, -2], [-1, -2], [-1, 2], [1, 0], [0, 1]], float)
b = np.array([-2, -6, -2, 0, 0], float)
goal = np.array([1, 2.5])

x, W = np.array([2.0, 0.0]), [2, 4]              #@1
while True:
    n = len(W)
    K = np.block([[2*np.eye(2), -A[W].T], [A[W], np.zeros((n, n))]])
    sol = np.linalg.solve(K, np.r_[-2 * (x - goal), np.zeros(n)])   #@2
    p, lam = sol[:2], sol[2:]                    #@3
    if np.linalg.norm(p) < 1e-9:
        if n == 0 or lam.min() >= 0:
            break
        W.pop(int(lam.argmin()))                 #@4
        continue
    hit = [i for i in range(5) if i not in W and A[i] @ p < -1e-9]
    step = {i: (b[i] - A[i] @ x) / (A[i] @ p) for i in hit}
    a = min([1.0, *step.values()])
    x = x + a * p                                #@5
    if a < 1:
        W.append(min(step, key=step.get))        #@6
print("解：", x, " 貼著的牆：", W)
''',
    pseudo=["從可行點 x 開始，W = 目前貼著的牆", "重複：解 KKT 方程組（只考慮 W 裡的牆）", "    得到移動方向 p 與每面牆的乘子 λ", "    p = 0：λ 都不為負就結束，否則放開 λ 最負的牆", "    p ≠ 0：x ← x + a × p，走到底或走到撞牆", "    撞牆了：把那面牆加進 W"],
    cap={1: "從 (2, 0) 開始，貼著兩面牆（橘色虛線）。星星是沒有限制時的最低點。", 2: "只看目前貼著的 {n} 面牆，解一次方程組。", 3: "方向 p = ({p[0]:.2f}, {p[1]:.2f})，乘子 λ = {fmt(lam)}。黃點是想去的地方。",
         4: "走不動了，但有一面牆的 λ 是負的：放開它。剩下 {len(W)} 面牆。", 5: "移動到 ({x[0]:.2f}, {x[1]:.2f})，走了全程的 {a:.0%}。", 6: "中途撞到新的牆，把它加進名單。"},
    vars=["x", ("貼著的牆 W", "W"), "p", ("λ", "lam"), "a"],
    view=qp_view, base=QP_.base,
)

# ── 分支定界：4 件物品的 0/1 背包
BV, BW = [40, 42, 25, 12], [4, 7, 5, 3]


def bnb_view(ns, M):
    seen = M.setdefault("n", {})
    now = ns.get("fix")
    if now is not None and ns["_p"] in (3, 4, 5, 6):
        now = tuple(now)
        d = seen.setdefault(now, {"s": "soft", "t": ""})
        if ns["_p"] in (4, 5, 6):
            d["t"] = "不可行" if ns["ub"] < 0 else f"≤ {ns['ub']:.0f}" if ns["ub"] % 1 < 1e-9 else f"≤ {ns['ub']:.1f}"
        if ns["_p"] == 4 and ns["_in"]:
            d["s"] = "line"
        if ns["_p"] == 5:
            M["best"] = now
        if ns["_p"] == 6:
            d["s"] = "cream"
    elif now is not None:
        now = tuple(now)
    pos = lambda f: (260 + sum((1 if b == 0 else -1) * (120, 66, 48, 34)[i] for i, b in enumerate(f)), 48 + 82 * len(f))
    out = []
    for f in seen:
        if f:
            a, b = pos(f[:-1]), pos(f)
            out += [P("e" + str(f), [a, b], "muted", 1.6), T("k" + str(f), (a[0] + b[0]) / 2 + (-14 if f[-1] else 14), (a[1] + b[1]) / 2 + 2, f"{'拿' if f[-1] else '不拿'}{len(f)}", 11, "muted")]
    for f, d in seen.items():
        x, y = pos(f)
        best = f == M.get("best")
        out += [R("n" + str(f), x - 29, y - 14, 58, 28, "green" if best else d["s"], "acc" if f == now else "ink", 1, 8),
                T("t" + str(f), x, y + 5, d["t"] or "?", 13, "#fff" if best else "muted" if d["s"] == "line" else "ink", "middle", 1)]
    return out + [T("inc", 14, 24, f"目前最好：{ns.get('best', 0)}", 15, "green", "start", 1)]


BNB = dict(
    id="bnb", name="分支定界", en="Branch and Bound", year="1960",
    plain="找最好的餐廳：如果某條街「最好也只有 3 星」，而你手上已經有 4 星，整條街都不用逛了。",
    yes=["有整數或「要不要」的決策", "需要證明答案真的最好", "想隨時知道離最佳解還差多少（gap）"],
    no=["界限太鬆時，剪不掉，樹會爆炸", "只要快速拿到還不錯的解，啟發式更快"],
    ug="背包限重 10，四件東西選哪些最值錢？每一層決定一件「拿或不拿」。先算這條路「最樂觀能賺多少」，比不過手上的答案就剪掉。",
    grad="界限來自鬆弛：允許最後一件切開來拿，解出來一定不輸整數解。鬆弛越緊，剪枝越多，所以建模的緊度比電腦速度更重要。",
    phd="選節點、選分支變數沒有理論上的最佳規則。strong branching 樹小但每步貴；現代求解器用 reliability branching，也有研究用圖神經網路模仿它。",
    pro="先看 log 裡是哪一邊卡住。上界不動就加強模型（valid inequality、縮小 Big-M）；找不到好解就給 MIP start。常把 MIPGap 設在 1% 就停。",
    lib="scipy.optimize.milp(-v, constraints=LinearConstraint([w], ub=10), integrality=1, bounds=Bounds(0, 1))",
    quiz=dict(q="一個分支的上界是 60，手上最好的答案是 65，該怎麼做？", opts=["繼續往下找", "剪掉", "把上界改成 65"], a=1, why="上界是「最樂觀」的估計。最樂觀都只有 60，不可能贏過 65。"),
    code='''
value, weight, cap = [40, 42, 25, 12], [4, 7, 5, 3], 10   # 已依「價值÷重量」排好

def bound(fix):                       # 允許切開最後一件，算最樂觀的總價值
    room = cap - sum(w for w, f in zip(weight, fix) if f)
    total = sum(v for v, f in zip(value, fix) if f)
    if room < 0:
        return -1
    for v, w in list(zip(value, weight))[len(fix):]:
        take = min(1, room / w)
        total, room = total + take * v, room - take * w
    return total

best, answer = 0, None                #@1
stack = [[]]                          #@2
while stack:
    fix = stack.pop()                 #@3
    ub = bound(fix)
    if ub <= best:                    #@4
        continue
    if len(fix) == len(value):
        best, answer = round(ub), fix     #@5
    else:
        stack += [fix + [0], fix + [1]]   #@6
print("最佳總價值：", best, " 選法：", answer)
''',
    pseudo=["目前最好 best ← 0", "待辦清單放進「什麼都還沒決定」", "重複：取出一個節點", "    算上界；上界 ≤ best 就剪掉", "    全部決定好了：更新 best", "    還沒決定完：分成「不拿」和「拿」兩支"],
    cap={1: "四件物品，價值 40、42、25、12，重量 4、7、5、3，背包限重 10。", 2: "從樹根開始。", 3: lambda n: "取出節點：" + ("還沒決定任何一件。" if not n["fix"] else "、".join(f"{'拿' if b else '不拿'} {i+1} 號" for i, b in enumerate(n["fix"])) + "。"),
         4: lambda n: ("超過限重，剪掉。" if n["ub"] < 0 else f"最樂觀也只有 {n['ub']:.1f}，贏不了 {n['best']}，剪掉。") if n["_in"] else f"最樂觀能到 {n['ub']:.1f}，比目前的 {n['best']} 好，繼續。",
         5: "四件都決定了，而且更好！best 更新成 {best}。", 6: "再決定下一件：分成兩支。"},
    vars=[("已決定 fix", "fix"), ("上界 ub", "ub"), "best", ("待辦數量", "len(stack)")],
    view=bnb_view, base=[],
)

# ── 割平面
def cut_setup(A, b, c, xr, yr):
    pl = Plane(xr, yr)
    A, b = np.array(A, float), np.array(b, float)
    A2, b2 = np.vstack([A, [[-1, 0], [0, -1]]]), np.r_[b, 0, 0]
    pts = [(x, y) for x in range(int(xr[1]) + 1) for y in range(int(yr[1]) + 1)]
    ok = [p for p in pts if all(A2 @ np.array(p) <= b2 + 1e-9)]
    pl.base = pl.base + [C("", *pl.pt(p), 5, "ink" if p in ok else "line") for p in pts]
    return pl


CP_ = cut_setup([[4, 6], [6, -1]], [23, 27], None, (-.4, 5.4), (-.4, 4.4))


def cut_view(ns, M):
    A2 = np.vstack([ns["A"], [[-1, 0], [0, -1]]])
    b2 = np.r_[ns["b"], 0, 0]
    out = [P("poly", CP_.pts(clip_poly(A2, b2, (-1, 9, -1, 9))), "blue", 2, "blue", "", .16)]
    if ns["_p"] == 4 and "a" in ns:
        a, r = ns["a"], ns["r"]
        d = np.array([-a[1], a[0]]); q = a * r / (a @ a)
        out.append(P("cut", CP_.pts([q - 9 * d, q + 9 * d]), "acc", 3, "", "7 5"))
    if "x" in ns:
        out += [C("now", *CP_.pt(ns["x"]), 8, "acc")]
    return out


CUT = dict(
    id="cut", name="割平面", en="Cutting Planes (Chvátal–Gomory)", year="1958",
    plain="雕刻：石塊裡藏著答案。每一刀都切掉一塊「沒有整數點」的廢料，直到最好的角落剛好是整數。",
    yes=["整數規劃的 LP 解老是帶小數", "分支定界的界限太鬆", "問題有已知的好切面（例如子迴路消除）"],
    no=["單獨使用時收斂慢、數值容易不穩", "加太多刀，LP 會變大變慢"],
    ug="黑點是可行的整數解。LP 只看藍色區域，最好的角落常常不是整數。加一條新限制切掉那個角，但不能切到任何黑點。",
    grad="把原限制用非負權重 u 相加，左邊係數往下取整（因為 x ≥ 0），左邊就是整數，所以右邊也能往下取整。這叫 Chvátal–Gomory 割。",
    phd="Chvátal 證明有限輪就能得到整數凸包，但輪數（Chvátal rank）可能很大，只有兩個變數時也可以任意大。判斷一點是否能被 CG 割分離是 NP-hard（Eisenbrand，1999）。",
    pro="求解器會自動加割，用 Cuts 參數控制強度。值得自己寫的是問題專屬的割：用 callback 的 lazy constraint，只在違反時才加。",
    lib="model.Params.Cuts = 2   # Gurobi：加強割平面",
    quiz=dict(q="一條合格的割，絕對不可以做什麼？", opts=["切掉目前的 LP 解", "切掉任何可行的整數點", "切掉藍色區域"], a=1, why="割的目的就是切掉帶小數的 LP 解，但只要切掉一個整數點，就可能切掉真正的答案。"),
    code='''
import numpy as np
from itertools import product
from scipy.optimize import linprog

c = np.array([3, 4])                              # 最大化 3x + 4y，x、y 是非負整數
A0, b0 = np.array([[4, 6], [6, -1]]), np.array([23, 27])
A, b = A0.astype(float), b0.astype(float)         #@1
weights = [i / 20 for i in range(20)]
while True:
    x = linprog(-c, A_ub=A, b_ub=b).x             #@2
    if np.abs(x - x.round()).max() < 1e-6:        #@3
        break
    best = 1e-6
    for u in product(weights, repeat=2):          # 找切得最深的權重 u
        row = np.floor(u @ A0 + 1e-9)
        rhs = np.floor(u @ b0 + 1e-9)
        depth = (row @ x - rhs) / max(1, np.linalg.norm(row))
        if depth > best:
            best, a, r = depth, row, rhs
    if best == 1e-6:
        break                                     # 這組權重找不到割了
    A, b = np.vstack([A, a]), np.append(b, r)     #@4
print("整數最佳解：", x.round(), " 目標值：", round(c @ x))
''',
    pseudo=["先不管整數，只留線性限制", "重複：解 LP，得到 x", "    x 是整數就結束", "    否則找一條「整數點都滿足、x 不滿足」的割，加進限制"],
    cap={1: "黑點是可行的整數解，藍色是 LP 看到的範圍。", 2: "解 LP，最好的角落在 ({x[0]:.2f}, {x[1]:.2f})，目標值 {c@x:.2f}。", 3: lambda n: "已經是整數，這就是最佳解。" if n["_in"] else "帶小數，不能用。要下刀。",
         4: "新增一刀：{a[0]:g}x + {a[1]:g}y ≤ {r:g}。沒有切到任何黑點。"},
    vars=["x", ("目標值", "c @ x"), ("割 a", "a"), ("右手邊 r", "r"), ("限制數", "len(b)")],
    view=cut_view, base=CP_.base,
)

# ── 圖
DPOS = {"A": (60, 200), "B": (190, 90), "C": (190, 310), "D": (330, 200), "E": (450, 80), "F": (450, 320)}
DE = {("A", "B"): 4, ("A", "C"): 2, ("C", "B"): 1, ("B", "E"): 7, ("B", "D"): 5, ("C", "D"): 8, ("C", "F"): 10, ("D", "E"): 1, ("D", "F"): 3}
num = lambda v: "∞" if v == math.inf else f"{v:g}"


def dij_view(ns, M):
    dist, done, prev = ns.get("dist", {}), ns.get("done", set()), ns.get("prev", {})
    u = ns.get("u")
    return graph(DPOS, DE, lambda n: ("acc" if n == u and ns["_p"] >= 3 else "green" if n in done else "soft" if dist.get(n, math.inf) < math.inf else "#fff", num(dist.get(n, math.inf))),
                 lambda a, b: ("acc" if ns["_p"] in (5, 6) and (a, b) == (u, ns.get("v")) else "green" if prev.get(b) == a else "line", 4 if prev.get(b) == a or (ns["_p"] in (5, 6) and (a, b) == (u, ns.get("v"))) else 2, DE[a, b]))


DIJ = dict(
    id="dijkstra", name="Dijkstra", en="Dijkstra's Algorithm", year="1959", lesson="dijkstra.html",
    plain="水從起點漫開，最先流到的地方就是最近的地方。流到了，就蓋章，不再回頭。",
    yes=["路徑長度都不是負的", "導航、AGV 送料、網路路由", "要知道一個起點到所有點的最短距離"],
    no=["有負的邊長時會算錯，改用 Bellman–Ford", "只要到一個終點且有方向感時，A* 更快"],
    ug="每個點記一個「目前最短距離」。每次挑最小的蓋章，再看從它出發能不能讓鄰居更近。",
    grad="正確性靠不變量：取出的點，距離已經是最短，因為其他路都要經過更遠的點，而且邊長不為負。用二元堆積是 O((V+E) log V)。",
    phd="Fibonacci heap 可做到 O(E + V log V)。Duan 等（2025）在比較–加法模型下，對稀疏有向圖做到 O(E log^(2/3) V)，打破了排序障礙。",
    pro="路網上百萬點時，先做預處理（contraction hierarchies），查詢可以快到毫秒以下。負載會變動的廠內路網，直接重跑通常就夠快。",
    lib='networkx.single_source_dijkstra(G, "A")',
    quiz=dict(q="為什麼有負邊時 Dijkstra 會出錯？", opts=["堆積不能放負數", "蓋章之後，才發現更短的路", "會變成無窮迴圈"], a=1, why="蓋章的前提是「再繞路只會更遠」。有負邊時繞路可能更近，但它已經不回頭了。"),
    code='''
import heapq
graph = {"A": {"B": 4, "C": 2}, "B": {"D": 5, "E": 7}, "C": {"B": 1, "D": 8, "F": 10},
         "D": {"E": 1, "F": 3}, "E": {}, "F": {}}

dist = {n: float("inf") for n in graph}
dist["A"], prev, done = 0, {}, set()        #@1
heap = [(0, "A")]                           #@2
while heap:
    d, u = heapq.heappop(heap)
    if u in done:
        continue
    done.add(u)                             #@3
    for v, w in graph[u].items():           #@4
        if d + w < dist[v]:                 #@5
            dist[v], prev[v] = d + w, u
            heapq.heappush(heap, (dist[v], v))      #@6
print("最短距離：", dist)
''',
    pseudo=["起點距離 0，其他都是 ∞", "把起點放進優先佇列", "重複：取出距離最小、還沒蓋章的點 u，蓋章", "    看 u 的每個鄰居 v：", "        從 u 走過去比較近嗎？", "            是：更新 v 的距離，記下從 u 來"],
    cap={1: "圓圈下面的數字是目前最短距離。只有 A 是 0。", 2: "把 A 放進佇列。", 3: "{u} 的距離 {d} 最小，蓋章（變綠）。", 4: "看鄰居 {v}，這段路長 {w}。",
         5: lambda n: f"從 {n['u']} 到 {n['v']} 是 {n['d']} + {n['w']} = {n['d']+n['w']}，" + ("比原本近！" if n["_in"] else f"沒有比 {num(n['dist'][n['v']])} 近，不改。"), 6: "把 {v} 的距離改成 {dist[v]}。"},
    vars=[("目前點 u", "u"), ("鄰居 v", "v"), "dist", "heap"],
    fold=("len(done) > 0", {3, 5, 6}),
    view=dij_view, base=[],
)

BPOS = {"S": (60, 200), "A": (200, 90), "B": (200, 310), "C": (340, 90), "D": (440, 250)}
BE = {("S", "A"): 6, ("S", "B"): 5, ("A", "C"): 2, ("B", "A"): -3, ("C", "D"): 1, ("B", "D"): 8}


def bf_view(ns, M):
    dist, prev = ns.get("dist", {}), ns.get("prev", {})
    e = (ns.get("u"), ns.get("v")) if ns["_p"] in (3, 4) else None
    return graph(BPOS, BE, lambda n: ("acc" if e and n == e[1] and ns["_p"] == 4 else "soft" if dist.get(n, math.inf) < math.inf else "#fff", num(dist.get(n, math.inf))),
                 lambda a, b: ("acc" if (a, b) == e else "green" if prev.get(b) == a else "line", 4 if (a, b) == e else 2.5, BE[a, b]))


BELL = dict(
    id="bellman", name="Bellman–Ford", en="Bellman–Ford", year="1958",
    plain="傳話遊戲：每一輪，所有人都問鄰居「經過你會不會比較近」。傳夠多輪，消息就傳遍了。",
    yes=["有負的邊長（例如補貼、退款）", "要偵測負循環（例如匯率套利）", "每個節點只知道鄰居的分散式環境"],
    no=["邊長都不是負的時候，Dijkstra 快很多", "有負循環時，最短路沒有意義"],
    ug="一輪把所有的邊都檢查一次。最短路最多經過 V−1 條邊，所以最多 V−1 輪就完成。某一輪完全沒改，就可以提早停。",
    grad="第 k 輪後，dist 不會大於「最多用 k 條邊」的最短距離。總成本 O(VE)。第 V 輪還能更新，就代表有負循環。",
    phd="Bernstein–Nanongkai–Wulff-Nilsen（2022）對整數邊長給出近線性時間的隨機演算法，突破了數十年的紀錄。實務上仍常用 Bellman–Ford 的佇列版（SPFA）。",
    pro="差分限制系統（工序 j 至少比 i 晚 3 小時）可以轉成最短路，用 Bellman–Ford 檢查排程可不可行；負循環就是互相矛盾的那組限制。",
    lib='networkx.bellman_ford_path(G, "S", "D")',
    quiz=dict(q="5 個點的圖，為什麼 4 輪就一定夠？", opts=["因為有 4 種顏色", "最短路最多經過 4 條邊", "因為只有 4 條負邊"], a=1, why="沒有負循環時，最短路不會重複經過同一點，5 個點最多用 4 條邊。每輪至少確定一條。"),
    code='''
edges = [("C", "D", 1), ("A", "C", 2), ("S", "A", 6),
         ("S", "B", 5), ("B", "A", -3), ("B", "D", 8)]
nodes = ["S", "A", "B", "C", "D"]

dist = {n: float("inf") for n in nodes}
dist["S"], prev = 0, {}                     #@1
for k in range(1, len(nodes)):              #@2
    changed = False
    for u, v, w in edges:
        if dist[u] + w < dist[v]:           #@3
            dist[v], prev[v] = dist[u] + w, u   #@4
            changed = True
    if not changed:                         #@5
        break
print("最短距離：", dist)
''',
    pseudo=["起點距離 0，其他都是 ∞", "重複 V − 1 輪：", "    檢查每一條邊 u → v：經過 u 比較近嗎？", "        是：更新 v 的距離", "    這一輪都沒改，就提早結束"],
    cap={1: "注意 B → A 的長度是 −3，走這條路反而會變短。", 2: "第 {k} 輪：把六條邊全部檢查一次。",
         3: lambda n: f"{n['u']} → {n['v']}：{num(n['dist'][n['u']])} + ({n['w']}) " + (f"< {num(n['dist'][n['v']])}，比較近！" if n["_in"] else f"沒有比 {num(n['dist'][n['v']])} 小，不改。"), 4: "{v} 的距離改成 {dist[v]}。",
         5: lambda n: "這一輪完全沒有改動，提早收工。" if n["_in"] else "這一輪有改動，再跑一輪。"},
    vars=[("第幾輪 k", "k"), ("u → v", "u + ' → ' + v"), "dist", "changed"],
    view=bf_view, base=[],
)

MPOS = {"A": (70, 110), "B": (230, 60), "C": (420, 90), "D": (110, 290), "E": (270, 210), "F": (440, 290), "G": (270, 345)}
ME = {("A", "B"): 7, ("A", "D"): 5, ("B", "C"): 8, ("B", "E"): 7, ("D", "E"): 9, ("C", "E"): 5, ("E", "F"): 8, ("D", "G"): 6, ("G", "F"): 11, ("C", "F"): 10, ("E", "G"): 9}


def mst_view(ns, M):
    tree = {(a, b) for _, a, b in ns.get("tree", [])}
    rej = M.setdefault("r", set())
    e = (ns.get("u"), ns.get("v")) if ns["_p"] in (3, 4, 5) else None
    if ns["_p"] == 4 and not ns["_in"]:
        rej.add(e)
    par = ns.get("parent", {})

    def root(n):
        while par.get(n, n) != n:
            n = par[n]
        return n
    size = {}
    for n in MPOS:
        size[root(n)] = size.get(root(n), 0) + 1
    pal = {r: c for r, c in zip(sorted(MPOS), ["blue", "gold", "green", "purple", "acc", "muted", "ink"])}
    return graph(MPOS, ME, lambda n: (pal[root(n)] if size[root(n)] > 1 else "#fff", ""),
                 lambda a, b: ("green" if (a, b) in tree else "acc" if (a, b) == e else "line", 5 if (a, b) in tree or (a, b) == e else 1 if (a, b) in rej else 2, ME[a, b]), directed=False)


MST = dict(
    id="mst", name="最小生成樹", en="Kruskal's Algorithm", year="1956",
    plain="用最少的電線連起所有村子：從最便宜的線開始拉，兩邊本來就通電的話，這條就省下來。",
    yes=["用最低成本把所有點連起來", "佈線、管路、網路骨幹", "分群：把最長的幾條邊剪掉"],
    no=["要的是兩點間最短路，請用 Dijkstra", "可以多加中繼點時，那是 Steiner tree，難得多"],
    ug="同色的點已經連在一起。由短到長看每條線：兩端不同色就接上，同色就跳過，因為會繞成圈。",
    grad="切割性質：任何把點分成兩邊的切割，跨越它的最短邊一定在某棵最小生成樹裡。排序主導成本，是 O(E log E)。",
    phd="貪婪法能得到最佳解，是因為森林構成擬陣（matroid）。Chazelle（2000）做到 O(E α(E, V))；有沒有確定性線性時間演算法仍未知。",
    pro="點很密集時用 Prim 比較省。若每個節點有接頭數上限，問題就變 NP-hard，要用 MILP 加子迴路消除限制。",
    lib="networkx.minimum_spanning_tree(G)",
    quiz=dict(q="為什麼跳過同色的線？", opts=["太貴", "兩端已經連通，再接會繞成圈，白花錢", "顏色不能重複"], a=1, why="圈裡拿掉任何一條邊，大家還是連通的，所以多接一定是浪費。"),
    code='''
edges = [(7, "A", "B"), (5, "A", "D"), (8, "B", "C"), (7, "B", "E"),
         (9, "D", "E"), (5, "C", "E"), (8, "E", "F"), (6, "D", "G"),
         (11, "G", "F"), (10, "C", "F"), (9, "E", "G")]
edges.sort()                          #@1
parent = {n: n for n in "ABCDEFG"}

def find(n):                          # 找出這一群的代表
    while parent[n] != n:
        n = parent[n]
    return n

tree = []                             #@2
for w, u, v in edges:                 #@3
    if find(u) != find(v):            #@4
        parent[find(u)] = find(v)
        tree.append((w, u, v))        #@5
    if len(tree) == 6:
        break
print("總成本：", sum(w for w, _, _ in tree), tree)
''',
    pseudo=["把所有的邊由短到長排好", "樹 ← 空的，每個點自成一群", "依序看每條邊 (u, v)：", "    u 和 v 在不同群嗎？", "        是：接上這條邊，兩群合併"],
    cap={1: "先把 11 條邊由短到長排好。", 2: "一開始七個點都沒有連線。", 3: "看最短的下一條：{u}–{v}，長度 {w}。", 4: lambda n: "兩端在不同群，可以接。" if n["_in"] else "兩端已經連通，再接會繞成圈，跳過。", 5: "接上！目前 {len(tree)} 條邊，總成本 {sum(e[0] for e in tree)}。"},
    vars=[("這條邊", "f'{u}–{v}（{w}）'"), ("已接的邊", "len(tree)"), ("總成本", "sum(e[0] for e in tree)")],
    view=mst_view, base=[],
)

FPOS = {"S": (50, 200), "A": (180, 90), "B": (180, 310), "C": (340, 90), "D": (340, 310), "T": (470, 200)}
FE = {("S", "A"): 10, ("S", "B"): 8, ("A", "B"): 3, ("A", "C"): 5, ("A", "D"): 6, ("B", "D"): 7, ("D", "C"): 4, ("C", "T"): 9, ("D", "T"): 8}


def flow_view(ns, M):
    cap = ns["cap"]
    path = ns.get("path", []) if ns["_p"] in (4, 5, 6) else []
    pe = set(zip(path, path[1:]))
    used = lambda a, b: FE[a, b] - cap[a, b]
    out = graph(FPOS, FE, lambda n: ("gold" if n in "ST" else "acc" if n in path else "#fff", {"S": "起點", "T": "終點"}.get(n, "")),
                lambda a, b: ("acc" if (a, b) in pe or (b, a) in pe else "green" if used(a, b) else "line", 1.5 + used(a, b) * .7, f"{used(a, b)}/{FE[a, b]}"))
    return out + [T("fl", 14, 24, f"總流量：{ns.get('flow', 0)}", 15, "green", "start", 1)]


FLOW = dict(
    id="maxflow", name="網路流", en="Max Flow (Edmonds–Karp)", year="1956／1972",
    plain="水管接水管，想讓最多水從起點流到終點。找一條還有空位的路灌滿它，再找下一條。",
    yes=["運輸、產線物流、頻寬的上限", "工人與工作的配對", "想知道瓶頸在哪裡（最小割）"],
    no=["每單位有不同成本時，用最小成本流", "多種貨物搶同一條管子且要整數時，會變 NP-hard"],
    ug="每條線標示「已用／容量」。每次找一條還有空位的路，灌到最窄的那一段滿。必要時也可以把之前灌的水退回來。",
    grad="退水靠反向邊。找不到增廣路時，從起點能走到的點就形成一個最小割，流量等於割的容量，這就是最大流最小割定理。BFS 選路保證 O(VE²)。",
    phd="流量問題的限制矩陣是全單模，所以 LP 解自動是整數。Chen 等（2022）用內點法配動態資料結構，得到近線性時間的 m^(1+o(1)) 演算法。",
    pro="要擴產時先看最小割：只有割上的管線值得擴，擴別處都沒用。指派問題直接用 linear_sum_assignment，比自己寫快。",
    lib='networkx.maximum_flow(G, "S", "T")',
    quiz=dict(q="擴大一條「沒有滿」的管子，總流量會增加嗎？", opts=["會", "不會", "不一定"], a=1, why="沒滿的管子不是瓶頸。只有最小割上的管子全部都滿，擴它們才可能有用。"),
    code='''
from collections import deque
cap = {("S","A"): 10, ("S","B"): 8, ("A","B"): 3, ("A","C"): 5, ("A","D"): 6,
       ("B","D"): 7, ("D","C"): 4, ("C","T"): 9, ("D","T"): 8}
cap.update({(v, u): 0 for u, v in list(cap)})     # 反向邊：可以把水退回來

flow = 0                                    #@1
while True:
    prev, queue = {"S": None}, deque("S")   #@2
    while queue and "T" not in prev:
        u = queue.popleft()
        for (a, b), c in cap.items():
            if a == u and b not in prev and c > 0:
                prev[b] = u
                queue.append(b)
    if "T" not in prev:                     #@3
        break
    path = ["T"]
    while path[0] != "S":
        path.insert(0, prev[path[0]])
    steps = list(zip(path, path[1:]))       #@4
    push = min(cap[e] for e in steps)       #@5
    for a, b in steps:
        cap[a, b] -= push
        cap[b, a] += push
    flow += push                            #@6
print("最大流量：", flow)
''',
    pseudo=["流量從 0 開始", "重複：用 BFS 從起點找還有空位的路", "    到不了終點就結束", "    得到一條路徑", "    能灌多少 = 路上最小的剩餘空位", "    沿路加流量，並記下可以退回的量"],
    cap={1: "每條線標示「已用／容量」，現在都是 0。", 2: "從 S 出發，找一條還有空位的路。", 3: lambda n: "走不到終點了，現在就是最大流量。" if n["_in"] else "找得到路。", 4: "這條路是 {' → '.join(path)}。", 5: "路上最窄的地方還能過 {push}。", 6: "灌進 {push}，總流量變成 {flow}。"},
    vars=[("路徑", "' → '.join(path)"), "push", "flow"],
    view=flow_view, base=[],
)


def dp_view(ns, M):
    best, i, c = ns["best"], ns.get("i"), ns.get("c") if ns["_p"] > 2 else -1
    x0, y0, cw, ch = 118, 70, 48, 54
    out = [T("cap", x0 + 4 * cw, 28, "背包容量 c", 13, "muted")]
    names = ["沒有東西", "1 號 3元/2kg", "2 號 4元/3kg", "3 號 5元/4kg", "4 號 8元/5kg"]
    for j in range(8):
        out.append(T(f"c{j}", x0 + j * cw + cw / 2, y0 - 12, j, 13, "ink", "middle", 1))
    src = {}
    if ns["_p"] in (3, 4) and i:
        w = ns["w"]
        src[(i - 1, c)] = "blue"
        if ns["_p"] == 4:
            src[(i - 1, c - w)] = "gold"
    for a in range(5):
        out.append(T(f"r{a}", x0 - 10, y0 + a * ch + ch / 2 + 5, names[a], 12, "acc" if a == i else "ink", "end", int(a == i)))
        for j in range(8):
            v = best[a][j] if a < len(best) and j < len(best[a]) else None
            here = (a, j) == (i, c) and ns["_p"] in (3, 4)
            f = "acc" if here else src.get((a, j), "soft" if v is not None and (a == 0 or (i and (a, j) <= (i, c))) else "#fff")
            out.append(R(f"x{a}{j}", x0 + j * cw + 2, y0 + a * ch + 2, cw - 4, ch - 4, f, "line", 1, 6))
            if f != "#fff":
                out.append(T(f"y{a}{j}", x0 + j * cw + cw / 2, y0 + a * ch + ch / 2 + 6, v, 16, "#fff" if f not in ("soft",) else "ink", "middle", 1))
    return out


DP = dict(
    id="dp", name="動態規劃", en="Dynamic Programming", year="1950 年代",
    plain="把大問題拆成小問題，小問題的答案抄在表格裡。下次遇到同一題，直接查表，不重算。",
    yes=["問題可以一步一步決定", "同樣的小問題會重複出現", "背包、批量計畫、庫存、序列比對"],
    no=["狀態太多時表格會爆炸（維度詛咒）", "後面的決定會改變前面的代價，狀態就要加料"],
    ug="背包問題：每格問「只看前 i 件、容量 c，最多值多少」。答案只有兩種可能：不拿第 i 件（抄正上方），或拿了它（看左上方那格再加價值）。",
    grad="靠最優子結構與貝爾曼方程式。時間 O(nC)。C 是數字本身，不是位數，所以叫偽多項式時間；背包仍然是 NP-hard。",
    phd="把價值四捨五入後再做 DP，可以得到 FPTAS。在 (min,+)-卷積猜想下，0/1 背包沒有真正次二次的演算法。狀態太大時，用近似 DP 或強化學習估計值函數。",
    pro="表格只需要上一列，記憶體可以從 O(nC) 降到 O(C)，容量要由大到小掃。Wagner–Whitin 批量計畫就是 MRP 裡會用到的 DP。",
    lib="from functools import lru_cache   # 用遞迴寫，讓 Python 幫你記表格",
    quiz=dict(q="填一格時，要看幾格舊答案？", opts=["整張表", "最多兩格", "左邊那一格"], a=1, why="不拿看正上方，拿了看上一列往左 w 格。就這兩格。"),
    code='''
value, weight, C = [3, 4, 5, 8], [2, 3, 4, 5], 7

best = [[0] * (C + 1) for _ in range(len(value) + 1)]     #@1
for i in range(1, len(value) + 1):                        #@2
    v, w = value[i - 1], weight[i - 1]
    for c in range(C + 1):
        best[i][c] = best[i - 1][c]                       #@3
        if c >= w and best[i - 1][c - w] + v > best[i][c]:
            best[i][c] = best[i - 1][c - w] + v           #@4
print("最多值：", best[-1][C])
''',
    pseudo=["建表格 best[i][c]，第 0 列都是 0", "第 i 件物品，從 1 到 n：", "    每個容量 c：先抄上一列（不拿第 i 件）", "        拿了更值錢就改成 上一列[c − 重量] + 價值"],
    cap={1: "第 0 列：沒有東西可拿，價值都是 0。", 2: "開始考慮第 {i} 件物品。", 3: "容量 {c}，不拿 {i} 號：抄藍色那格，得到 {best[i][c]}。", 4: "拿 {i} 號比較好：黃色那格 {best[i-1][c-w]} + {v} = {best[i][c]}。"},
    vars=["i", "c", "v", "w", ("best[i][c]", "best[i][c]")],
    view=dp_view, base=[],
)


def cp_view(ns, M):
    qs, c, p = ns.get("queens", []), ns.get("c", 0), ns["_p"]
    dom = {**ns.get("dom", {}), **(ns["new"] if p == 4 else {})}
    n, s, x0, y0 = 4, 80, 100, 46
    out = [T("ti", 260, 26, "每欄放一個皇后；同行、同列、同斜線不能有兩個", 13, "muted")]
    for k in range(n):
        for r in range(n):
            out.append(R(f"q{k}{r}", x0 + k * s + 2, y0 + r * s + 2, s - 4, s - 4, "cream" if (k + r) % 2 else "#fff", "line", 1, 6))
            if k < len(qs) and qs[k] == r:
                out.append(T(f"Q{k}{r}", x0 + k * s + s / 2, y0 + r * s + 56, "♛", 46, "acc" if k == c else "ink"))
            elif k >= len(qs) and k in dom and r not in dom[k]:
                out.append(T(f"X{k}{r}", x0 + k * s + s / 2, y0 + r * s + 50, "✕", 26, "muted"))
    return out


CP = dict(
    id="cp", name="約束規劃", en="Constraint Programming", year="1970 年代",
    plain="玩數獨：填一格，就把不可能的數字劃掉。某一格被劃到沒得選，代表前面填錯，退回去改。",
    yes=["排程、排班、數獨這類規則很多的問題", "「不可重疊」「都不相同」這種限制", "只要找到可行解，或目標跟時間有關"],
    no=["以連續變數和加總為主時，MILP 較強", "規則很少、幾乎什麼都能選時，刪不掉東西"],
    ug="4×4 棋盤放 4 個皇后，互相不能攻擊。放一個，就把會被攻擊的格子打叉。後面某欄全打叉，就退回上一步。",
    grad="這是「前向檢查」：每次指派後，刪掉未來變數裡衝突的值。更強的是維持弧一致性（MAC），刪得更多，但每步較貴。",
    phd="CP-SAT 用惰性子句生成：傳播的理由寫成布林子句，衝突時學到新子句（CDCL），再配上 LP 鬆弛與大鄰域搜尋。約束的傳播強度與 NP-hard 的邊界（如 cumulative）是研究重點。",
    pro="排程用 interval 變數加 AddNoOverlap，不要自己寫 Big-M。變數範圍開小一點，並用 num_workers 開多核心，效果很明顯。CP-SAT 只收整數，小數要先放大。",
    lib="from ortools.sat.python import cp_model; m = cp_model.CpModel(); m.AddNoOverlap(intervals)",
    quiz=dict(q="第 3 欄被打叉到沒有格子可選，代表什麼？", opts=["題目無解", "前面某個皇后放錯了，要退回去", "第 3 欄可以不放"], a=1, why="只說明「照目前的放法」走不通。退回去換一格，仍然可能有解。"),
    code='''
N = 4
queens = []                              # queens[c] = 第 c 欄皇后放在哪一列

def solve(c, dom):                       # dom[k] = 第 k 欄還能放的列
    if c == N:
        return True
    for r in dom[c]:                     #@2
        queens.append(r)                 #@3
        new = {k: [q for q in dom[k] if q != r and abs(q - r) != k - c]
               for k in range(c + 1, N)}
        alive = all(new.values())        #@4
        if alive and solve(c + 1, new):
            return True
        queens.pop()                     #@5
    return False

start = {k: list(range(N)) for k in range(N)}    #@1
solve(0, start)
print("每欄皇后的列：", queens)
''',
    pseudo=["每一欄都還有 4 格可選", "從第 0 欄開始，依序試還能放的格子：", "    放下皇后", "    刪掉後面各欄會被攻擊的格子，檢查每欄是否還有得選", "    有一欄沒得選，或後面走不通：拿起皇后，試下一格"],
    cap={1: "空棋盤，16 格都能放。", 2: "第 {c} 欄還能放的列：{dom[c]}。試第 {r} 列。", 3: "在第 {c} 欄、第 {r} 列放下皇后。",
         4: lambda n: ("打叉的格子會被攻擊。" + ("後面每欄都還有得選，往下一欄。" if n["new"] else "四個都放好了！") if n["alive"] else "糟糕，後面有一欄全部打叉，走不通。"), 5: "拿起第 {c} 欄的皇后，換下一格試試。"},
    vars=[("第幾欄 c", "c"), ("試第幾列 r", "r"), "queens", ("後面還能放", "new"), "alive"],
    view=cp_view, base=[],
)

NODES = [SIMPLEX, QP, BNB, CUT, DIJ, BELL, MST, FLOW, DP, CP]
