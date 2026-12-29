// 提醒（右上角鈴鐺）：每解鎖一課或有任何提醒，在 UPDATES 最上面加一筆（新的在前）。
// lesson 填 course.js 裡的課程 id：該課 href 有值（PR 已合併）時，清單會出現「開始上課」；
// 不對應單一課程可省略 lesson。還沒合併時只顯示 PR 連結並標「待合併」，合併後自動切換，不必回來改。
const UPDATES = [
  { id: "2026-12-29-world-tree-full", date: "2026-12-29", lesson: "world-tree",
    title: "世界樹補完：剩下 19 個節點都加上偽代碼、Python、四層解釋與逐行動畫",
    pr: "https://github.com/archi9882/optimizer/pull/16" },
  { id: "2026-12-25-world-tree", date: "2026-12-25", lesson: "world-tree",
    title: "最佳化演算法世界樹：47 個節點，28 個有偽代碼、Python 與逐行執行動畫",
    pr: "https://github.com/archi9882/optimizer/pull/15" },
  { id: "2026-12-23-dfo-chooser", date: "2026-12-23", lesson: "dfo-chooser",
    title: "選修：沒有梯度時怎麼選最佳化方法（互動流程圖與 6 個工廠情境）",
    pr: "https://github.com/archi9882/optimizer/pull/14" },
  { id: "2026-12-22-optimizers", date: "2026-12-22", lesson: "optimizers",
    title: "選修：最佳化器演進，從 GD 到 Muon（七代時間軸與同場比較）",
    pr: "https://github.com/archi9882/optimizer/pull/13" },
  { id: "2026-12-16-visuals", date: "2026-12-16", lesson: "dijkstra",
    title: "每個範例與練習都加上示意圖和「看圖」白話說明",
    pr: "https://github.com/archi9882/optimizer/pull/12" },
  { id: "2026-12-16-three-levels-colab", date: "2026-12-16", lesson: "dijkstra",
    title: "練習分大學生／碩士生／博士生三層，新增博士生層與迭代動畫，每題都能在 Colab 開啟",
    pr: "https://github.com/archi9882/optimizer/pull/10" },
  { id: "2026-12-14-three-tiers", date: "2026-12-14", lesson: "lp-vertex",
    title: "三課加入大學／研究所／實務三層，實務層對應 APS-lite 零件",
    pr: "https://github.com/archi9882/optimizer/pull/6" },
  { id: "2026-12-14-big-m", date: "2026-12-14", lesson: "big-m",
    title: "Big-M 與二元變數的邏輯限制",
    pr: "https://github.com/archi9882/optimizer/pull/4" },
  { id: "2026-12-14-dijkstra", date: "2026-12-14", lesson: "dijkstra",
    title: "Dijkstra：一步步擴展最短路徑",
    pr: "https://github.com/archi9882/optimizer/pull/3" },
  { id: "2026-12-14-lp-vertex", date: "2026-12-14", lesson: "lp-vertex",
    title: "LP 的最佳解為什麼落在頂點",
    pr: "https://github.com/archi9882/optimizer/pull/2" },
];

(function () {
  const KEY = "optimizer-updates-seen";
  const top = document.querySelector(".topbar");
  if (!top || !UPDATES.length) return;
  let seen;
  try { seen = JSON.parse(localStorage.getItem(KEY)) || []; } catch { seen = []; }

  // 站台根目錄：本檔位於 <root>/js/updates.js
  const src = (document.currentScript && document.currentScript.src) || "";
  const root = src.replace(/js\/updates\.js(\?.*)?$/, "");
  const hrefOf = id => {
    if (!id || typeof COURSE === "undefined") return null;
    for (const s of COURSE) for (const l of s.lessons) if (l.id === id) return l.href;
    return null;
  };
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const row = u => {
    const href = hrefOf(u.lesson);
    const go = href ? `<a class="nb-go" href="${esc(root + href)}">開始上課</a>`
      : u.lesson ? `<span class="nb-wait">待合併</span>` : "";
    const pr = u.pr ? `<a href="${esc(u.pr)}">PR #${esc(u.pr.split("/").pop())}</a>` : "";
    return `<li class="${seen.includes(u.id) ? "" : "unread"}"><div class="nb-date">${esc(u.date)}</div><div class="nb-title">${esc(u.title)}</div><div class="nb-links">${go}${pr}</div></li>`;
  };

  const box = document.createElement("div");
  box.className = "bell";
  box.innerHTML = `<button type="button" class="bell-btn" aria-haspopup="true" aria-expanded="false" aria-label="提醒">
      <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3a6 6 0 0 0-6 6v4l-2 3h16l-2-3V9a6 6 0 0 0-6-6zm-2 15a2 2 0 0 0 4 0" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>
      <span class="bell-badge" hidden></span></button>
    <div class="bell-panel" hidden><div class="bell-head">提醒</div><ul></ul></div>`;
  const btn = box.querySelector(".bell-btn"), badge = box.querySelector(".bell-badge"), panel = box.querySelector(".bell-panel");
  const paintBadge = () => {
    const n = UPDATES.filter(u => !seen.includes(u.id)).length;
    badge.hidden = !n; badge.textContent = n > 9 ? "9+" : n;
  };
  const setOpen = open => {
    if (open) {
      panel.querySelector("ul").innerHTML = UPDATES.map(row).join("");
      seen = Array.from(new Set(seen.concat(UPDATES.map(u => u.id))));
      localStorage.setItem(KEY, JSON.stringify(seen));
      paintBadge();
    }
    panel.hidden = !open; btn.setAttribute("aria-expanded", open);
  };
  btn.addEventListener("click", e => { e.stopPropagation(); setOpen(panel.hidden); });
  document.addEventListener("click", e => { if (!box.contains(e.target)) setOpen(false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") setOpen(false); });
  if (!top.querySelector(".progress-pill")) box.classList.add("push");
  top.appendChild(box);
  paintBadge();
})();
