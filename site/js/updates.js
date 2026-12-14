// 新課提醒：每解鎖一課，在 UPDATES 最上面加一筆（新的在前）。
// lesson 填 course.js 裡的課程 id：該課 href 有值（PR 已合併）時，橫幅會出現「開始上課」；
// 還沒合併時只顯示 PR 連結並標「待合併」，合併後自動切換，不必回來改。
const UPDATES = [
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
  let seen;
  try { seen = JSON.parse(localStorage.getItem(KEY)) || []; } catch { seen = []; }
  const fresh = UPDATES.filter(u => !seen.includes(u.id));
  if (!fresh.length) return;

  // 站台根目錄：本檔位於 <root>/js/updates.js
  const src = (document.currentScript && document.currentScript.src) || "";
  const root = src.replace(/js\/updates\.js(\?.*)?$/, "");
  const hrefOf = id => {
    if (typeof COURSE === "undefined") return null;
    for (const s of COURSE) for (const l of s.lessons) if (l.id === id) return l.href;
    return null;
  };
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const row = u => {
    const href = hrefOf(u.lesson);
    const go = href ? `<a class="nb-go" href="${esc(root + href)}">開始上課</a>` : `<span class="nb-wait">待合併</span>`;
    return `<li><span class="nb-date">${esc(u.date)}</span><b>${esc(u.title)}</b>${go}<a href="${esc(u.pr)}">PR #${esc(u.pr.split("/").pop())}</a></li>`;
  };

  const bar = document.createElement("div");
  bar.className = "news-bar";
  bar.setAttribute("role", "status");
  bar.innerHTML = `<div class="wrap"><div class="nb-head">新課程解鎖<span class="nb-count">${fresh.length}</span></div>
    <ul>${fresh.map(row).join("")}</ul><button type="button" class="nb-close" aria-label="關閉提醒">知道了</button></div>`;
  bar.querySelector(".nb-close").addEventListener("click", () => {
    localStorage.setItem(KEY, JSON.stringify(seen.concat(fresh.map(u => u.id))));
    bar.remove();
  });
  const top = document.querySelector(".topbar");
  if (top) top.after(bar); else document.body.prepend(bar);
})();
