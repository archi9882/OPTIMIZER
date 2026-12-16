// 層級切換：大學生／碩士生／博士生（練習難度遞增）＋ 實務（規模、調參、ERP 串接，對應 APS-lite）。
// 用 ?tier=grad、?tier=phd、?tier=pro 分享指定層級；用查詢字串而不是 #，因為分步播放器會把 # 改成 #step-N。
(function () {
  const tabs = [...document.querySelectorAll(".tier-tabs [data-tier]")];
  const panels = [...document.querySelectorAll(".tier-panel")];
  if (!tabs.length) return;

  function show(tier, push) {
    if (!panels.some(p => p.dataset.tier === tier)) tier = "ug";
    tabs.forEach(t => t.setAttribute("aria-selected", String(t.dataset.tier === tier)));
    panels.forEach(p => { p.hidden = p.dataset.tier !== tier; });
    if (push) {
      const url = new URL(location.href);
      if (tier === "ug") url.searchParams.delete("tier"); else url.searchParams.set("tier", tier);
      history.replaceState(null, "", url);
    }
  }

  tabs.forEach(t => t.addEventListener("click", () => show(t.dataset.tier, true)));

  // 頁內連結（例如頂端的「練習」）指到隱藏層級時，先切到那一層再捲動。
  document.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    const el = document.getElementById(a.getAttribute("href").slice(1));
    const panel = el && el.closest(".tier-panel");
    if (panel && panel.hidden) show(panel.dataset.tier, true);
  });

  show(new URLSearchParams(location.search).get("tier") || "ug", false);
})();
