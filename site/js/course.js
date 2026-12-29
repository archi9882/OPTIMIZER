// 課程大綱：對應 docs/learning-path.md 的 6 階段。href 為 null 的課尚在建置中。
const COURSE = [
  {
    weeks: "第 1–2 週", title: "Python 與演算法補強",
    desc: "找最短路（圖論）、把大問題拆成小問題（動態規劃 DP）、每步挑眼前最好的（貪婪法），再加上 Python 資料處理與自動測試。這些是之後排程模擬器的基礎。",
    showcase: "一行指令就能跑的 README，附測試結果（可重現性）",
    lessons: [
      { id: "world-tree", title: "總覽 · 最佳化演算法世界樹：47 個節點都有逐行動畫，教你怎麼選、怎麼跑", href: "lessons/world-tree.html" },
      { id: "dijkstra", title: "Dijkstra：一步步擴展最短路徑", href: "lessons/dijkstra.html" },
      { id: "knapsack-dp", title: "背包問題 DP：表格逐格填入", href: null },
      { id: "dispatch-sim", title: "小型排程模擬器與甘特圖", href: null },
    ],
  },
  {
    weeks: "第 3–6 週", title: "LP / MILP 建模與 Solver",
    desc: "線性規劃（LP）：在資源有限下讓利潤最大；混合整數規劃（MILP）：再加上「要不要」的開關決策。學會看懂答案為什麼在角上、多一小時產能值多少錢（影子價格），並用 Gurobi、OR-Tools、HiGHS 等求解器實作。",
    showcase: "docs/formulation.md：符號表、數學式、每條限制一句業務解釋（把模型講清楚）",
    lessons: [
      { id: "lp-vertex", title: "LP 的最佳解為什麼落在頂點", href: "lessons/lp-vertex.html" },
      { id: "shadow-price", title: "對偶與影子價格：多一小時產能值多少錢", href: null },
      { id: "big-m", title: "Big-M 與二元變數的邏輯限制", href: "lessons/big-m.html" },
      { id: "bnb", title: "Branch and Bound 上下界收斂", href: null },
    ],
  },
  {
    weeks: "第 7–9 週", title: "啟發式、Metaheuristics 與 CP-SAT",
    desc: "問題太大、算不出最佳解時，改用「夠好又夠快」的方法：簡單派工規則、從一個解附近慢慢改進（Local Search、模擬退火 SA、禁忌搜尋 Tabu、基因演算法 GA），以及專門排時間表的 CP-SAT。",
    showcase: "Benchmark 表 + 設計決策紀錄 ADR（交代取捨）",
    lessons: [
      { id: "dispatch-rules", title: "派工規則 EDD / SPT 與基準線", href: null },
      { id: "tabu", title: "Tabu Search：甘特圖逐步縮短", href: null },
      { id: "cp-sat", title: "CP-SAT：Interval 與 NoOverlap", href: null },
      { id: "optimizers", title: "選修 · 最佳化器演進：從 GD 到 Muon", href: "lessons/optimizers.html" },
      { id: "dfo-chooser", title: "選修 · 沒有梯度時怎麼選方法：互動流程圖", href: "lessons/dfo-chooser.html" },
    ],
  },
  {
    weeks: "第 10–12 週", title: "模型改善、敏感度與多目標",
    desc: "讓模型解得更快（寫得更「緊」、給 solver 一個起始答案、調參數），以及同時顧兩個目標時，畫出「沒有誰能兩邊都贏」的選項曲線（Pareto 前緣）。",
    showcase: "給非技術主管的一頁摘要，含 Pareto 圖（用業務語言說結果）",
    lessons: [
      { id: "tight-formulation", title: "緊縮建模：兩種寫法的收斂曲線", href: null },
      { id: "pareto", title: "ε-constraint 畫 Pareto 前緣", href: null },
    ],
  },
  {
    weeks: "第 13–15 週", title: "分解法",
    desc: "把超大問題拆成「主問題 + 子問題」輪流解：欄生成（Column Generation，例如鋼捲怎麼切最省料）與 Benders 分解。",
    showcase: "一篇用動畫解釋分解法的技術部落格（把難的講簡單）",
    lessons: [
      { id: "colgen", title: "Column Generation：逐輪新增切割樣式", href: null },
      { id: "benders", title: "Benders：上下界逐輪夾緊", href: null },
    ],
  },
  {
    weeks: "第 16–18 週", title: "ERP / APS 整合與 APS-lite 收尾",
    desc: "接上真實工廠資料：用 SQL 查資料庫、產品的零件清單（BOM）與加工順序（途程）、工廠系統分層標準 ISA-95，最後用 FastAPI 和 Streamlit 做成可以操作的網頁。",
    showcase: "架構圖、3 分鐘 demo 影片、10 分鐘面試簡報（完整作品發表）",
    lessons: [
      { id: "bom", title: "SQL 展開 BOM 與 MRP 邏輯", href: null },
      { id: "aps-lite", title: "APS-lite 端到端：從工單到派工單", href: null },
    ],
  },
];

// 進度只存在瀏覽器（localStorage），不跨裝置同步。
const Progress = {
  key: "optimizer-progress",
  all() { try { return JSON.parse(localStorage.getItem(this.key)) || {}; } catch { return {}; } },
  get(id) { return this.all()[id] || { step: 0, done: false, exercises: {} }; },
  set(id, patch) { const a = this.all(); a[id] = Object.assign(this.get(id), patch); localStorage.setItem(this.key, JSON.stringify(a)); },
};

// 右上角提醒鈴鐺（資料在 js/updates.js）；每頁都會載入 course.js，所以從這裡帶入
(function () {
  const me = document.currentScript;
  if (!me) return;
  const s = document.createElement("script");
  s.src = me.src.replace(/course\.js(\?.*)?$/, "updates.js");
  document.body.appendChild(s);
})();
