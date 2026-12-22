"""產生每一題練習的 Colab notebook：notebooks/exercises/<課程>/<練習 id>.ipynb，以及索引 notebooks/exercises/README.md。

用法：
    python tools/build_exercise_notebooks.py           # 重新產生全部 notebook
    python tools/build_exercise_notebooks.py --test    # 另外執行每題的參考解答與動畫，確認答案和網站一致

題目內容在 tools/exercise_specs_*.py；網站的自動檢查答案在 site/lessons/<課程>.html 的 mountExercise。
改題目時兩邊要一起改，--test 會比對 notebook 參考解答算出的答案。
"""
import importlib, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
REPO = "archi9882/optimizer"
SITE = "https://archi9882.github.io/OPTIMIZER"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/notebooks"
BADGE = "https://colab.research.google.com/assets/colab-badge.svg"

LESSONS = [
    ("dijkstra", "exercise_specs_dijkstra", "Dijkstra：一步步擴展最短路徑"),
    ("lp-vertex", "exercise_specs_lp_vertex", "LP 的最佳解為什麼落在頂點"),
    ("big-m", "exercise_specs_big_m", "Big-M 與二元變數的邏輯限制"),
    ("optimizers", "exercise_specs_optimizers", "最佳化器演進：從 GD 到 Muon"),
]
TIERS = {
    "ug": ("大學生", "定義、直覺、手算", "exercises"),
    "grad": ("碩士生", "理論與證明、複雜度、進階建模", "grad-ex"),
    "phd": ("博士生", "研究級方法、演算法設計與分析", "phd-ex"),
    "pro": ("實務", "APS-lite：真實規模、調參、ERP 串接", "pro"),
}
LEVEL = {"1": "基礎", "2": "應用", "3": "延伸"}

CHECK = '''
EXPECTED, TOL = {answer!r}, {tol!r}

def check(answer):
    """和網站的自動檢查用同一個答案。"""
    assert answer is not None, "先把 answer = None 換成你算出來的答案"
    ok = abs(float(answer) - EXPECTED) <= TOL
    print("✓ 正確！" if ok else f"✗ 還不對：你的答案是 {{answer}}。可以看提示，或跑下面的動畫找線索。")
    assert ok
'''


def src(text):
    lines = text.strip("\n").split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": src(text)}


def code(text, form=False):
    meta = {"cellView": "form"} if form else {}
    return {"cell_type": "code", "metadata": meta, "execution_count": None, "outputs": [], "source": src(text)}


def notebook(lesson, title, setup, ex):
    tier_name, tier_desc, anchor = TIERS[ex["tier"]]
    level = LEVEL.get(ex["id"][1], "")
    path = f"exercises/{lesson}/{ex['id']}.ipynb"
    tier_q = "" if ex["tier"] == "ug" else f"?tier={ex['tier']}"
    head = f"""# {title}｜{tier_name} · {level}：{ex['title']}

[![在 Colab 開啟]({BADGE})]({COLAB}/{path})

**難度：{tier_name}**（{tier_desc}）　｜　網站版（含分步動畫與自動檢查）：[{lesson}.html]({SITE}/lessons/{lesson}.html{tier_q}#{anchor})　｜　本課完整 notebook：[{lesson}.ipynb]({COLAB}/{lesson}.ipynb)

做法：① 讀題 → ② 執行「環境」格 → ③ 在「動手做」寫出 `answer` → ④ 執行「自動檢查」→ ⑤ 卡住再看參考解答 → ⑥ 跑動畫看整個過程。"""
    cells = [
        md(head),
        md(f"## 題目\n\n{ex['statement']}\n\n<details><summary>提示</summary>\n\n{ex['hint']}\n\n</details>"),
        code("# @title 環境、資料與自動檢查（執行即可，不用改）\n" + setup.strip("\n") + "\n" + CHECK.format(answer=ex["answer"], tol=ex.get("tol", 1e-6)), form=True),
        md("## 動手做\n\n把 `TODO` 的地方補完，算出 `answer`。可以先手算，再用程式驗證。"),
        code(ex["starter"]),
        code("# 自動檢查\ncheck(answer)"),
        md("## 參考解答\n\n先自己做；卡住了再按兩下下一格，展開程式碼。執行它也會跑一次自動檢查。"),
        code("# @title 參考解答（按兩下展開程式碼）\n" + ex["solution"], form=True),
    ]
    if ex.get("viz"):
        cells += [md("## 動畫與視覺化\n\n下面用參考解答的結果畫圖（先執行上一格）。動畫可以用播放鍵、拖動時間軸，一格一格看演算法怎麼迭代。"), code(ex["viz"])]
    cells.append(md(f"---\n\n做完了？回到 [網站的{tier_name}練習]({SITE}/lessons/{lesson}.html{tier_q}#{anchor}) 輸入答案，進度會記在瀏覽器裡。"))
    return {
        "cells": cells,
        "metadata": {"colab": {"provenance": [], "toc_visible": True}, "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 0,
    }


def load():
    for lesson, mod, title in LESSONS:
        m = importlib.import_module(mod)
        yield lesson, title, m.SETUP, m.EXERCISES


def build():
    out = ROOT / "notebooks" / "exercises"
    rows = ["# 練習 notebook 索引", "",
            "每一題練習都有一本自己的 notebook，由 `tools/build_exercise_notebooks.py` 產生（改題目請改 `tools/exercise_specs_*.py` 再重跑，不要直接改 .ipynb）。",
            "練習分三層難度：**大學生**（定義、直覺、手算）、**碩士生**（理論與證明、複雜度）、**博士生**（研究級方法、演算法設計與分析），另有**實務**題對應 APS-lite。",
            "只用 Colab 內建的 numpy、scipy（HiGHS）、networkx、matplotlib，不需要安裝或授權。", ""]
    for lesson, title, setup, exs in load():
        (out / lesson).mkdir(parents=True, exist_ok=True)
        rows += [f"## {title}", "", "| 層級 | 題目 | Colab |", "| --- | --- | --- |"]
        for ex in sorted(exs, key=lambda e: list(TIERS).index(e["tier"])):
            nb = notebook(lesson, title, setup, ex)
            (out / lesson / f"{ex['id']}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            tier = TIERS[ex["tier"]][0]
            rows.append(f"| {tier} · {LEVEL[ex['id'][1]]} | {ex['title']} | [![在 Colab 開啟]({BADGE})]({COLAB}/exercises/{lesson}/{ex['id']}.ipynb) |")
        rows.append("")
    (out / "README.md").write_text("\n".join(rows), encoding="utf-8")
    print("notebooks written to", out)


def test():
    """執行每題的環境 + 參考解答 + 動畫，確認 check() 通過。"""
    import nbformat
    from nbclient import NotebookClient
    failed = []
    for lesson, title, setup, exs in load():
        for ex in sorted(exs, key=lambda e: list(TIERS).index(e["tier"])):
            nb = notebook(lesson, title, setup, ex)
            keep = [c for c in nb["cells"] if c["cell_type"] == "code" and "TODO" not in "".join(c["source"]) and "".join(c["source"]) != "# 自動檢查\ncheck(answer)"]
            keep = [{**c, "source": "".join(c["source"])} for c in keep]
            tnb = nbformat.from_dict({**nb, "cells": keep, "nbformat_minor": 4})
            try:
                NotebookClient(tnb, timeout=300, kernel_name="python3").execute()
                print(f"✓ {lesson}/{ex['id']}")
            except Exception as e:  # noqa: BLE001
                failed.append(f"{lesson}/{ex['id']}: {str(e)[-600:]}")
                print(f"✗ {lesson}/{ex['id']}")
    if failed:
        print("\n\n".join(failed)); sys.exit(1)


if __name__ == "__main__":
    build()
    if "--test" in sys.argv:
        test()
