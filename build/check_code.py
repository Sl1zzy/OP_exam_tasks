# -*- coding: utf-8 -*-
"""Эвристическая проверка блоков кода на C#: строки-операторы вне метода, баланс скобок."""

import glob
import importlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "content"))

DECL = re.compile(r"^(using|namespace|class|struct|enum|interface|delegate|public|private|"
                  r"protected|internal|static|abstract|sealed|partial|\[|//|/\*|\*|\{|\})")

problems = []
for path in sorted(glob.glob(os.path.join(HERE, "content", "cs_q*.py"))):
    mod = importlib.import_module(os.path.splitext(os.path.basename(path))[0])
    for q in mod.CONTENT:
        for kind, payload in q["blocks"]:
            if kind != "code":
                continue
            code = payload
            depth = 0
            for lineno, line in enumerate(code.split("\n"), 1):
                stripped = line.strip()
                if not stripped or stripped.startswith("//"):
                    continue
                indent = len(line) - len(line.lstrip())
                if (indent == 0 and stripped.endswith(";") and not DECL.match(stripped)
                        and not stripped.startswith("using")):
                    problems.append(f"Q{q['n']} строка {lineno}: оператор вне метода? {stripped[:70]}")
                depth += line.count("{") - line.count("}")
            if depth != 0:
                problems.append(f"Q{q['n']}: дисбаланс скобок ({depth})")
            for lineno, line in enumerate(code.split("\n"), 1):
                if len(line) > 100:
                    problems.append(f"Q{q['n']} строка {lineno}: длинная строка {len(line)} симв.")

if problems:
    print(f"НАЙДЕНО: {len(problems)}")
    for p in problems:
        print(" -", p)
else:
    print("OK: подозрительных мест нет")
