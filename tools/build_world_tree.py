"""產生「最佳化演算法世界樹」的網站資料與 Colab notebook。

用法：
    python tools/build_world_tree.py           # 重新產生 site/js/world-tree-data.js、site/data/world-tree/、notebooks/world-tree/
    python tools/build_world_tree.py --test    # 另外執行每一本 notebook，確認程式與逐步動畫都跑得動

動畫不是手畫的：tools/world_tree/ 裡每個節點的 Python 會真的執行一遍，逐行錄下變數與畫面。
新增節點：在 grad.py／exact.py／dfo.py 加一個 dict（程式碼行尾用 #@n 對應偽代碼第 n 行），再把 id 放進 content.py 的 TRUNKS。
"""
import json
import os
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from world_tree import dfo, exact, grad                       # noqa: E402
from world_tree.content import CASES, SUMMARY, TRIES, TRUNKS  # noqa: E402
from world_tree.engine import run, statement_spans            # noqa: E402

COLAB = "https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree"
SITE = "https://archi9882.github.io/OPTIMIZER/lessons/world-tree.html"
BADGE = "https://colab.research.google.com/assets/colab-badge.svg"
TEXT = ["id", "name", "en", "year", "plain", "yes", "no", "ug", "grad", "phd", "pro", "lib", "quiz", "lesson", "see"]
FULL = grad.NODES + exact.NODES + dfo.NODES
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))

TRACER = '''#@title 逐步動畫：執行後按「播放」。改了上面的程式並重新執行，再跑這一格就會更新
import ast, contextlib, html, io, json, sys
from IPython.display import HTML, display

source = next(c for c in reversed(In[:-1]) if c.startswith("# 演算法："))
span = {}
for node in ast.walk(ast.parse(source)):              # 跨行的敘述合併成一步
    if isinstance(node, ast.stmt):
        body = getattr(node, "body", None)
        end = body[0].lineno - 1 if body else node.end_lineno
        for n in range(node.lineno, max(end, node.lineno) + 1):
            span[n] = max(span.get(n, 0), node.lineno)

steps, last, LIMIT = [], {}, 1000

def snapshot(frame):
    out = {}
    for k, v in {**frame.f_globals, **frame.f_locals}.items():
        if not k.startswith("_") and not callable(v) and type(v).__name__ != "module":
            s = str(v).replace("\\n", " ")
            out[k] = s if len(s) < 160 else s[:157] + "..."
    return out

def tracer(frame, event, arg):
    name = frame.f_code.co_name
    if frame.f_code.co_filename != "<algo>" or (name[0] == "<" and name != "<module>"):
        return None
    key = id(frame)
    line = span.get(frame.f_lineno, frame.f_lineno)
    if event == "line" and last.get(key) != line or event == "return":
        if key in last and len(steps) < LIMIT:
            steps.append([last[key], snapshot(frame)])
        last[key] = line
    if event == "return":
        last.pop(key, None)
    return tracer

old = sys.gettrace()
sys.settrace(tracer)
try:
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(source, "<algo>", "exec"), {"__name__": "__main__"})
finally:
    sys.settrace(old)

rows = "".join(f'<div data-n="{i}">{html.escape(l) or "&nbsp;"}</div>' for i, l in enumerate(source.split("\\n"), 1))
page = """<div id="wt"><style>#wt{font:14px sans-serif;color:#1d1d1b;background:#fffdf6;padding:10px;border-radius:10px}
#wt .code{font:13px/1.6 monospace;white-space:pre;overflow:auto;max-height:360px;background:#1f2124;color:#e8e6dc;padding:8px;border-radius:8px}
#wt .on{background:#e4572e;color:#fff}#wt td{border-bottom:1px solid #d9d6c8;padding:3px 8px;font-family:monospace;color:#1d1d1b;text-align:left}#wt .new td{background:#fde9e2;font-weight:bold}</style>
<p><button data-d="-1">◀</button> <button data-d="0">▶ 播放</button> <button data-d="1">▶</button>
<input type="range" min="0" value="0" style="width:50%"> <span></span></p><div class="code">ROWS</div><table></table></div>
<script>(()=>{const S=STEPS,r=document.getElementById("wt"),b=r.querySelector("input"),c=r.querySelector(".code");let i=0,t=null;b.max=S.length-1;
const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;");
const show=k=>{i=Math.max(0,Math.min(S.length-1,k));b.value=i;r.querySelector("span").textContent=(i+1)+" / "+S.length;
c.querySelectorAll("div").forEach(d=>{const on=+d.dataset.n===S[i][0];d.className=on?"on":"";if(on)c.scrollTop=d.offsetTop-c.offsetTop-120});
const p=i?S[i-1][1]:{};r.querySelector("table").innerHTML=Object.entries(S[i][1]).map(([k,v])=>`<tr class="${p[k]!==v?"new":""}"><td>${k}</td><td>${esc(v)}</td></tr>`).join("")};
r.querySelectorAll("button").forEach(e=>e.onclick=()=>{const d=+e.dataset.d;if(d){clearInterval(t);t=null;show(i+d)}else if(t){clearInterval(t);t=null}else t=setInterval(()=>{if(i>=S.length-1){clearInterval(t);t=null}else show(i+1)},700)});
b.oninput=()=>show(+b.value);show(0)})()</script>"""
display(HTML(page.replace("ROWS", rows).replace("STEPS", json.dumps(steps, ensure_ascii=False).replace("</", "<\\\\/"))))
print(f"共 {len(steps)} 步" + ("（太長，只錄前 1000 步）" if len(steps) == LIMIT else ""))'''


def src(text):
    lines = text.strip("\n").split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]


def cell(kind, text, form=False):
    c = {"cell_type": kind, "metadata": {"cellView": "form"} if form else {}, "source": src(text)}
    return c if kind == "markdown" else {**c, "execution_count": None, "outputs": []}


def notebook(s, code):
    bullets = lambda xs: "\n".join(f"- {x}" for x in xs)
    head = f"""# {s['name']}（{s['en']}，{s['year']}）

[![在 Colab 開啟]({BADGE})]({COLAB}/{s['id']}.ipynb)　｜　[網站版：有圖形動畫與先想再看]({SITE}#{s['id']})

**一句話**：{s['plain']}

**適合**
{bullets(s['yes'])}

**不適合**
{bullets(s['no'])}"""
    pseudo = "\n".join(f"{i}  {l}" for i, l in enumerate(s["pseudo"], 1))
    levels = f"""## 三層深度與實務

**大學生**：{s['ug']}

**碩士生**：{s['grad']}

**博士生**：{s['phd']}

**實務**：{s['pro']}

```python
{s['lib']}
```"""
    tries = "## 動手改改看\n\n先猜結果，再改程式驗證。改完重新執行程式格，再跑一次動畫格。\n\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(TRIES[s["id"]], 1))
    return {"cells": [cell("markdown", head), cell("markdown", f"## 偽代碼\n\n```text\n{pseudo}\n```"),
                      cell("markdown", "## 範例程式碼\n\n可以直接執行，也可以隨便改。"), cell("code", f"# 演算法：{s['name']}\n{code}"),
                      cell("markdown", "## 逐步動畫\n\n橘色是剛執行完的那一行，下面是當時的變數，有變動的會標出來。"), cell("code", TRACER, True),
                      cell("markdown", tries), cell("markdown", levels)],
            "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 0}


def build():
    data, books = ROOT / "site/data/world-tree", ROOT / "notebooks/world-tree"
    for d, pat in ((data, "*.json"), (books, "*.ipynb")):
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob(pat):
            f.unlink()
    nodes = {}
    for s in FULL:
        code, frames, _ = run(s)
        ends = {}
        for ln, first in statement_spans(code).items():
            ends[first] = max(ends.get(first, 0), ln)
        prims, index = [], {}                          # 相同的圖元只存一次，檔案小很多
        for f in frames:
            keys = [dump(p) for p in f["s"]]
            for k, p in zip(keys, f["s"]):
                if k not in index:
                    index[k] = len(prims)
                    prims.append(p)
            f["s"] = [index[k] for k in keys]
            f["e"] = ends[f["l"]]
        (data / f"{s['id']}.json").write_text(dump({"code": code, "pseudo": s["pseudo"], "base": s["base"], "prims": prims, "frames": frames}) + "\n", encoding="utf-8")
        (books / f"{s['id']}.ipynb").write_text(json.dumps(notebook(s, code), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        nodes[s["id"]] = {**{k: s[k] for k in TEXT if s.get(k)}, "full": 1, "tries": TRIES[s["id"]]}
    for s in SUMMARY:
        nodes[s["id"]] = {k: s[k] for k in TEXT if s.get(k)}
    order = [i for t in TRUNKS for _, ids in t["branches"] for i in ids]
    assert sorted(order) == sorted(nodes), set(order) ^ set(nodes)
    assert all(i in nodes for _, ids, _ in CASES for i in ids)
    out = {"trunks": TRUNKS, "nodes": {i: nodes[i] for i in order}, "cases": [dict(name=a, ids=b, why=c) for a, b, c in CASES]}
    (ROOT / "site/js/world-tree-data.js").write_text("// 由 tools/build_world_tree.py 產生，請改 tools/world_tree/ 再重跑，不要直接改這個檔案。\nconst WT_DATA = "
                                                     + json.dumps(out, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    rows = ["# 世界樹 notebook 索引", "", "由 `tools/build_world_tree.py` 產生（內容請改 `tools/world_tree/` 再重跑）。每本都有簡介、偽代碼、可執行的 Python 與逐步動畫。",
            f"圖形動畫在[網站的世界樹]({SITE})。只用 Colab 內建套件。", ""]
    for t in TRUNKS:
        rows += [f"## {t['name']}", "", "| 枝幹 | 演算法 | Colab |", "| --- | --- | --- |"]
        rows += [f"| {b} | {nodes[i]['name']} | [![在 Colab 開啟]({BADGE})]({COLAB}/{i}.ipynb) |" for b, ids in t["branches"] for i in ids if nodes[i].get("full")] + [""]
    (books / "README.md").write_text("\n".join(rows), encoding="utf-8")
    print(f"完整節點 {len(FULL)} 個，簡介節點 {len(SUMMARY)} 個")


def test():
    from concurrent.futures import ThreadPoolExecutor
    import nbformat
    from nbclient import NotebookClient

    def check(s):
        nb = nbformat.read(ROOT / f"notebooks/world-tree/{s['id']}.ipynb", as_version=4)
        try:
            NotebookClient(nb, timeout=120, kernel_name="python3").execute()
            outs = [o for c in nb.cells if c.cell_type == "code" for o in c.outputs]
            assert any("text/html" in o.get("data", {}) for o in outs), "沒有動畫輸出"
            print("✓", s["id"], "".join(o.get("text", "") for o in outs).strip().split("\n")[-1])
            return True
        except Exception as e:  # noqa: BLE001
            print("✗", s["id"], str(e)[-800:])
            return False

    with ThreadPoolExecutor(os.cpu_count()) as pool:   # 每本 notebook 各自一個 kernel，可以同時跑
        ok = list(pool.map(check, FULL))
    print(f"{sum(ok)} / {len(ok)} 本通過")
    sys.exit(not all(ok))


if __name__ == "__main__":
    build()
    if "--test" in sys.argv:
        test()
