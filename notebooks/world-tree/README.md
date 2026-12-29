# 世界樹 notebook 索引

由 `tools/build_world_tree.py` 產生（內容請改 `tools/world_tree/` 再重跑）。每本都有簡介、偽代碼、可執行的 Python 與逐步動畫。
圖形動畫在[網站的世界樹](https://archi9882.github.io/OPTIMIZER/lessons/world-tree.html)。只用 Colab 內建套件。

## 用導數資訊

| 枝幹 | 演算法 | Colab |
| --- | --- | --- |
| 一階：只看坡度 | 梯度下降 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/gd.ipynb) |
| 一階：只看坡度 | Momentum | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/momentum.ipynb) |
| 一階：只看坡度 | AdaGrad | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/adagrad.ipynb) |
| 一階：只看坡度 | RMSProp | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/rmsprop.ipynb) |
| 一階：只看坡度 | Adam | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/adam.ipynb) |
| 一階：只看坡度 | AdamW | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/adamw.ipynb) |
| 二階：也看彎曲 | 牛頓法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/newton.ipynb) |
| 二階：也看彎曲 | BFGS | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bfgs.ipynb) |
| 二階：也看彎曲 | L-BFGS | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/lbfgs.ipynb) |
| 二階：也看彎曲 | 信賴域法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/trust.ipynb) |
| 二階：也看彎曲 | 共軛梯度 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/cg.ipynb) |
| 有限制條件 | 拉格朗日與 KKT | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/kkt.ipynb) |
| 有限制條件 | 內點法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/interior.ipynb) |
| 有限制條件 | SQP | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/sqp.ipynb) |
| 有限制條件 | ADMM | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/admm.ipynb) |

## 結構特殊，精確求解

| 枝幹 | 演算法 | Colab |
| --- | --- | --- |
| 線性與凸規劃 | 單純形法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/simplex.ipynb) |
| 線性與凸規劃 | 二次規劃 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/qp.ipynb) |
| 線性與凸規劃 | SOCP | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/socp.ipynb) |
| 線性與凸規劃 | 半正定規劃 SDP | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/sdp.ipynb) |
| 整數規劃 | 分支定界 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bnb.ipynb) |
| 整數規劃 | Big-M 建模 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bigm.ipynb) |
| 整數規劃 | 割平面 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/cut.ipynb) |
| 整數規劃 | 分支切割 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bcut.ipynb) |
| 圖上的問題 | Dijkstra | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/dijkstra.ipynb) |
| 圖上的問題 | Bellman–Ford | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bellman.ipynb) |
| 圖上的問題 | 最小生成樹 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/mst.ipynb) |
| 圖上的問題 | 網路流 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/maxflow.ipynb) |
| 遞推與約束 | 動態規劃 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/dp.ipynb) |
| 遞推與約束 | 約束規劃 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/cp.ipynb) |

## 無梯度（黑箱）

| 枝幹 | 演算法 | Colab |
| --- | --- | --- |
| 局部搜尋 | Nelder–Mead | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/nm.ipynb) |
| 局部搜尋 | 模式搜尋 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/pattern.ipynb) |
| 局部搜尋 | Powell 法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/powell.ipynb) |
| 模型輔助 | 貝氏最佳化 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bo.ipynb) |
| 模型輔助 | TPE | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/tpe.ipynb) |
| 族群與進化 | 遺傳演算法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/ga.ipynb) |
| 族群與進化 | 差分進化 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/de.ipynb) |
| 族群與進化 | CMA-ES | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/cmaes.ipynb) |
| 仿生旁支 | 粒子群 PSO | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/pso.ipynb) |
| 仿生旁支 | 蟻群 ACO | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/aco.ipynb) |
| 仿生旁支 | 螢火蟲 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/firefly.ipynb) |
| 仿生旁支 | 灰狼 GWO | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/gwo.ipynb) |
| 單點隨機 | 模擬退火 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/sa.ipynb) |
| 單點隨機 | 禁忌搜尋 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/tabu.ipynb) |

## 樹冠：混合與現代

| 枝幹 | 演算法 | Colab |
| --- | --- | --- |
| 混合與現代 | 混合啟發式 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/memetic.ipynb) |
| 混合與現代 | L-SHADE | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/lshade.ipynb) |
| 混合與現代 | NSGA-II | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/nsga2.ipynb) |
| 混合與現代 | 強化學習 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/qlearn.ipynb) |
