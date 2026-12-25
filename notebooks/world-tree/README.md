# 世界樹 notebook 索引

由 `tools/build_world_tree.py` 產生（內容請改 `tools/world_tree/` 再重跑）。每本都有簡介、偽代碼、可執行的 Python 與逐步動畫。
圖形動畫在[網站的世界樹](https://archi9882.github.io/OPTIMIZER/lessons/world-tree.html)。只用 Colab 內建套件。

## 用導數資訊

| 枝幹 | 演算法 | Colab |
| --- | --- | --- |
| 一階：只看坡度 | 梯度下降 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/gd.ipynb) |
| 一階：只看坡度 | Momentum | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/momentum.ipynb) |
| 一階：只看坡度 | Adam | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/adam.ipynb) |
| 二階：也看彎曲 | 牛頓法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/newton.ipynb) |
| 二階：也看彎曲 | BFGS | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bfgs.ipynb) |
| 有限制條件 | 內點法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/interior.ipynb) |
| 有限制條件 | ADMM | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/admm.ipynb) |

## 結構特殊，精確求解

| 枝幹 | 演算法 | Colab |
| --- | --- | --- |
| 線性與凸規劃 | 單純形法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/simplex.ipynb) |
| 線性與凸規劃 | 二次規劃 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/qp.ipynb) |
| 整數規劃 | 分支定界 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bnb.ipynb) |
| 整數規劃 | 割平面 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/cut.ipynb) |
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
| 模型輔助 | 貝氏最佳化 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/bo.ipynb) |
| 族群與進化 | 遺傳演算法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/ga.ipynb) |
| 族群與進化 | 差分進化 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/de.ipynb) |
| 族群與進化 | CMA-ES | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/cmaes.ipynb) |
| 仿生旁支 | 粒子群 PSO | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/pso.ipynb) |
| 單點隨機 | 模擬退火 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/sa.ipynb) |
| 單點隨機 | 禁忌搜尋 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/tabu.ipynb) |

## 樹冠：混合與現代

| 枝幹 | 演算法 | Colab |
| --- | --- | --- |
| 混合與現代 | NSGA-II | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/nsga2.ipynb) |
| 混合與現代 | 強化學習 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/qlearn.ipynb) |
