// 通用分步播放器：每一步有標題、說明、場景動畫，可附「先想再看」的選擇題。
// steps: [{ kind, title, html, enter(ctx), quiz: {options, answer, explain} }]
function createPlayer(root, lessonId, steps) {
  root.innerHTML = `
    <div class="player-body">
      <div class="scene" id="scene"></div>
      <div class="panel"><div class="kind"></div><h2></h2><div class="text"></div></div>
    </div>
    <div class="controls">
      <button data-act="back">← 上一步</button>
      <button data-act="replay" title="重播這一步">↻ 重播</button>
      <div class="timeline"></div>
      <span class="count"></span>
      <button data-act="next" class="primary">下一步 →</button>
    </div>`;
  const $ = s => root.querySelector(s);
  const scene = $("#scene"), panel = $(".panel"), timeline = $(".timeline");
  let cur = 0, seen = new Set(), answered = new Set(), cleanup = null;

  steps.forEach((s, i) => {
    const b = document.createElement("button");
    b.title = `${i + 1}. ${s.title}`;
    b.onclick = () => go(i);
    timeline.appendChild(b);
  });

  function render() {
    const s = steps[cur];
    panel.querySelector(".kind").textContent = s.kind || "";
    panel.querySelector("h2").textContent = s.title;
    const text = panel.querySelector(".text");
    text.innerHTML = s.html || "";
    if (cleanup) { cleanup(); cleanup = null; }
    const r = s.enter ? s.enter({ scene, text, answered: answered.has(cur) }) : null;
    if (typeof r === "function") cleanup = r;
    if (s.quiz) mountQuiz(s, text);
    [...timeline.children].forEach((b, i) => { b.className = i === cur ? "on" : seen.has(i) ? "seen" : ""; });
    $(".count").textContent = `${cur + 1} / ${steps.length}`;
    $('[data-act="back"]').disabled = cur === 0;
    const next = $('[data-act="next"]');
    next.textContent = cur === steps.length - 1 ? "完成 ✓" : "下一步 →";
    next.disabled = !!s.quiz && !answered.has(cur);
  }

  function mountQuiz(s, text) {
    const box = document.createElement("div");
    box.className = "quiz";
    s.quiz.options.forEach((o, i) => {
      const b = document.createElement("button");
      b.textContent = o;
      b.onclick = () => {
        if (i === s.quiz.answer) {
          b.classList.add("right");
          answered.add(cur);
          ex.innerHTML = s.quiz.explain;
          $('[data-act="next"]').disabled = false;
          if (s.onAnswer) s.onAnswer({ scene, text });
        } else {
          b.classList.add("wrong");
          ex.textContent = s.quiz.hint || "再想想，可以按「重播」再看一次。";
        }
      };
      box.appendChild(b);
    });
    const ex = document.createElement("p");
    ex.className = "explain";
    box.appendChild(ex);
    text.appendChild(box);
  }

  function go(i) {
    cur = Math.max(0, Math.min(steps.length - 1, i));
    seen.add(cur);
    history.replaceState(null, "", `#step-${cur + 1}`);
    Progress.set(lessonId, { step: cur, done: Progress.get(lessonId).done || cur === steps.length - 1 });
    render();
  }

  root.addEventListener("click", e => {
    const act = e.target.dataset && e.target.dataset.act;
    if (act === "back") go(cur - 1);
    if (act === "next") cur === steps.length - 1 ? document.getElementById("exercises").scrollIntoView({ behavior: "smooth" }) : go(cur + 1);
    if (act === "replay") render();
  });
  document.addEventListener("keydown", e => {
    if (e.target.tagName === "INPUT") return;
    if (e.key === "ArrowRight" && !$('[data-act="next"]').disabled) go(cur + 1);
    if (e.key === "ArrowLeft") go(cur - 1);
  });

  const m = location.hash.match(/step-(\d+)/);
  go(m ? +m[1] - 1 : 0);
}

// 每題練習對應一本 Colab notebook：notebooks/exercises/<課程 id>/<練習 id>.ipynb
const COLAB_BASE = "https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/exercises/";

// 練習題：數值答案自動檢查（對應 notebook 裡的 assert），並在答題列加上「在 Colab 做這題」。
function mountExercise(card, lessonId, exId, check) {
  const input = card.querySelector("input"), msg = card.querySelector(".msg");
  card.id = card.id || `ex-${exId}`;
  if (!card.querySelector(".ex-colab")) {
    const a = document.createElement("a");
    a.className = "ex-colab"; a.target = "_blank"; a.rel = "noopener";
    a.href = `${COLAB_BASE}${lessonId}/${exId}.ipynb`;
    a.innerHTML = `<img src="https://colab.research.google.com/assets/colab-badge.svg" alt="" width="117" height="20"> 在 Colab 做這題`;
    card.querySelector(".answer-row").appendChild(a);
  }
  const prev = Progress.get(lessonId).exercises[exId];
  if (prev) { input.value = prev; msg.textContent = "✓ 已答對"; msg.className = "msg ok"; }
  card.querySelector("button").onclick = () => {
    const v = parseFloat(input.value);
    if (check(v)) {
      msg.textContent = "✓ 正確"; msg.className = "msg ok";
      const p = Progress.get(lessonId); p.exercises[exId] = input.value; Progress.set(lessonId, { exercises: p.exercises });
    } else { msg.textContent = "✗ 還不對，可以回到上方動畫驗證"; msg.className = "msg no"; }
  };
}
