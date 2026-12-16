// 迭代動畫：把演算法每一次迭代畫成一格，可上一步、下一步、播放、拖動時間軸。
// frames: [{ cap: "說明文字（可含 HTML）", ...任意資料 }]，draw(sceneEl, frame, i) 負責畫圖。
// 一頁可以放多個，不搶鍵盤（左右鍵留給上方的分步播放器）。
function createStepper(root, frames, draw, opts = {}) {
  root.classList.add("stepper");
  root.innerHTML = `<div class="stepper-scene"></div><div class="stepper-cap"></div>
    <div class="stepper-ctl"><button data-a="prev" aria-label="上一步">◀</button><button data-a="play" class="primary">▶ 播放</button><button data-a="next" aria-label="下一步">▶</button>
    <input type="range" min="0" max="${frames.length - 1}" value="0" aria-label="迭代"><span class="count"></span></div>`;
  const scene = root.querySelector(".stepper-scene"), cap = root.querySelector(".stepper-cap");
  const range = root.querySelector("input"), count = root.querySelector(".count"), play = root.querySelector('[data-a="play"]');
  let i = 0, timer = null;
  const show = k => {
    i = Math.max(0, Math.min(frames.length - 1, k));
    draw(scene, frames[i], i);
    cap.innerHTML = frames[i].cap || "";
    range.value = i;
    count.textContent = `${i + 1} / ${frames.length}`;
    root.querySelector('[data-a="prev"]').disabled = i === 0;
    root.querySelector('[data-a="next"]').disabled = i === frames.length - 1;
  };
  const stop = () => { clearInterval(timer); timer = null; play.textContent = "▶ 播放"; };
  play.onclick = () => {
    if (timer) return stop();
    if (i === frames.length - 1) show(0);
    play.textContent = "❚❚ 暫停";
    timer = setInterval(() => { if (i >= frames.length - 1) stop(); else show(i + 1); }, opts.interval || 1100);
  };
  root.querySelector('[data-a="prev"]').onclick = () => { stop(); show(i - 1); };
  root.querySelector('[data-a="next"]').onclick = () => { stop(); show(i + 1); };
  range.oninput = () => { stop(); show(+range.value); };
  show(0);
  return { show };
}
