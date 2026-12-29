# 互動教學網站

純靜態網站（HTML、CSS、原生 JavaScript），不需要建置步驟。

- 本機預覽：`python -m http.server -d site 8000`，打開 http://localhost:8000
- 部署：合併到 main 後由 `.github/workflows/pages.yml` 發布到 GitHub Pages（第一次需在 repo 的 Settings → Pages 把 Source 設為 GitHub Actions）

## 結構

| 路徑 | 內容 |
| --- | --- |
| `index.html` | 課程大綱，6 階段，進度存在瀏覽器 localStorage |
| `js/updates.js` | 提醒資料與右上角鈴鐺（由 `course.js` 自動載入，每頁都會顯示） |
| `js/course.js` | 課程資料（新增一課：在這裡加一筆並填 `href`） |
| `js/player.js` | 通用分步播放器：上一步、下一步、重播、時間軸、先想再看選擇題、可分享的 `#step-N` 網址 |
| `js/lp.js` | 兩變數 LP 的幾何工具與 SVG 繪圖 |
| `js/tiers.js` | 課程頁的「大學生／碩士生／博士生／實務」分頁切換，`?tier=grad`、`?tier=phd`、`?tier=pro` 可直接分享某一層 |
| `js/stepper.js` | 迭代動畫元件（上一步、播放、下一步、時間軸），一頁可放多個，用在博士生層的演算法迭代 |
| `js/graph.js` | 加權圖的 Dijkstra（含事件紀錄）與 SVG 繪圖（邊可用 `label`、`color`、`dash` 標出題目改動的地方） |
| `js/figs.js` | 範例與練習旁的示意圖工具：座標圖、長條、甘特圖、方塊流程圖、熱度矩陣；`FIG.render` 依 `data-fig` 名稱畫圖 |
| `js/figs-<課程>.js` | 各課每個範例與練習的示意圖（`figs-dijkstra.js`、`figs-lp.js`、`figs-bigm.js`、`figs-optim.js`），在課程頁的主程式之後載入 |
| `js/optim.js` | 七種最佳化器、三個損失曲面、軌跡模擬與等高線繪圖 |
| `js/optim-ui.js` | 最佳化器課的七代時間軸（點一代跳到那一步）與同場比較台 |
| `js/dfo-chooser.js` | 無梯度方法選擇課的互動流程圖：節點內容、工廠情境與走錯時的提示都在檔案開頭的 `NODES`、`CASES` |
| `js/world-tree.js`、`css/world-tree.css` | 世界樹的導覽、執行台（畫面、變數、偽代碼、Python 同步）與說明 |
| `js/world-tree-data.js`、`data/world-tree/` | 世界樹的文字與每個節點的動畫，由 `tools/build_world_tree.py` 產生，**不要直接改** |
| `lessons/world-tree.html` | 總覽：最佳化演算法世界樹，`#gd`、`#bnb` 這類網址可直接分享某個節點 |
| `lessons/dijkstra.html` | 階段 1：Dijkstra 最短路徑 |
| `lessons/lp-vertex.html` | 完整示範課：LP 最佳頂點 |
| `lessons/optimizers.html` | 階段 3 選修：最佳化器演進，從 GD 到 Muon |
| `lessons/dfo-chooser.html` | 階段 3 選修：沒有梯度時怎麼選方法。單頁短課，用 6 個情境代替四個層級的數值練習 |

## 新課 PR 必做：加一筆提醒

每個新增課程的 PR，除了在 `js/course.js` 填 `href`，也要在 `js/updates.js` 的 `UPDATES` 最上面加一筆：

```js
{ id: "2026-12-20-shadow-price", date: "2026-12-20", lesson: "shadow-price",
  title: "對偶與影子價格：多一小時產能值多少錢",
  pr: "https://github.com/archi9882/optimizer/pull/N" },
```

右上角鈴鐺會出現未讀數字，點開是提醒清單，附課程與 PR 連結；打開清單即記為已讀（存在 localStorage）。`lesson` 對應的課在 `course.js` 還沒有 `href` 時標「待合併」只給 PR 連結；不屬於單一課程的提醒可省略 `lesson`。

## 每一課的格式

1. 分步動畫：情境 → 背景與定義 → 2–3 個範例（含一題先想再看）→ 小結
2. 練習 2–3 題，數值答案自動檢查
3. 用 Solver 驗證：程式碼、輸出、業務解讀表
4. 像專家一樣展示：新手版與專家版對照、5 句說明、程式架構

以上是**大學生層**。每課另有三個分頁，格式都是背景與定義、2–3 個範例、3 題自動檢查練習：

- **碩士生層**（`data-tier="grad"`）：理論與證明、複雜度、進階建模
- **博士生層**（`data-tier="phd"`）：研究級方法與演算法分析，至少一個 `createStepper` 迭代動畫
- **實務層**（`data-tier="pro"`）：開頭用 `.aps-map` 標出這課是 APS-lite 的哪塊零件，再講真實規模、調參、ERP 串接

每課開頭的 `.colab-btn` 按鈕連到 `notebooks/<課名>.ipynb`，新課要一併建立 notebook。

新課照抄任一課的 `.tier-tabs` 與四個 `.tier-panel`，練習 id 用 `e1`–`e3`（大學生）、`g1`–`g3`（碩士生）、`d1`–`d3`（博士生）、`p1`–`p3`（實務），並載入 `js/tiers.js`、`js/stepper.js`。

## 每個範例與練習都要有圖

大學生層的主範例在分步動畫裡；其餘每個「範例」卡片與每題練習，都放一張示意圖，格式：

```html
<figure class="fig"><div class="fig-svg" data-fig="dj-e1"></div><figcaption><b class="look">看圖</b>白話說明：圖上該看哪裡</figcaption></figure>
```

- 圖在 `js/figs-<課程>.js` 的 `FIG.render({ "dj-e1": el => ... })` 裡畫，優先重用 `GR.draw`、`LPG.draw`、`BM.*` 與 `FIG` 的工具，保持同一套顏色
- 練習的圖只畫題目情境（改了哪條邊、哪條限制），**不畫出答案**
- 說明寫給高中生：先說圖上每個顏色是什麼，再說要看哪裡
- 兩張圖並排用 `.fig-row`，手機上會自動上下疊

## 世界樹：新增或補完一個節點

動畫是把範例程式真的執行一遍、逐行錄下來的，所以程式改了，動畫會跟著改。

1. 在 `tools/world_tree/` 的 `grad.py`、`exact.py` 或 `dfo.py` 加一個節點：程式碼行尾寫 `#@n`，表示對應偽代碼第 n 行，執行完要拍一格；`view` 用 `viz.py` 的圖元畫出當下畫面
2. 在 `content.py` 把 id 放進 `TRUNKS`，並補 `TRIES`。目前 47 個節點都有動畫；新節點如果只先寫簡介，放在 `SUMMARY`，補完後要從那裡移走
3. 執行 `python tools/build_world_tree.py --test`（需要 numpy、scipy、matplotlib、nbclient、ipykernel）

## 每題練習的 Colab

`mountExercise(card, 課程 id, 練習 id, check)` 會在答題列自動加上「在 Colab 做這題」，連到 `notebooks/exercises/<課程 id>/<練習 id>.ipynb`。新增或修改練習時：

1. 在 `tools/exercise_specs_<課程>.py` 寫題目、解題骨架、參考解答、動畫（答案和頁面上 `mountExercise` 的值一致）
2. 執行 `python tools/build_exercise_notebooks.py --test`：產生 notebook，並執行每題參考解答確認答案正確

## 寫作原則：高中生讀得懂、記得住

所有內文至少要讓高中生讀得懂，並且記得住。深度內容不刪，改成「先白話、再嚴謹」的層次：

1. **先白話**：每個層級分頁（以及動畫裡的新觀念）先放一個 `.plain` 藍框，用生活比喻講直覺，例如 Dijkstra 是「水從起點漫開」、Big-M 是「閘門的高度」、對偶是「把工時整包租走的租金」。
2. **再嚴謹**：正式定義、證明、複雜度放在後面的卡片，標籤寫「再嚴謹 · 背景與定義」。
3. **名詞第一次出現就解釋**：用括號白話補一句，例如「NP-hard（目前沒有已知的快速解法，規模一大就很難）」。大學生層的動畫下方放 `.glossary` 名詞小辭典。
4. **句子短**：一句只講一件事，長句拆開；條件分兩行寫（「y = 0：…」「y = 1：…」）。
5. **幫助記憶**：每個層級的練習前放 `.memo` 黃框「記住這幾句」（3–4 條）；動畫最後一步的小結放一句口訣，例如「記暫定、挑最近、蓋章不回頭」。
