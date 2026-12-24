# 最佳化工程師：職缺逆推學習路徑與專案

這份文件是計畫的完整版本，與 [README](../README.md) 相同的內容也可在 claude.ai 的文件中編輯檢視。

## 職缺技能拆解

這個職缺的核心是「用 Python + Solver 把製造／供應鏈問題建成 MILP，並能用啟發式演算法補足大規模問題」，加分項集中在排程領域經驗、進階分解法與企業系統整合。

| 類別 | 技能 | 職缺原文出處 | 面試會怎麼驗證 |
| --- | --- | --- | --- |
| 必備 | Python、資料結構與演算法 | 技能與資格要求 | 白板題、程式碼品質 |
| 必備 | LP / MILP 原理與建模（對偶、Big-M、邏輯限制） | 技能與資格要求 | 現場把業務問題寫成數學式 |
| 必備 | Gurobi / CPLEX / OR-Tools 使用經驗 | 技能與資格要求 | 作品中的實際 solver 程式 |
| 必備 | Heuristics、Greedy、Local Search，能評估求解策略 | 技能與資格要求 | 「這題規模放大 100 倍怎麼辦？」 |
| 必備 | 改善求解效能與決策品質 | 職責：Model Improvement | 前後對照的 benchmark |
| 必備 | 結果分析、與 ERP / SCM / APS 及業務團隊合作 | 職責：Solution Analysis & Integration | 能否用業務語言解釋結果 |
| 加分 | 製造業、供應鏈、生產計畫或排程經驗 | 加分條件 | 專案題材是否貼近 |
| 加分 | SQL、資料庫與企業系統整合 | 加分條件 | 資料流與寫回設計 |
| 加分 | Multi-Objective、Sensitivity Analysis、Performance Tuning | 加分條件 | Pareto 圖、影子價格 |
| 加分 | Constraint Programming、Metaheuristics、Benders、Column Generation | 加分條件 | 進階方法 notebook |
| 加分 | ERP、SCM、APS、MES 知識 | 加分條件 | 資料表與術語 |

## 6 階段學習路徑

以每週 10 到 15 小時估算，約 18 週。每個階段都以一個可放進作品集的成果當作過關門檻。

1. **第 1 到 2 週：Python 與演算法補強**
   - 內容：pandas、numpy、heapq、圖論（最短路徑、拓撲排序）、DP、複雜度分析、pytest。
   - 看得到的成果：Dijkstra 逐步擴展節點的動畫；背包問題 DP 表格逐格填入的熱力圖；小型排程模擬器輸出的甘特圖。
   - 過關門檻：圖論、DP、貪婪各 10 題中等難度題目；排程模擬器附單元測試。
2. **第 3 到 6 週：LP / MILP 建模與 Solver**
   - 內容：單形法直覺、對偶與影子價格、Big-M 與指示限制、分段線性、對稱性。
   - 工具：gurobipy（學生可申請免費學術授權，pip 版內含有規模上限的授權）、OR-Tools、HiGHS；用 Pyomo 或 PuLP 體會與 solver 無關的寫法。
   - 教材：H.P. Williams《Model Building in Mathematical Programming》、Gurobi 官方 modeling-examples。
   - 看得到的成果：兩變數 LP 的可行域圖，目標函數線平移到最佳頂點的動畫；滑桿調整產能，影子價格與最佳解即時變化；Branch and Bound 上下界收斂曲線。
   - 過關門檻：用 gurobipy 與 OR-Tools 各實作 5 個經典模型（產品組合、設施選址、批量規劃、Job-shop、小型 VRP），每個都有結果表格與一張圖。
3. **第 7 到 9 週：啟發式、Metaheuristics 與 Constraint Programming**
   - 內容：Greedy 與派工規則（EDD、SPT）、Local Search（swap、insert、2-opt）、Simulated Annealing、Tabu Search、GA、OR-Tools CP-SAT 的 interval 變數與 NoOverlap。
   - 選修：最佳化器演進（GD、Momentum、AdaGrad、RMSProp、Adam、AdamW、Muon），用在 APS 上游的需求預測模型，並分清楚「最佳化器」與「solver」的分工。
   - 選修：無梯度方法選擇（貝氏最佳化、信賴域法、CMA-ES），用在調機台與模擬器參數。
   - 看得到的成果：Tabu Search 每次迭代後甘特圖逐步縮短的動畫；SA 的溫度與目標值雙軸曲線；GA 每代最佳值曲線；VRP 路線 2-opt 解開交叉的動畫。
   - 過關門檻：在公開 Job-shop 基準題（如 Taillard 題組）上，用一張比較表呈現 CP-SAT、MILP、Tabu 三種解法的時間與解品質。
4. **第 10 到 12 週：模型改善、敏感度與多目標**
   - 內容：緊縮建模與 valid inequalities、MIP start 暖啟動、Gurobi 參數與 tuning tool、對偶值與 RHS 範圍、情境分析；加權法、階層式目標（Gurobi setObjectiveN）、ε-constraint 畫 Pareto 前緣。
   - 選修：用開源的 GPU 求解器 [NVIDIA cuOpt](https://github.com/NVIDIA/cuopt) 解同一個 LP / MILP，與 Gurobi 比較時間。
   - 看得到的成果：兩種建模的上下界收斂曲線疊圖；求解時間與 gap 對照表；可點選的 Pareto 散點圖，點一下顯示對應排程；敏感度龍捲風圖。
   - 過關門檻：一份「建模 A 對 B」的加速報告，以及一張交期延遲與換線成本的 Pareto 圖。
5. **第 13 到 15 週：分解法**
   - 內容：Column Generation（以 cutting stock 為例，主問題與定價子問題）、Benders Decomposition（以容量限制設施選址為例，主問題與子問題的切割）。
   - 看得到的成果：Column Generation 每一輪新增切割樣式的表格與目標值下降曲線；Benders 上下界逐輪夾緊的動畫。
   - 過關門檻：兩個進階 notebook，每個都與完整模型比較，並說明何時分解法值得用。
6. **第 16 到 18 週：企業系統整合與收尾**
   - 內容：SQL（PostgreSQL）、ERP / APS / MES 分工（ISA-95 層級）、BOM、途程、工單、MRP 邏輯；FastAPI、Docker、Streamlit。
   - 看得到的成果：SQL 查詢出的 BOM 展開表；Streamlit 儀表板上即時重排的甘特圖與 KPI；what-if 提問前後的對照表。
   - 過關門檻：主專案端到端跑通，README 與 demo 影片完成，可以拿去投履歷。

## 主專案：APS-lite 生產計畫與排程系統

### 系統一句話

從仿 ERP 資料庫讀取訂單與產能，產出主生產計畫與細排程，比較不同解法與情境，結果寫回派工單資料表給 MES 執行。

### 模組

- **資料層**：PostgreSQL 仿 ERP 資料表（料號、BOM、途程、機台、工作日曆、客戶訂單、工單）。附合成資料產生器，規模可從 10 張工單調到 1,000 張。
- **模組 A，主生產計畫（MILP）**：多期、多產品批量規劃，含產能、庫存、缺貨、換線成本，用 Gurobi 求解。輸出週計畫，並以影子價格回答「多一台機台值多少錢」。
- **模組 B，細排程**：彈性 Job-shop，含換線時間與交期。小規模用 MILP，中規模用 OR-Tools CP-SAT，大規模用 Tabu Search 或 GA，並以 Greedy 派工規則當基準線。
- **模組 C，多目標與情境**：總延遲、換線次數、加班成本三個目標，用 ε-constraint 畫 Pareto 前緣。情境包含急單插單與機台故障。
- **模組 D，整合與展示**：FastAPI 提供排程 API，Streamlit 顯示甘特圖、KPI 與 Pareto 圖，結果寫回派工單資料表。
- **Benchmark 報告**：不同規模下各解法的求解時間、最佳性差距（gap）與延遲指標，加上建模前後的加速比。

### 架構

```
資料從 ERP 進，經兩段最佳化，寫回給 MES

[仿 ERP 資料庫] → [模組 A 主生產計畫] → [模組 B 細排程] → [派工單寫回 DB]
                                         ↑ 情境參數
[LLM what-if 介面] → [模組 D API 與儀表板] → [模組 C 多目標與情境]
                         ↑ 觸發求解
```

### 進階方法 notebook

- **Cutting stock + Column Generation**：原料裁切，與完整模型比較規模可擴展性，可接回主專案當原料準備步驟。
- **產能／設施規劃 + Benders Decomposition**：多廠區產能配置，展示主問題與子問題的切割與收斂曲線。

### 題材選擇建議

若有特定產業背景（例如半導體、PCB、食品、航運），把資料表的欄位與限制換成該產業的語言，例如半導體的 recipe 與 reticle 限制。面試時的說服力會比通用題材高很多。

## AI 協作流程

AI 在這個專案有兩個角色：開發時的協作夥伴，以及系統內給業務人員用的自然語言 what-if 介面。

### 開發時的分工

| 工作 | AI 負責 | 你負責 |
| --- | --- | --- |
| 業務規則轉數學式 | 提出初版公式與替代寫法 | 逐條推導確認，寫進 `docs/formulation.md` |
| 模型程式 | 產生 gurobipy / CP-SAT 程式骨架 | 審閱每條限制是否對應公式 |
| 測試 | 產生單元測試與邊界案例、合成資料 | 寫一支獨立於模型的可行性檢查器 |
| Benchmark | 產生實驗框架與圖表程式 | 設計實驗、解讀結果 |
| Code review | 用 Claude Code 審 PR、提出效能建議 | 決定採納哪些 |
| 文件 | 草擬 README 與 API 說明 | 修改成自己的語氣 |

**關鍵紀律**：AI 寫的限制式一律經過可行性檢查器驗證，面試時能說明每一條限制的來由。在 repo 放 `CLAUDE.md`（專案規範）與 `AI_WORKFLOW.md`（記錄哪些工作由 AI 協助、如何驗證、哪些 AI 建議被退回及原因），這份紀錄本身就是「導入 AI 協作」的證據。

### 系統內的 AI 功能：自然語言 what-if

- 業務人員輸入「如果 M3 下週二停機一天，哪些訂單會延遲？」。
- LLM 透過 tool use 呼叫排程 API，把問題轉成參數變更。
- 重新求解後，LLM 根據結果與對偶值用業務語言解釋差異。
- 數字一律來自 solver，LLM 只負責翻譯與說明，這個分界要寫在 README。

## 像專家一樣展示成果

每一課的第 7 步是「展示練習」：先看一段專家版說明與新手版對照，再用同一個框架寫出這課成果的 5 句說明。

**展示框架：問題、模型、結果、取捨。** 第一句就講結果和數字，數字以實際實驗為準。

| 聽眾 | 他想知道什麼 | 你該拿出什麼 |
| --- | --- | --- |
| 技術面試官 | 建模是否正確、為什麼選這個解法 | 數學式文件、benchmark 表、設計決策紀錄 |
| 業務或主管 | 省多少錢、交期改善多少 | 一頁摘要、KPI 前後對照、what-if 示範 |
| 工程師同事 | 怎麼跑、怎麼改、模組怎麼分 | README、架構圖、repo 結構、測試 |

### 各階段的展示作業

| 階段 | 展示作業 | 練習的專家能力 |
| --- | --- | --- |
| 1 Python 與演算法 | 一行指令就能跑的 README，附測試結果 | 可重現性 |
| 2 LP / MILP | `docs/formulation.md`：符號表、數學式、每條限制一句業務解釋 | 把模型講清楚 |
| 3 啟發式與 CP | Benchmark 表加一份設計決策紀錄（ADR），說明為何選 Tabu 或 CP-SAT | 交代取捨 |
| 4 模型改善與多目標 | 給非技術主管的一頁摘要，含 Pareto 圖與建議方案 | 用業務語言說結果 |
| 5 分解法 | 一篇技術部落格，用動畫解釋 Column Generation 或 Benders | 把難的東西講簡單 |
| 6 系統整合 | 架構圖、3 分鐘 demo 影片、10 分鐘面試簡報與講稿 | 完整作品發表 |

### 專家級 repo 結構範本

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

## 知識節點與每課格式

每課由 2 到 4 個知識節點組成，每個節點包含三段：背景與定義、2 到 3 個範例、2 到 3 題練習。每個節點再分成大學、研究所、實務三層（見下一節）。示範節點見 [big-m-example.md](nodes/big-m-example.md)。

每一課的固定結構：

1. 情境
2. 知識節點（重複 2 到 4 次）
3. 成果存檔到 `portfolio/`
4. 展示練習

教材檢核清單（計畫中，尚未實作）：

- [ ] 每個節點都有背景與定義
- [ ] 每個節點有 2 到 3 個範例，每個都有可見輸出
- [ ] 每個節點有 2 到 3 題練習，每題都有 assert 檢查
- [ ] 解答放在 `solutions/`，不在題目 notebook 裡
- [ ] 有展示練習，成果已存進 `portfolio/`

notebook 的程式格會標上 `definition`、`example`、`exercise` 標籤，之後由一支 pytest 腳本檢查數量。

## 分層架構：大學生、碩士生、博士生（練習難度）與實務

練習分三層難度：大學生、碩士生、博士生；另有實務分頁對應 APS-lite。網站課程頁上方用「大學生／碩士生／博士生／實務」分頁切換（網址加 `?tier=grad`、`?tier=phd` 或 `?tier=pro` 可直接分享某一層）。每一層都維持知識節點格式：背景與定義、2 到 3 個範例、3 題自動檢查的練習；**每一題練習都有自己的 Colab notebook**（`notebooks/exercises/`），含解題骨架、自動檢查、參考解答，演算法題附迭代動畫。

| 層級 | 重點 | 練習的能力 | 面試對應 |
| --- | --- | --- | --- |
| 大學生 | 定義、直覺、手算小例題、分步動畫 | 看懂、算得出來 | 「解釋一下 Big-M 是什麼」 |
| 碩士生 | 理論與證明、複雜度、進階建模（對偶與互補鬆弛、凸包與緊的建模、cutting plane、正確性證明） | 知道為什麼、何時會失效 | 「為什麼 M 要取最緊？這個演算法為什麼對？」 |
| 博士生 | 研究級方法與演算法分析（勢能與縮減成本、資源限制最短路徑、退化與 Klee–Minty、內點法中心路徑、拉格朗日鬆弛、析取凸包、強弱建模） | 能自己設計與分析方法 | 「LP 下界不夠好，你會怎麼分解或重新建模？」 |
| 實務 | 真實規模資料、求解器調參、效能取捨、與 ERP 串接 | 放進系統、量得出來 | 「規模放大 100 倍怎麼辦？資料從哪來？」 |

**實務層一律對應主專案 APS-lite**：ERP 工單 → MILP / CP-SAT 排程 → Tabu 改善 → 甘特圖與 KPI。每一課的實務層開頭標出它是哪一塊零件。

| 課程 | 碩士生層 | 博士生層 | 實務層：APS-lite 的哪塊零件 |
| --- | --- | --- | --- |
| LP 最佳頂點 | LP 基本定理、對偶、互補鬆弛、單形法複雜度（Klee–Minty） | 退化基底、Klee–Minty 樞紐次數、對數障礙與中心路徑（對偶間隙 = mμ） | 模組 A 主生產計畫的 LP 核心；工作日曆換算產能、演算法選擇、影子價格的適用範圍 |
| Dijkstra | 貪婪不變式的正確性證明、負權重反例、資料結構與複雜度、最短路徑的 LP 對偶 | Johnson 勢能與縮減成本、資源限制最短路徑（標籤法與支配）、Yen 前 k 短路徑 | 資料層的工站搬運時間矩陣；Tabu 的排程評估器（DAG 最長路徑與關鍵路徑） |
| Big-M | 凸包與理想建模、緊的建模、有效不等式與切割平面、排序 Big-M 的弱鬆弛 | 拉格朗日對偶與次梯度法（Geoffrion 定理）、Balas 析取凸包、倉庫選址強弱建模 | 模組 A 開機與換線決策、模組 B 小規模 MILP 排序；M 從 ERP 資料計算、變數規模與解法分界、容差造成的幽靈產量 |

學習建議：第一次上課先完成大學生層；碩士生層可以在該階段的過關門檻前補完；博士生層是加分題，適合準備研究型職缺面試或想把作品集做深的時候；實務層等到第 16 到 18 週整合時回頭對照，或直接當成 APS-lite 對應模組的實作規格。

## 技能對照表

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

## 下一步

- [ ] 建立 `docs/formulation.md` 並寫第一個 LP 範例
- [ ] 做第一課 notebook：LP 可行域加目標函數動畫
- [ ] 寫 pytest 檢查腳本，確認每個知識節點有背景、範例與練習
- [ ] 申請 Gurobi 學術授權，或先用 OR-Tools 與 HiGHS
