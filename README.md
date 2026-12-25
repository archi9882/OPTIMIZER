# OPTIMIZER

Gogogo

這個 repo 是一份學習與作品集計畫，目標是補齊「最佳化工程師」職缺的技能，並做出一套能放進履歷的專案。主專案是 **APS-lite**：一套生產計畫與排程系統，資料從仿 ERP 資料庫進來，經過兩段最佳化，結果寫回給 MES 派工。

## 這個 repo 裡有什麼

| 路徑 | 內容 |
| --- | --- |
| `docs/learning-path.md` | 完整計畫：職缺技能拆解、6 階段學習路徑、作品集專案、AI 協作流程、技能對照表、展示方法 |
| `docs/nodes/big-m-example.md` | 示範知識節點（Big-M 與二元變數），展示每個節點的格式 |
| `notebooks/` | 每一課的 notebook（`dijkstra`、`lp-vertex`、`big-m`、`optimizers`、`dfo-chooser`），與網站課程內容一致；`lesson_template.ipynb` 是新課範本 |
| `notebooks/exercises/` | **每一題練習一本 notebook**（大學生／碩士生／博士生／實務，每課 12 題），含解題骨架、自動檢查、參考解答與迭代動畫；索引見 `notebooks/exercises/README.md` |
| `tools/build_exercise_notebooks.py` | 從 `tools/exercise_specs_*.py` 產生練習 notebook；`--test` 會執行每題參考解答，確認答案和網站一致 |
| `notebooks/world-tree/` | **最佳化演算法世界樹**的 notebook，28 個節點各一本：偽代碼、可執行的 Python、逐步動畫；索引見 `notebooks/world-tree/README.md` |
| `tools/build_world_tree.py` | 執行 `tools/world_tree/` 裡的演算法並逐行錄下過程，產生世界樹的網站動畫與 notebook；`--test` 會執行每本 notebook |
| `requirements.txt` | 本機執行 notebook 需要的套件 |
| `Dockerfile`、`docker-compose.yml` | 用 Docker 跑 JupyterLab 的本機環境 |
| `site/` | 互動教學網站（GitHub Pages），分步動畫、練習自動檢查、展示範例；說明見 `site/README.md`。**新課 PR 需在 `site/js/updates.js` 加一筆提醒紀錄**，網站右上角鈴鐺才會顯示新課與 PR 連結 |

## 怎麼跑 notebook

**學習課程與練習：用 Colab。** 網站每一課開頭都有「在 Colab 開啟」按鈕，每一題練習的答題列也有「在 Colab 做這題」，點了就能在瀏覽器執行，不用安裝（練習 notebook 只用 Colab 內建的 numpy、scipy、networkx、matplotlib）。需要 Gurobi 的課，第一格會用 `%pip install -q gurobipy` 安裝 pip 版，它內建限制規模的授權（約 2,000 個變數與限制），課程的小模型都夠用。

| 課程 | Colab |
| --- | --- |
| 階段 1：Dijkstra 最短路徑 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/dijkstra.ipynb) |
| 階段 2：LP 最佳頂點 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/lp-vertex.ipynb) |
| 階段 2：Big-M 與二元變數 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/big-m.ipynb) |
| 階段 3 選修：最佳化器演進，從 GD 到 Muon | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/optimizers.ipynb) |
| 階段 3 選修：沒有梯度時怎麼選方法 | [![在 Colab 開啟](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/dfo-chooser.ipynb) |

前四課的每一題練習（共 48 題）各有一本 Colab notebook，索引見 [`notebooks/exercises/README.md`](notebooks/exercises/README.md)。

**實務層與大型模型：改用本機。** 要接資料庫、跑大規模模型或調求解器參數時，本機環境比較穩定。需要 Python 3.10 以上：

```bash
git clone https://github.com/archi9882/optimizer.git
cd optimizer
python -m venv .venv
source .venv/bin/activate          # Windows：.venv\Scripts\activate
pip install -r requirements.txt
jupyter lab notebooks/
```

**或用 Docker（不用在本機裝 Python）：**

```bash
docker compose up --build
```

打開 http://localhost:8888 就是 JupyterLab，repo 整個掛進容器，改過的 notebook 和 `portfolio/` 的圖都會留在本機。停止用 `Ctrl+C`，或 `docker compose down`。

Gurobi 授權不會放進 repo 或映像檔。pip 版的限制授權不需設定；要跑大模型時，把自己申請的 `gurobi.lic`（學術授權或 WLS 授權）放在 repo 根目錄，再取消 `docker-compose.yml` 裡 `GRB_LICENSE_FILE` 那幾行的註解。`.gitignore` 已排除 `gurobi.lic`，不會被提交。注意：一般的學術授權綁定單一機器，在容器裡通常無法啟用，容器要用 Gurobi 的 WLS（Web License Service）學術授權。

模型超過 pip 版授權的規模時，到 Gurobi 網站申請免費學術授權，用 `grbgetkey` 啟用；或改用 `requirements.txt` 裡的開源求解器 HiGHS（`highspy`）與 OR-Tools。

## 每一課怎麼上

每一課是一個 30 到 60 分鐘的 notebook：

1. 情境：一段話說明要解決的工廠問題。
2. 知識節點：每個節點包含背景與定義、2 到 3 個範例、2 到 3 題練習。
3. 動手做：填空式程式格，跑完立即出現動畫、表格或數字。
4. 互動調參：用 ipywidgets 滑桿改參數，即時看結果變化。
5. 自我檢查：assert 自動判斷答案對錯。
6. 成果存檔：把圖或 GIF 存進 `portfolio/`。
7. 展示練習：用展示框架寫出這一課成果的 5 句說明。

每課的練習分三層難度：**大學生**（定義、直覺、手算）、**碩士生**（理論證明、複雜度、進階建模）、**博士生**（研究級方法：分解、凸包、內點法、演算法設計與分析）；另有**實務**分頁（真實規模、求解器調參、ERP 串接，對應 APS-lite 的一塊零件）。每一題都有對應的 Colab notebook，必要時附迭代動畫。細節見 `docs/learning-path.md` 的「三層架構」。

## 學習路徑（約 18 週）

以每週 10 到 15 小時估算。每個階段結束都要產出一個可以放進作品集的成果。

1. **第 1 到 2 週：Python 與演算法補強**。圖論、DP、貪婪、pandas、pytest。成果：Dijkstra 逐步擴展的動畫、背包問題的 DP 表格。
2. **第 3 到 6 週：LP / MILP 建模與 Solver**。單形法直覺、對偶與影子價格、Big-M 與指示限制、gurobipy、OR-Tools、HiGHS。成果：LP 目標線平移到最佳頂點的動畫、Branch and Bound 上下界收斂曲線。
3. **第 7 到 9 週：啟發式、Metaheuristics 與 Constraint Programming**。Greedy 與派工規則、Local Search、SA、Tabu Search、GA、CP-SAT。成果：Tabu Search 甘特圖逐步縮短的動畫、三種解法的比較表。選修：深度學習最佳化器演進（GD 到 Muon），接到需求預測模型。
4. **第 10 到 12 週：模型改善、敏感度與多目標**。緊縮建模、valid inequalities、MIP start、Gurobi tuning、加權法、ε-constraint。選修：NVIDIA 開源 GPU 求解器 [cuOpt](https://github.com/NVIDIA/cuopt) 對比 Gurobi。成果：建模前後加速報告、Pareto 散點圖。
5. **第 13 到 15 週：分解法**。Column Generation（cutting stock）、Benders Decomposition（容量限制設施選址）。成果：Column Generation 逐輪新增切割樣式的表格、Benders 上下界收斂動畫。
6. **第 16 到 18 週：企業系統整合與收尾**。SQL（PostgreSQL）、ERP / APS / MES 分工（ISA-95 層級）、BOM、途程、工單、MRP、FastAPI、Docker、Streamlit。成果：BOM 展開表、即時重排的甘特圖與 KPI 儀表板。

## 主專案：APS-lite

- **資料層**：PostgreSQL 仿 ERP 資料表（料號、BOM、途程、機台、工作日曆、客戶訂單、工單），附合成資料產生器，規模可從 10 張工單調到 1,000 張。
- **模組 A，主生產計畫（MILP）**：多期、多產品批量規劃，含產能、庫存、缺貨、換線成本，用 Gurobi 求解，並回答「多一台機台值多少錢」。
- **模組 B，細排程**：彈性 Job-shop 含換線時間與交期。小規模用 MILP，中規模用 OR-Tools CP-SAT，大規模用 Tabu Search 或 GA，並以 Greedy 派工規則當基準線。
- **模組 C，多目標與情境**：總延遲、換線次數、加班成本三個目標，用 ε-constraint 畫 Pareto 前緣；急單插單、機台故障兩種 what-if 情境。
- **模組 D，整合與展示**：FastAPI 提供排程 API，Streamlit 顯示甘特圖、KPI 與 Pareto 圖，結果寫回資料庫的派工單資料表。
- **Benchmark 報告**：不同規模下各解法的求解時間、最佳性差距（gap）與延遲指標，加上建模前後的加速比，這份表格就是 Model Improvement 的證據。

```
資料從 ERP 進，經兩段最佳化，寫回給 MES

[仿 ERP 資料庫] → [模組 A 主生產計畫] → [模組 B 細排程] → [派工單寫回 DB]
                                         ↑ 情境參數
[LLM what-if 介面] → [模組 D API 與儀表板] → [模組 C 多目標與情境]
                         ↑ 觸發求解
```

進階方法 notebook（兩個）：

- **Cutting stock + Column Generation**：原料裁切，與完整模型比較規模可擴展性。
- **產能／設施規劃 + Benders Decomposition**：多廠區產能配置，展示主問題與子問題的切割與收斂曲線。

## AI 協作流程

AI 在這個專案有兩個角色：開發時的協作夥伴，以及系統內給業務人員用的自然語言 what-if 介面。

| 工作 | AI 負責 | 你負責 |
| --- | --- | --- |
| 業務規則轉數學式 | 提出初版公式與替代寫法 | 逐條推導確認，寫進 `docs/formulation.md` |
| 模型程式 | 產生 gurobipy / CP-SAT 程式骨架 | 審閱每條限制是否對應公式 |
| 測試 | 產生單元測試與邊界案例、合成資料 | 寫一支獨立於模型的可行性檢查器 |
| Benchmark | 產生實驗框架與圖表程式 | 設計實驗、解讀結果 |
| Code review | 用 Claude Code 審 PR、提出效能建議 | 決定採納哪些 |
| 文件 | 草擬 README 與 API 說明 | 修改成自己的語氣 |

關鍵紀律：AI 寫的限制式一律經過可行性檢查器驗證，面試時能說明每一條限制的來由。在 repo 放 `CLAUDE.md`（專案規範）與 `AI_WORKFLOW.md`（記錄哪些工作由 AI 協助、如何驗證、哪些 AI 建議被退回及原因），這份紀錄本身就是「導入 AI 協作」的證據。

系統內的 AI 功能：自然語言 what-if。

- 業務人員輸入「如果 M3 下週二停機一天，哪些訂單會延遲？」。
- LLM 透過 tool use 呼叫排程 API，把問題轉成參數變更。
- 重新求解後，LLM 根據結果與對偶值用業務語言解釋差異。
- 數字一律來自 solver，LLM 只負責翻譯與說明，這個分界要寫在 README。

## 職缺技能對照

| 職缺要求 | 在哪裡展示 | 學習階段 |
| --- | --- | --- |
| Python、資料結構與演算法 | 全專案程式碼、排程模擬器、測試 | 第 1 到 2 週 |
| LP / MILP 建模 | 模組 A 主生產計畫、`docs/formulation.md` | 第 3 到 6 週 |
| Gurobi / CPLEX / OR-Tools | 模組 A（Gurobi）、模組 B（CP-SAT） | 第 3 到 9 週 |
| Heuristics、Greedy、Local Search | 模組 B 派工規則與 Tabu Search | 第 7 到 9 週 |
| 改善求解效能與決策品質 | Benchmark 報告、建模前後加速比 | 第 10 到 12 週 |
| 結果分析，與 ERP / SCM / APS 及業務團隊合作 | 資料層、what-if 介面、一頁主管摘要 | 第 16 到 18 週 |
| 加分：製造業、SQL、多目標、敏感度分析 | 資料庫整合、模組 C Pareto 與影子價格 | 全程 |
| 加分：CP、Metaheuristics、Benders、Column Generation | 模組 B、兩個進階 notebook | 第 7 到 15 週 |
| 加分：ERP、SCM、APS、MES 知識 | 資料表設計、派工單寫回流程 | 第 16 到 18 週 |

## 像專家一樣展示成果

專家展示和新手展示的差別，在於先講結論與數字、有對照基準、交代取捨與限制。

**展示框架：** 問題、模型、結果、取捨。第一句就講結果和數字，例如「300 張工單、12 台機台，人工排程平均延遲 2.3 天，模組 B 把它壓到 0.4 天」（數字以實際實驗為準）。

**依聽眾調整重點：**

| 聽眾 | 他想知道什麼 | 你該拿出什麼 |
| --- | --- | --- |
| 技術面試官 | 建模是否正確、為什麼選這個解法 | 數學式文件、benchmark 表、設計決策紀錄 |
| 業務或主管 | 省多少錢、交期改善多少 | 一頁摘要、KPI 前後對照、what-if 示範 |
| 工程師同事 | 怎麼跑、怎麼改、模組怎麼分 | README、架構圖、repo 結構、測試 |

**各階段的展示作業：**

| 階段 | 展示作業 | 練習的專家能力 |
| --- | --- | --- |
| 1 Python 與演算法 | 一行指令就能跑的 README，附測試結果 | 可重現性 |
| 2 LP / MILP | `docs/formulation.md`：符號表、數學式、每條限制一句業務解釋 | 把模型講清楚 |
| 3 啟發式與 CP | Benchmark 表加一份設計決策紀錄（ADR），說明為何選 Tabu 或 CP-SAT | 交代取捨 |
| 4 模型改善與多目標 | 給非技術主管的一頁摘要，含 Pareto 圖與建議方案 | 用業務語言說結果 |
| 5 分解法 | 一篇技術部落格，用動畫解釋 Column Generation 或 Benders | 把難的東西講簡單 |
| 6 系統整合 | 架構圖、3 分鐘 demo 影片、10 分鐘面試簡報與講稿 | 完整作品發表 |

**專家級 repo 結構範本：**

```
aps-lite/
├── README.md            # 一句話價值、結果截圖、一行啟動指令
├── CLAUDE.md            # AI 協作規範
├── AI_WORKFLOW.md       # AI 協作紀錄
├── docs/
│   ├── formulation.md   # 數學模型
│   ├── architecture.md  # 架構圖與模組說明
│   └── adr/             # 設計決策紀錄
├── src/aps/
│   ├── data/            # 資料庫讀寫
│   ├── planning/        # 模組 A：主生產計畫 MILP
│   ├── scheduling/      # 模組 B：MILP、CP-SAT、Tabu
│   ├── analysis/        # 模組 C：多目標與情境
│   └── api/             # 模組 D：FastAPI
├── tests/               # 含獨立的可行性檢查器
├── benchmarks/          # 實驗腳本與結果表
├── notebooks/           # 18 週的教學 notebook
├── portfolio/           # 每課存下的圖與 GIF
└── docker-compose.yml
```

面試官打開 repo 的前 30 秒只會看 README 的第一個畫面，所以結果圖與改善數字要放在最上面。

## 狀態

目前是計畫與範例階段，程式碼尚未開始。下一步：

- [ ] 建立 `docs/formulation.md` 並寫第一個 LP 範例
- [ ] 做第一課 notebook：LP 可行域加目標函數動畫
- [ ] 寫 pytest 檢查腳本，確認每個知識節點有背景、範例與練習
- [ ] 申請 Gurobi 學術授權，或先用 OR-Tools 與 HiGHS
