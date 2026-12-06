# -*- coding: utf-8 -*-
"""Проверяет модули контента: структура, типы блоков, объём, соответствие заголовков."""

import glob
import importlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(HERE, "content")
sys.path.insert(0, CONTENT_DIR)

KINDS = {"lead", "p", "code", "def", "b"}


def source_titles(dump_path):
    titles = {}
    with open(dump_path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\[(\d+)\] \([^)]*\) (.+)", line.strip())
            if m:
                n = int(m.group(1))
                if n >= 1:
                    titles[n] = m.group(2).strip()
    return titles


def check_module(path, titles, problems):
    name = os.path.splitext(os.path.basename(path))[0]
    module = importlib.import_module(name)
    if not hasattr(module, "CONTENT"):
        problems.append(f"{name}: нет CONTENT")
        return []
    seen = []
    for q in module.CONTENT:
        n = q.get("n")
        seen.append(n)
        if not isinstance(n, int):
            problems.append(f"{name}: вопрос без номера")
            continue
        title = q.get("title", "")
        expected = titles.get(n)
        if expected and title.strip() != expected.strip():
            problems.append(f"Q{n}: заголовок не совпадает\n  в файле: {title!r}\n  в списке: {expected!r}")
        blocks = q.get("blocks", [])
        if not isinstance(blocks, list) or not blocks:
            problems.append(f"Q{n}: пустой blocks")
            continue
        kinds = [b[0] for b in blocks]
        if kinds[0] != "lead":
            problems.append(f"Q{n}: первый блок {kinds[0]!r}, нужен lead")
        if kinds.count("lead") != 1:
            problems.append(f"Q{n}: lead встречается {kinds.count('lead')} раз")
        if "b" not in kinds:
            problems.append(f"Q{n}: нет блока b (тезисы)")
        if kinds.count("p") < 2:
            problems.append(f"Q{n}: абзацев {kinds.count('p')}, нужно >= 2")
        for kind, payload in blocks:
            if kind not in KINDS:
                problems.append(f"Q{n}: неизвестный блок {kind!r}")
                continue
            if kind in ("lead", "p", "code"):
                if not isinstance(payload, str) or not payload.strip():
                    problems.append(f"Q{n}: пустой {kind}")
            elif kind == "def":
                if not (isinstance(payload, (tuple, list)) and len(payload) == 2
                        and all(isinstance(x, str) and x.strip() for x in payload)):
                    problems.append(f"Q{n}: def должен быть парой строк")
            elif kind == "b":
                if not (isinstance(payload, list) and 3 <= len(payload) <= 8
                        and all(isinstance(x, str) and x.strip() for x in payload)):
                    problems.append(f"Q{n}: b должен быть списком из 3–8 строк")
        text = " ".join(b[1] for b in blocks if isinstance(b[1], str))
        if "**" in text or re.search(r"(?m)^#", text):
            problems.append(f"Q{n}: markdown-разметка в тексте")
        words = len(re.findall(r"\w+", text))
        if words < 120:
            problems.append(f"Q{n}: мало текста ({words} слов)")
    return seen


def main():
    titles = source_titles(os.path.join(HERE, "..", "questions_dump.txt"))
    problems = []
    all_numbers = []
    for path in sorted(glob.glob(os.path.join(CONTENT_DIR, "cs_q*.py"))):
        all_numbers.extend(check_module(path, titles, problems))

    if sorted(all_numbers) != list(range(1, 58)):
        missing = sorted(set(range(1, 58)) - set(all_numbers))
        dupes = sorted(n for n in set(all_numbers) if all_numbers.count(n) > 1)
        problems.append(f"набор вопросов неверный: нет {missing}, дубли {dupes}")

    if problems:
        print(f"ПРОБЛЕМ: {len(problems)}")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)
    print(f"OK: {len(all_numbers)} вопросов, все проверки пройдены")


if __name__ == "__main__":
    main()
