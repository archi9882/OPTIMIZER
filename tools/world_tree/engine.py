"""把一段 Python 真的跑一遍，記下每個標記行執行後的變數與畫面，給網站當逐步動畫。

程式碼裡行尾的 `#@n` 表示「這一行對應偽代碼第 n 行，執行完要停下來拍一格」。
標記只給這支工具看，網站和 notebook 上的程式碼都會把它拿掉。
"""
import ast
import re
import sys

import numpy as np

MARK = re.compile(r"\s*#@(\d+)\s*$")
MAX_FRAMES = 90


def split_marks(code):
    """回傳 (拿掉標記的程式碼, {行號: 偽代碼行號})。"""
    out, marks = [], {}
    for i, ln in enumerate(code.strip("\n").split("\n"), 1):
        m = MARK.search(ln)
        if m:
            marks[i] = int(m.group(1))
            ln = MARK.sub("", ln)
        out.append(ln)
    return "\n".join(out), marks


def fmt(v):
    """變數表裡的數字：夠讀就好，不要一長串小數。"""
    if isinstance(v, (bool, np.bool_)):
        return "True" if v else "False"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        v = float(v)
        if v in (float("inf"), float("-inf")):
            return "∞" if v > 0 else "−∞"
        if abs(v) < 1e-9:
            return "0"
        if (abs(v) < 0.001 or abs(v) >= 1e5):
            return f"{v:.1e}"
        return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) < 100 else f"{v:.1f}"
    if isinstance(v, np.ndarray):
        v = v.tolist()
    if isinstance(v, (list, tuple, set)):
        a, b = {"list": "[]", "tuple": "()", "set": "{}"}[type(v).__name__]
        items = sorted(v) if isinstance(v, set) else v
        return a + ", ".join(fmt(x) for x in items) + b
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k}: {fmt(x)}" for k, x in v.items()) + "}"
    return str(v)


def statement_spans(code):
    """{行號: 所屬敘述的第一行}。跨行敘述、推導式會重複觸發同一敘述，要合併成一次。"""
    span = {}
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.stmt):
            body = getattr(node, "body", None)
            end = body[0].lineno - 1 if body else node.end_lineno
            for ln in range(node.lineno, max(end, node.lineno) + 1):
                span[ln] = max(span.get(ln, 0), node.lineno)
    return span


def run(spec):
    """執行 spec["code"]，回傳 (乾淨程式碼, 每一格)。"""
    code, marks = split_marks(spec["code"])
    lines = code.split("\n")
    span = statement_spans(code)
    marks = {span[ln]: p for ln, p in marks.items()}
    indent = [len(l) - len(l.lstrip()) for l in lines]
    glob = {"__name__": "__main__"}
    frames, last, memo = [], {}, {}
    fname = f"<{spec['id']}>"

    def shoot(fr, ln, nxt):
        p = marks.get(ln)
        if p is None:
            return
        head = lines[ln - 1].lstrip()
        inside = nxt is not None and nxt > ln and indent[nxt - 1] > indent[ln - 1]
        if head.startswith(("for ", "while ")) and not inside:
            return                                   # 迴圈跑完了，不用再拍
        ns = {**fr.f_globals, **fr.f_locals, "_in": inside, "_p": p, "fmt": fmt, "np": np, "M": memo}
        view = spec["view"](ns, memo)                # 先畫（畫面也負責累積歷史）
        fold = spec.get("fold")
        if fold and p not in fold[1] and eval(fold[0], ns):
            return
        cap = spec["cap"].get(p, "")
        cap = cap(ns) if callable(cap) else eval("f" + repr(cap), ns)
        vs = []
        for name in spec["vars"]:
            label, expr = name if isinstance(name, tuple) else (name, name)
            try:
                vs.append([label, fmt(eval(expr, ns))])
            except (NameError, KeyError, IndexError, TypeError):
                vs.append([label, "–"])              # 還沒算到這個變數
        frames.append({"l": ln, "p": p, "c": cap, "v": vs, "s": view})

    def tracer(fr, event, arg):
        name = fr.f_code.co_name
        if fr.f_code.co_filename != fname or (name[0] == "<" and name != "<module>"):
            return None                              # lambda 和產生器不拍
        key = id(fr)
        if event == "line":
            ln = span.get(fr.f_lineno, fr.f_lineno)
            if last.get(key) == ln:                  # 同一個敘述裡的推導式又繞一圈
                return tracer
            if key in last:
                shoot(fr, last[key], ln)
            last[key] = ln
        elif event == "return" and key in last:
            shoot(fr, last.pop(key), None)
        return tracer

    old = sys.gettrace()
    sys.settrace(tracer)
    try:
        exec(compile(code, fname, "exec"), glob)
    finally:
        sys.settrace(old)
    assert 5 <= len(frames) <= MAX_FRAMES, f"{spec['id']}: {len(frames)} 格"
    assert set(marks.values()) <= set(range(1, len(spec["pseudo"]) + 1)), spec["id"]
    return code, frames, glob
