# 練習 notebook 索引

每一題練習都有一本自己的 notebook，由 `tools/build_exercise_notebooks.py` 產生（改題目請改 `tools/exercise_specs_*.py` 再重跑，不要直接改 .ipynb）。
練習分三層難度：**大學生**（定義、直覺、手算）、**碩士生**（理論與證明、複雜度）、**博士生**（研究級方法、演算法設計與分析），另有**實務**題對應 APS-lite。
只用 Colab 內建的 numpy、scipy（HiGHS）、networkx、matplotlib，不需要安裝或授權。

## Dijkstra：一步步擴展最短路徑

| 層級 | 題目 | Colab |
| --- | --- | --- |
| 大學生 · 基礎 | C–D 走道封閉 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/e1.ipynb) |
| 大學生 · 應用 | A–C 走道變慢 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/e2.ipynb) |
| 大學生 · 延伸 | 捷徑最多能多慢 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/e3.ipynb) |
| 碩士生 · 基礎 | 反例的真正答案 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/g1.ipynb) |
| 碩士生 · 應用 | 有幾條邊是「緊」的 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/g2.ipynb) |
| 碩士生 · 延伸 | Bellman–Ford 最多鬆弛幾次 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/g3.ipynb) |
| 博士生 · 基礎 | 下坡更陡之後的縮減成本 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/d1.ipynb) |
| 博士生 · 應用 | 電量上限 12 的最短時間 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/d2.ipynb) |
| 博士生 · 延伸 | 有幾條候選路線不超過 15 分鐘 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/d3.ipynb) |
| 實務 · 基礎 | 工站間搬運時間 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/p1.ipynb) |
| 實務 · 應用 | 換個順序，完工時間變多少 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/p2.ipynb) |
| 實務 · 延伸 | J2 先做，再加上搬運時間 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/dijkstra/p3.ipynb) |

## LP 的最佳解為什麼落在頂點

| 層級 | 題目 | Colab |
| --- | --- | --- |
| 大學生 · 基礎 | A 的專用線只剩 1 小時 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/e1.ipynb) |
| 大學生 · 應用 | 烤漆線加班 1 小時值多少錢 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/e2.ipynb) |
| 大學生 · 延伸 | A 的利潤漲到多少，最佳解會換頂點 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/e3.ipynb) |
| 碩士生 · 基礎 | B 的利潤變 6，B 線的影子價格 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/g1.ipynb) |
| 碩士生 · 應用 | 有幾個基本解是不可行的 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/g2.ipynb) |
| 碩士生 · 延伸 | 弱對偶：不解模型就拿到上界 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/g3.ipynb) |
| 博士生 · 基礎 | 退化頂點有幾個基底 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/d1.ipynb) |
| 博士生 · 應用 | Klee–Minty：Dantzig 規則要幾次樞紐 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/d2.ipynb) |
| 博士生 · 延伸 | μ 要降到多小才夠準 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/d3.ipynb) |
| 實務 · 基礎 | 工作日曆換算可用產能 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/p1.ipynb) |
| 實務 · 應用 | 影子價格保證到幾小時 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/p2.ipynb) |
| 實務 · 延伸 | 加班 12 小時真的划算嗎 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/lp-vertex/p3.ipynb) |

## Big-M 與二元變數的邏輯限制

| 層級 | 題目 | Colab |
| --- | --- | --- |
| 大學生 · 基礎 | 產品 A 與 B 最多只能生產其中一種 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/e1.ipynb) |
| 大學生 · 應用 | M 放大之後，LP 鬆弛上界變成多少 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/e2.ipynb) |
| 大學生 · 延伸 | 固定成本多高，只開一台反而比較便宜 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/e3.ipynb) |
| 碩士生 · 基礎 | 兩台機台的 LP 鬆弛值 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/g1.ipynb) |
| 碩士生 · 應用 | 加上切割之後 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/g2.ipynb) |
| 碩士生 · 延伸 | 排序鬆弛的下界 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/g3.ipynb) |
| 博士生 · 基礎 | 固定成本 10 時的最佳乘數 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/d1.ipynb) |
| 博士生 · 應用 | 析取凸包的下界 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/d2.ipynb) |
| 博士生 · 延伸 | 弱建模的 LP 下界 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/d3.ipynb) |
| 實務 · 基礎 | 排序變數有幾個 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/p1.ipynb) |
| 實務 · 應用 | 從資料算 M | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/p2.ipynb) |
| 實務 · 延伸 | 幽靈產量最多幾件 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/big-m/p3.ipynb) |

## 最佳化器演進：從 GD 到 Muon

| 層級 | 題目 | Colab |
| --- | --- | --- |
| 大學生 · 基礎 | 用 GD 走兩步 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/e1.ipynb) |
| 大學生 · 應用 | 慣性最多讓你快幾倍 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/e2.ipynb) |
| 大學生 · 延伸 | AdaGrad 第 100 步還剩多長 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/e3.ipynb) |
| 碩士生 · 基礎 | 山谷更窄，學習率上限是多少 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/g1.ipynb) |
| 碩士生 · 應用 | 重球法每步縮成幾倍 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/g2.ipynb) |
| 碩士生 · 延伸 | 忘了做偏差修正，第一步會怎樣 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/g3.ipynb) |
| 博士生 · 基礎 | 大梯度變成 5，平均遺憾是多少 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/d1.ipynb) |
| 博士生 · 應用 | 很小的奇異值，五次之後變多大 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/d2.ipynb) |
| 博士生 · 延伸 | 譜範數這把尺，最多能下降多少 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/d3.ipynb) |
| 實務 · 基礎 | AdamW 要多占多少記憶體 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/p1.ipynb) |
| 實務 · 應用 | 有幾個參數要留給 AdamW | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/p2.ipynb) |
| 實務 · 延伸 | 第 700 步的學習率 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/optimizers/p3.ipynb) |
