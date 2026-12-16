"""Dijkstra 課程的練習 notebook 內容（由 build_exercise_notebooks.py 讀取）。"""

SETUP = r'''
import heapq, math, itertools
import networkx as nx
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import animation
from IPython.display import HTML, display
plt.rcParams["animation.embed_limit"] = 50

# 本課的廠內走道圖：S 原料倉、T 出貨口，權重是 AGV 通過時間（分鐘），雙向通行
EDGES = [("S", "A", 4), ("S", "B", 2), ("A", "B", 1), ("A", "C", 5), ("B", "C", 8),
         ("B", "D", 10), ("C", "D", 2), ("C", "T", 6), ("D", "T", 3)]
POS = {"S": (0, 0), "A": (1, 1), "B": (1, -1), "C": (2, 1), "D": (2, -1), "T": (3, 0)}

def build(edges, directed=False):
    G = nx.DiGraph() if directed else nx.Graph()
    G.add_weighted_edges_from(edges)
    return G

fmt = lambda d: "inf" if d == math.inf else f"{d:g}"

def draw_graph(G, ax, dist=None, done=(), cur=None, hl=(), path=(), label="d", pos=POS, title=""):
    """畫出圖與每個節點的標籤；hl 是要標綠的邊，path 是要標紅的路徑。"""
    ax.clear(); ax.set_axis_off(); ax.set_title(title, fontsize=10)
    directed = G.is_directed()
    pe = set(zip(path, path[1:]))
    same = lambda e, S: e in S or (not directed and (e[1], e[0]) in S)
    colors = ["#e4572e" if same(e, pe) else "#3d8b5f" if same(e, set(hl)) else "#c9c5b3" for e in G.edges()]
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=colors, width=2.5, node_size=900, **(dict(arrows=True, arrowsize=18) if directed else {}))
    nx.draw_networkx_edge_labels(G, pos, ax=ax, edge_labels=nx.get_edge_attributes(G, "weight"), font_size=9)
    ncol = ["#e4572e" if n == cur else "#3d8b5f" if n in done else "white" for n in G.nodes()]
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=ncol, edgecolors="#1d1d1b", node_size=900)
    nx.draw_networkx_labels(G, pos, ax=ax, font_weight="bold")
    if dist:
        for n in G.nodes():
            x, y = pos[n]
            ax.text(x, y + 0.3, f"{label}={fmt(dist[n])}", ha="center", fontsize=9,
                    bbox=dict(boxstyle="round", fc="#e4eef4", ec="none"))
    ax.set_ylim(-1.6, 1.6)

def dijkstra_frames(G, s):
    """heapq 版 Dijkstra，回傳 dist、prev，以及每次取出 / 鬆弛的畫格。"""
    dist = {v: math.inf for v in G}; prev = {v: None for v in G}; dist[s] = 0
    done, frames, pq = set(), [], [(0, s)]
    nbrs = G.successors if G.is_directed() else G.neighbors
    while pq:
        d, u = heapq.heappop(pq)
        if u in done: continue
        done.add(u)
        frames.append(dict(dist=dict(dist), done=set(done), cur=u, title=f"settle {u}: d = {fmt(d)}"))
        for v in nbrs(u):
            if v in done: continue
            w = G[u][v]["weight"]
            if d + w < dist[v]:
                dist[v], prev[v] = d + w, u
                heapq.heappush(pq, (dist[v], v))
                frames.append(dict(dist=dict(dist), done=set(done), cur=u, hl=[(u, v)], title=f"relax {u}->{v}: d[{v}] = {fmt(dist[v])}"))
    return dist, prev, frames

def path_to(prev, t):
    p = []
    while t is not None: p.insert(0, t); t = prev[t]
    return p

def animate(G, frames, label="d", pos=POS, interval=800):
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    def upd(i):
        f = frames[i]
        draw_graph(G, ax, f.get("dist"), f.get("done", ()), f.get("cur"), f.get("hl", ()), f.get("path", ()), label, pos, f.get("title", ""))
    anim = animation.FuncAnimation(fig, upd, frames=len(frames), interval=interval)
    plt.close(fig)
    return HTML(anim.to_jshtml())

def animate_dijkstra(G, s="S", t="T", pos=POS):
    dist, prev, frames = dijkstra_frames(G, s)
    frames.append(dict(dist=dist, done=set(G), path=path_to(prev, t), title=f"shortest {s}->{t} = {fmt(dist[t])}"))
    return animate(G, frames, pos=pos)
'''

EXERCISES = [
dict(id="e1", tier="ug", title="C–D 走道封閉",
statement="C 與 D 之間的走道施工，暫時不能走，其他走道不變。AGV 從 S 到 T 最短要幾分鐘？",
hint="前三個確定的節點不受影響：S = 0、B = 2、A = 3、C = 8。D 現在只能從 B 走過去，再比較 C → T 與 D → T 哪個先到。",
starter='''G = build([e for e in EDGES if {e[0], e[1]} != {"C", "D"}])   # 拿掉 C–D

# TODO：算出 S 到 T 的最短時間（可以先手算，再用 nx.dijkstra_path_length 驗證）
answer = None''',
solution='''G = build([e for e in EDGES if {e[0], e[1]} != {"C", "D"}])
answer = nx.dijkstra_path_length(G, "S", "T")
print("最短路徑：", nx.dijkstra_path(G, "S", "T"), "時間", answer)
check(answer)''',
viz='''# 逐步動畫：綠色節點已確定，紅色是這一輪取出的節點，綠色邊是剛被鬆弛成功的邊
G = build([e for e in EDGES if {e[0], e[1]} != {"C", "D"}])
animate_dijkstra(G)''',
answer=14),

dict(id="e2", tier="ug", title="A–C 走道變慢",
statement="A–C 走道堆了棧板，通過時間從 5 分鐘變成 7 分鐘。S 到 T 的最短時間變成多少？",
hint="重新跑一次 Dijkstra：C 的暫定距離會在「經 A」與「經 B」之間同分。同分不影響最短時間，只影響路徑。",
starter='''edges = [(u, v, 7 if {u, v} == {"A", "C"} else w) for u, v, w in EDGES]
G = build(edges)

# TODO
answer = None''',
solution='''edges = [(u, v, 7 if {u, v} == {"A", "C"} else w) for u, v, w in EDGES]
G = build(edges)
answer = nx.dijkstra_path_length(G, "S", "T")
print(nx.dijkstra_path(G, "S", "T"), answer)
check(answer)''',
viz='''edges = [(u, v, 7 if {u, v} == {"A", "C"} else w) for u, v, w in EDGES]
animate_dijkstra(build(edges))''',
answer=15),

dict(id="e3", tier="ug", title="捷徑最多能多慢",
statement="B–A 這段短走道是目前最短路徑的一部分。它的通過時間 w 最多可以是幾分鐘，S 到 T 的最短路徑仍然可以經過它（與其他路徑同分也算）？",
hint="經過 B–A 的話，到 A 要 2 + w；不經過的話，直接走 S–A 要 4。A 之後到 T 的路都一樣，也要確認不經過 A 的路線（例如 S–B–D–T）不會更短。",
starter='''def best_with_and_without(w):
    """回傳 (經過 B–A 的最短時間, 不經過 B–A 的最短時間)"""
    edges = [(u, v, w if {u, v} == {"A", "B"} else x) for u, v, x in EDGES]
    G = build(edges)
    # TODO：分別算出「一定經過 B–A」與「不准經過 B–A」的最短時間
    ...

# TODO：找出最大的整數 w，使得經過 B–A 的最短時間 <= 不經過的最短時間
answer = None''',
solution='''def best_with_and_without(w):
    edges = [(u, v, w if {u, v} == {"A", "B"} else x) for u, v, x in EDGES]
    G = build(edges)
    via = min(nx.dijkstra_path_length(G, "S", a) + w + nx.dijkstra_path_length(G, b, "T") for a, b in [("A", "B"), ("B", "A")])
    H = G.copy(); H.remove_edge("A", "B")
    return via, nx.dijkstra_path_length(H, "S", "T")

answer = max(w for w in range(0, 11) if best_with_and_without(w)[0] <= best_with_and_without(w)[1])
check(answer)''',
viz='''ws = np.arange(0, 8)
vals = np.array([best_with_and_without(w) for w in ws])
plt.figure(figsize=(6, 3.5))
plt.plot(ws, vals[:, 0], "o-", label="via B-A")
plt.plot(ws, vals[:, 1], "s--", label="without B-A")
plt.xlabel("w (B-A minutes)"); plt.ylabel("shortest S->T"); plt.legend(); plt.grid(alpha=.3)
plt.title("The shortcut stays useful while the two curves meet"); plt.show()''',
answer=2),

dict(id="g1", tier="grad", title="反例的真正答案",
statement="有向圖：S→A 權重 2、S→B 權重 3、B→A 權重 −2。Dijkstra 回報 S 到 A 是 2。真正的最短距離是多少？",
hint="走 S→B→A。自己寫一個 Bellman–Ford（V − 1 輪，每輪鬆弛所有弧）來確認。",
starter='''NEG = build([("S", "A", 2), ("S", "B", 3), ("B", "A", -2)], directed=True)

def bellman_ford(G, s):
    dist = {v: math.inf for v in G}; dist[s] = 0
    # TODO：做 V − 1 輪，每輪對每條弧 (u, v, w) 嘗試 dist[v] = min(dist[v], dist[u] + w)
    return dist

answer = None   # TODO：bellman_ford(NEG, "S")["A"]''',
solution='''NEG = build([("S", "A", 2), ("S", "B", 3), ("B", "A", -2)], directed=True)

def bellman_ford(G, s):
    dist = {v: math.inf for v in G}; dist[s] = 0
    for _ in range(len(G) - 1):
        for u, v, w in G.edges(data="weight"):
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist

print("Dijkstra 回報：", dijkstra_frames(NEG, "S")[0]["A"])
answer = bellman_ford(NEG, "S")["A"]
check(answer)''',
viz='''# 看 Dijkstra 在哪一步把 A 「定案」得太早
NPOS = {"S": (0, 0), "A": (2, 1), "B": (2, -1)}
dist, prev, frames = dijkstra_frames(NEG, "S")
frames.append(dict(dist=dist, done=set(NEG), title="Dijkstra says d[A] = 2, but S->B->A costs 1"))
animate(NEG, frames, pos=NPOS)''',
answer=1),

dict(id="g2", tier="grad", title="有幾條邊是「緊」的",
statement="在本課的走道圖上，用 d = (S 0, A 3, B 2, C 8, D 10, T 13) 檢查 9 條走道。有幾條滿足 |d<sub>u</sub> − d<sub>v</sub>| = w（取等號）？",
hint="逐條檢查，例如 S–A：|0 − 3| = 3 ≠ 4，不緊。這一題的答案剛好等於 V − 1，因為它們組成一棵樹。",
starter='''d = {"S": 0, "A": 3, "B": 2, "C": 8, "D": 10, "T": 13}

# TODO：數出 |d[u] - d[v]| == w 的走道條數
answer = None''',
solution='''d = {"S": 0, "A": 3, "B": 2, "C": 8, "D": 10, "T": 13}
tight = [(u, v) for u, v, w in EDGES if abs(d[u] - d[v]) == w]
print("緊的邊：", tight)
assert all(d[v] <= d[u] + w and d[u] <= d[v] + w for u, v, w in EDGES), "d 必須對偶可行"
answer = len(tight)
check(answer)''',
viz='''# 綠色是緊的邊：它們組成最短路徑樹，這就是「最短距離的證書」
fig, ax = plt.subplots(figsize=(6.4, 4.2))
draw_graph(build(EDGES), ax, dist=d, hl=tight, title="tight edges = shortest-path tree")
plt.show()''',
answer=5),

dict(id="g3", tier="grad", title="Bellman–Ford 最多鬆弛幾次",
statement="把 9 條雙向走道看成 18 條有向弧。Bellman–Ford 最多做 V − 1 輪，每輪把所有弧都鬆弛一次。總共最多做幾次鬆弛？",
hint="(V − 1) × 弧數。notebook 也會量實際上第幾輪就不再更新（提早停止）。",
starter='''D = build(EDGES).to_directed()    # 18 條有向弧
V, A = D.number_of_nodes(), D.number_of_edges()

# TODO
answer = None''',
solution='''D = build(EDGES).to_directed()
V, A = D.number_of_nodes(), D.number_of_edges()
answer = (V - 1) * A

dist = {v: math.inf for v in D}; dist["S"] = 0
for r in range(1, V):
    changed = False
    for u, v, w in D.edges(data="weight"):
        if dist[u] + w < dist[v]: dist[v] = dist[u] + w; changed = True
    print(f"第 {r} 輪：", {k: fmt(x) for k, x in dist.items()})
    if not changed:
        print(f"第 {r} 輪沒有更新，可以提早停止（只做了 {r * A} 次鬆弛）"); break
check(answer)''',
viz=None,
answer=90),

dict(id="p1", tier="pro", title="工站間搬運時間",
statement="在本課的走道圖上，機台 M1 放在路口 A、機台 M2 放在路口 D。搬運矩陣裡 M1 到 M2 應該填幾分鐘？",
hint="從 A 出發跑 Dijkstra：A–C–D 與 A–B–D 哪個短？notebook 會順便算出整張搬運矩陣。",
starter='''G = build(EDGES)
site = {"M1": "A", "M2": "D", "倉庫": "S", "出貨": "T"}

# TODO：answer = M1 到 M2 的最短時間；再試著用 nx.single_source_dijkstra_path_length 做出整張矩陣
answer = None''',
solution='''G = build(EDGES)
site = {"M1": "A", "M2": "D", "倉庫": "S", "出貨": "T"}
matrix = pd.DataFrame({a: {b: nx.single_source_dijkstra_path_length(G, site[a])[site[b]] for b in site} for a in site}).T
display(matrix)
answer = matrix.loc["M1", "M2"]
check(answer)''',
viz='''plt.figure(figsize=(4.5, 3.6))
plt.imshow(matrix.values, cmap="Blues")
names = ["M1", "M2", "WH", "Ship"]
plt.xticks(range(4), names); plt.yticks(range(4), names)
for i in range(4):
    for j in range(4): plt.text(j, i, matrix.values[i, j], ha="center", va="center")
plt.title("transfer-time matrix (min)"); plt.colorbar(); plt.show()''',
answer=7),

dict(id="p2", tier="pro", title="換個順序，完工時間變多少",
statement="兩張工單、兩台機台。J1：M1 做 3 小時 → M2 做 2 小時；J2：M1 做 2 小時 → M2 做 4 小時。改成兩台機台都是 J2 先做，不考慮搬運時間。makespan 是多少小時？",
hint="J2-M1 在 0–2，J1-M1 在 2–5，J2-M2 從 2 開始，J1-M2 要等 J1-M1 和 J2-M2 都做完。",
starter='''P = {"J1": {"M1": 3, "M2": 2}, "J2": {"M1": 2, "M2": 4}}   # 加工時間（小時），每張工單都是 M1 → M2
ROUTE = ["M1", "M2"]

def schedule(order, transfer=0):
    """order：每台機台上的工單順序，回傳 {(工單, 機台): (開始, 結束)}。
    開始時間 = max(同工單前一道工序完工 + 搬運, 同機台前一張完工)：這就是 DAG 上的最長路徑。"""
    # TODO
    ...

answer = None   # TODO：max 結束時間''',
solution='''P = {"J1": {"M1": 3, "M2": 2}, "J2": {"M1": 2, "M2": 4}}
ROUTE = ["M1", "M2"]

def schedule(order, transfer=0):
    start, end = {}, {}
    for m_idx, m in enumerate(ROUTE):            # 機台依製程順序處理，前一台一定先排好
        free = 0
        for j in order[m]:
            ready = end[(j, ROUTE[m_idx - 1])] + transfer if m_idx else 0
            s = max(ready, free)
            start[(j, m)], end[(j, m)] = s, s + P[j][m]
            free = end[(j, m)]
    return {k: (start[k], end[k]) for k in start}

sched = schedule({"M1": ["J2", "J1"], "M2": ["J2", "J1"]})
print(sched)
answer = max(e for _, e in sched.values())
check(answer)''',
viz='''def gantt(sched, title):
    fig, ax = plt.subplots(figsize=(6.5, 2.4))
    colors = {"J1": "#2a6f97", "J2": "#e4572e"}
    for (j, m), (s, e) in sched.items():
        ax.barh(m, e - s, left=s, color=colors[j], edgecolor="white"); ax.text((s + e) / 2, m, j, color="white", ha="center", va="center")
    ax.invert_yaxis(); ax.set_xlabel("hour"); ax.set_title(title); ax.grid(axis="x", alpha=.3); plt.show()

gantt(schedule({"M1": ["J1", "J2"], "M2": ["J1", "J2"]}), "J1 first: makespan 9")
gantt(sched, f"J2 first: makespan {answer}")''',
answer=8),

dict(id="p3", tier="pro", title="J2 先做，再加上搬運時間",
statement="延續上一題（兩台機台都是 J2 先做），M1 到 M2 的搬運時間 1 小時。makespan 變成多少？和 J1 先做（10 小時）比，哪個順序比較好？",
hint="J2-M2 從 2 + 1 = 3 開始；J1-M2 從 max(5 + 1, J2-M2 完工) 開始。",
starter='''P = {"J1": {"M1": 3, "M2": 2}, "J2": {"M1": 2, "M2": 4}}
ROUTE = ["M1", "M2"]

def schedule(order, transfer=0):
    # TODO：同 p2，但同工單的下一道工序要多等 transfer 小時
    ...

answer = None''',
solution='''P = {"J1": {"M1": 3, "M2": 2}, "J2": {"M1": 2, "M2": 4}}
ROUTE = ["M1", "M2"]

def schedule(order, transfer=0):
    start, end = {}, {}
    for m_idx, m in enumerate(ROUTE):
        free = 0
        for j in order[m]:
            ready = end[(j, ROUTE[m_idx - 1])] + transfer if m_idx else 0
            s = max(ready, free)
            start[(j, m)], end[(j, m)] = s, s + P[j][m]
            free = end[(j, m)]
    return {k: (start[k], end[k]) for k in start}

for first in ["J1", "J2"]:
    order = [first, "J2" if first == "J1" else "J1"]
    ms = max(e for _, e in schedule({"M1": order, "M2": order}, transfer=1).values())
    print(f"{first} 先做：makespan {ms}")
answer = max(e for _, e in schedule({"M1": ["J2", "J1"], "M2": ["J2", "J1"]}, transfer=1).values())
check(answer)''',
viz=None,
answer=9),

dict(id="d1", tier="phd", title="下坡更陡之後的縮減成本",
statement="網站範例 1 的耗電圖（有向）：S→A 4、S→B 2、B→A 1、A→C −2、B→C 3、C→T 2、B→T 6。把 A→C 改成回充 4 單位（耗電 −4），其他弧不變。用 Johnson 的作法（虛擬起點 q 連到每個節點、長度 0，Bellman–Ford 算勢能 h）之後，弧 B→C 的縮減成本 w<sup>h</sup>(B, C) = w(B, C) + h(B) − h(C) 是多少？",
hint="h 從全部 0 開始。A→C 讓 h(C) 變成多少？C→T 會不會接著讓 h(T) 變小？最後代入 3 + h(B) − h(C)。",
starter='''JE = [("S", "A", 4), ("S", "B", 2), ("B", "A", 1), ("A", "C", -4), ("B", "C", 3), ("C", "T", 2), ("B", "T", 6)]
J = build(JE, directed=True)

def johnson_potential(G):
    """加虛擬起點 q（到每個節點長度 0），用 Bellman–Ford 回傳 h。"""
    # TODO
    ...

h = None        # TODO：johnson_potential(J)
answer = None   # TODO：B→C 的縮減成本''',
solution='''JE = [("S", "A", 4), ("S", "B", 2), ("B", "A", 1), ("A", "C", -4), ("B", "C", 3), ("C", "T", 2), ("B", "T", 6)]
J = build(JE, directed=True)

def johnson_potential(G):
    H = G.copy()
    H.add_weighted_edges_from(("q", v, 0) for v in G)
    h = nx.single_source_bellman_ford_path_length(H, "q")
    h.pop("q")
    return h

h = johnson_potential(J)
reduced = {(u, v): w + h[u] - h[v] for u, v, w in J.edges(data="weight")}
print("h =", h)
print("縮減成本 =", reduced)
assert min(reduced.values()) >= 0, "縮減成本必須全部 >= 0"
answer = reduced[("B", "C")]
check(answer)''',
viz='''# Johnson 動畫：先畫勢能 h，再在縮減成本圖上跑 Dijkstra，最後換回原本的耗電
JPOS = {"S": (0, 0), "A": (1, 1), "B": (1, -1), "C": (2, 1), "T": (2.6, -0.8)}
R = build([(u, v, w + h[u] - h[v]) for u, v, w in JE], directed=True)
dist, prev, frames = dijkstra_frames(R, "S")
pre = [dict(dist=h, title="potentials h from Bellman-Ford (virtual source q)")]
post = [dict(dist={v: dist[v] - h["S"] + h[v] for v in R}, done=set(R), path=path_to(prev, "T"),
             title=f"back to original energy: d(S,T) = {fmt(dist['T'] - h['S'] + h['T'])}")]
display(animate(J, pre, label="h", pos=JPOS))
animate(R, frames + post, pos=JPOS)''',
answer=7),

dict(id="d2", tier="phd", title="電量上限 12 的最短時間",
statement="本課的走道圖（時間不變），每條走道再加上耗電量：S–A 2、S–B 3、A–B 1、A–C 6、B–C 2、B–D 1、C–D 2、C–T 3、D–T 1。電量上限 R = 12。S 到 T 的最短時間是幾分鐘？請自己寫出帶支配規則的標籤法（label-setting）。",
hint="每個節點保留多張標籤 (時間, 耗電, 路徑)。新標籤若被同節點的某張標籤在時間與耗電上都不輸，就丟掉；耗電超過 R 也丟掉。",
starter='''BAT = {("S", "A"): 2, ("S", "B"): 3, ("A", "B"): 1, ("A", "C"): 6, ("B", "C"): 2,
       ("B", "D"): 1, ("C", "D"): 2, ("C", "T"): 3, ("D", "T"): 1}
G = build(EDGES)
for (u, v), r in BAT.items(): G[u][v]["r"] = r
R = 12

def label_setting(G, s, t, R):
    """回傳 t 上所有不被支配的標籤 [(時間, 耗電, 路徑)]。"""
    # TODO：用 heapq 依時間取出標籤；延伸到鄰居時檢查 (1) 耗電 <= R (2) 不走回頭路 (3) 支配
    ...

answer = None   # TODO：t 上耗電 <= R 的標籤中最短的時間''',
solution='''BAT = {("S", "A"): 2, ("S", "B"): 3, ("A", "B"): 1, ("A", "C"): 6, ("B", "C"): 2,
       ("B", "D"): 1, ("C", "D"): 2, ("C", "T"): 3, ("D", "T"): 1}
G = build(EDGES)
for (u, v), r in BAT.items(): G[u][v]["r"] = r
R = 12

def label_setting(G, s, t, R):
    labels = {v: [] for v in G}           # 每個節點目前留下的 (時間, 耗電)
    pq = [(0, 0, (s,))]
    while pq:
        time, res, path = heapq.heappop(pq)
        u = path[-1]
        if any(t2 <= time and r2 <= res for t2, r2, _ in labels[u]):
            continue                      # 被支配
        labels[u].append((time, res, path))
        if u == t: continue
        for v in G.neighbors(u):
            if v in path: continue        # 只走簡單路徑
            nt, nr = time + G[u][v]["weight"], res + G[u][v]["r"]
            if nr <= R: heapq.heappush(pq, (nt, nr, path + (v,)))
    return labels[t]

front = label_setting(G, "S", "T", R)
for lab in front: print(lab)
answer = min(t for t, r, _ in front)
check(answer)''',
viz='''# 所有簡單路徑的 (時間, 耗電)；Pareto 前緣用紅色連起來，灰色區域是 R = 12 不允許的
pts = []
for p in nx.all_simple_paths(G, "S", "T"):
    pts.append((sum(G[a][b]["weight"] for a, b in zip(p, p[1:])), sum(G[a][b]["r"] for a, b in zip(p, p[1:]))))
pts = np.array(pts)
pareto = sorted(label_setting(G, "S", "T", 99)[:])
plt.figure(figsize=(6, 4))
plt.scatter(pts[:, 0], pts[:, 1], color="#b9b5a2", label="simple paths")
plt.plot([p[0] for p in pareto], [p[1] for p in pareto], "o-", color="#e4572e", label="Pareto front")
plt.axhspan(R, pts[:, 1].max() + 1, color="grey", alpha=.15, label=f"battery > R = {R}")
plt.xlabel("time (min)"); plt.ylabel("battery"); plt.legend(); plt.grid(alpha=.3); plt.show()''',
answer=14),

dict(id="d3", tier="phd", title="有幾條候選路線不超過 15 分鐘",
statement="本課的走道圖（只看時間）。用 Yen 演算法依序列出 S 到 T 的簡單路徑，長度 ≤ 15 分鐘的共有幾條？",
hint="第 1 短是 13 分。<code>nx.shortest_simple_paths</code> 就是 Yen 演算法，依長度遞增產生路徑，數到超過 15 就停。也可以自己實作 Yen 再和它比對。",
starter='''G = build(EDGES)

# TODO：用 nx.shortest_simple_paths(G, "S", "T", weight="weight") 依序取路徑，數長度 <= 15 的條數
answer = None''',
solution='''G = build(EDGES)
length = lambda p: sum(G[a][b]["weight"] for a, b in zip(p, p[1:]))
found = []
for p in nx.shortest_simple_paths(G, "S", "T", weight="weight"):   # Yen：長度遞增
    if length(p) > 15: break
    found.append((length(p), "-".join(p)))
for f in found: print(f)
answer = len(found)
check(answer)''',
viz='''# 動畫：Yen 依序吐出第 k 短路徑
paths = [p for _, p in zip(range(8), nx.shortest_simple_paths(G, "S", "T", weight="weight"))]
frames = [dict(path=p, done=set(p), title=f"k = {k + 1}: {'-'.join(p)}  ({length(p)} min)") for k, p in enumerate(paths)]
animate(G, frames, interval=1100)''',
answer=6),
]
