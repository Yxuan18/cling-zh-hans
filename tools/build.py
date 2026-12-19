#!/usr/bin/env python3
"""Build and validate the Cling zh-Hans translation.

Reads the translation sources in sources/<Table>.json and the String Catalogs that
ship inside Cling.app (Contents/Resources/Limba), then writes the Limba translation
files in translations/zh-Hans.lproj.

Only the Python standard library is used.

Usage:
    python3 tools/build.py                 # validate and write translations
    python3 tools/build.py --check         # validate only, write nothing
    python3 tools/build.py --strict        # missing translations are errors too
    python3 tools/build.py --catalogs PATH # read catalogs from another Cling.app
"""

from __future__ import annotations

import argparse
import json
import plistlib
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_SOURCES = REPO / "sources"
DEFAULT_OUT = REPO / "translations" / "zh-Hans.lproj"
DEFAULT_CATALOGS = Path("/Applications/Cling.app/Contents/Resources/Limba")
TABLES = ("Localizable", "Lowtech")
LANGUAGE = "zh-Hans"

# ---------------------------------------------------------------------------
# Format specifiers — a port of LimbaKit's Sources/LimbaCore/FormatSpecifiers.swift.
# LimbaKit drops a translation whose placeholders do not fit the source text, so
# this script checks the same rules before writing the files.
# ---------------------------------------------------------------------------

PATTERN = re.compile(
    r"%(?:(\d+)\$)?(#@[^@]+@|[-+0#]*(?:\d+|\*)?(?:\.(?:\d+|\*))?(hh|h|ll|l|q|L|z|t|j)?([@dDiuUxXoOfFeEgGcCsSpaA]))"
)


def parse_specifiers(text: str):
    out = []
    i = 0
    while i < len(text):
        j = text.find("%", i)
        if j < 0:
            break
        if j + 1 < len(text) and text[j + 1] == "%":
            i = j + 2
            continue
        m = PATTERN.match(text, j)
        if m:
            position = int(m.group(1)) if m.group(1) else None
            if m.group(2).startswith("#@"):
                kind = m.group(2)
            else:
                kind = (m.group(3) or "") + (m.group(4) or "")
            out.append({"raw": m.group(0), "position": position, "type": kind})
            i = m.end()
        else:
            i = j + 1
    return out


def normalize(kind: str) -> str:
    if not kind:
        return kind
    c = kind[-1]
    if c in "diD":
        return "int"
    if c in "uU":
        return "uint"
    if c in "xXoO":
        return "hex" + c
    if c in "fFeEgGaA":
        return "float"
    return kind


def argument_numbers(specifiers):
    plain = 0
    out = []
    for spec in specifiers:
        if spec["position"] is not None:
            out.append(spec["position"])
        else:
            plain += 1
            out.append(plain)
    return out


def arguments(text: str):
    out = {}
    specs = parse_specifiers(text)
    for spec, position in zip(specs, argument_numbers(specs)):
        if "*" in spec["raw"]:
            return None
        kind = "int" if spec["type"].startswith("#@") else normalize(spec["type"])
        if position in out and out[position] != kind:
            return None
        out[position] = kind
    return out


def signature(text: str):
    return sorted(normalize(spec["type"]) for spec in parse_specifiers(text))


def compatible(translation: str, source: str) -> bool:
    if translation == source:
        return True
    wanted = parse_specifiers(translation)
    if not wanted:
        return True
    if any("*" in spec["raw"] for spec in wanted):
        return signature(translation) == signature(source)
    reads = arguments(translation)
    passed = arguments(source)
    if reads is None or passed is None:
        return False
    for position, kind in reads.items():
        if position not in passed:
            return False
        given = passed[position]
        if given == kind:
            continue
        if given in ("int", "uint") and kind in ("int", "uint"):
            continue
        return False
    return True


def plural_form_fits(text: str, source: str, value_type: str = "%lld") -> bool:
    passed = arguments(source)
    for spec in parse_specifiers(text):
        if spec["position"] is not None and spec["position"] != 1:
            if passed is None or spec["position"] not in passed:
                return False
            if not compatible("%%%d$%s" % (spec["position"], spec["type"]), source):
                return False
        else:
            raw = re.sub(r"^%\d+\$", "%", spec["raw"])
            if not compatible(raw, value_type):
                return False
    return True


def visible_length(text: str) -> int:
    """Length as Limba counts it: a placeholder like %@ counts as one character."""
    length = len(text)
    for spec in parse_specifiers(text):
        length -= len(spec["raw"]) - 1
    return length


# ---------------------------------------------------------------------------
# Catalogs
# ---------------------------------------------------------------------------


def load_catalog(catalog_dir: Path, table: str):
    """Return the translatable entries of <table>.xcstrings, as LimbaKit reads them."""
    path = catalog_dir / f"{table}.xcstrings"
    catalog = json.loads(path.read_text(encoding="utf-8"))
    source_language = catalog.get("sourceLanguage", "en")
    rows = []
    for key, entry in catalog.get("strings", {}).items():
        if not key or entry.get("extractionState") == "stale":
            continue
        loc = (entry.get("localizations") or {}).get(source_language) or {}
        plural = None
        forms = (loc.get("variations") or {}).get("plural")
        if forms:
            plural = {}
            for category, variation in forms.items():
                value = (variation.get("stringUnit") or {}).get("value")
                if value is not None:
                    plural[category] = value
        text = (loc.get("stringUnit") or {}).get("value") or (plural or {}).get("other") or key
        should_translate = entry.get("shouldTranslate", True) and any(c.isalpha() for c in text)
        rows.append(
            {
                "key": key,
                "text": text,
                "plural": plural,
                "translate": bool(should_translate),
            }
        )
    return rows


def load_max_length(catalog_dir: Path):
    path = catalog_dir / "app.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("maxLength", {})


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--catalogs", type=Path, default=DEFAULT_CATALOGS, help="Cling's Contents/Resources/Limba folder")
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES, help="folder with <Table>.json sources")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output .lproj folder")
    parser.add_argument("--check", action="store_true", help="validate only; do not write files")
    parser.add_argument("--strict", action="store_true", help="treat missing translations as errors")
    args = parser.parse_args()

    if not (args.catalogs / "Localizable.xcstrings").exists():
        print(f"找不到 String Catalog：{args.catalogs}", file=sys.stderr)
        print("请确认已安装 Cling，或用 --catalogs 指向 Cling.app/Contents/Resources/Limba。", file=sys.stderr)
        return 2

    max_length = load_max_length(args.catalogs)
    errors: list[str] = []
    missing: list[str] = []
    unused: list[str] = []
    outputs = {}

    for table in TABLES:
        source_path = args.sources / f"{table}.json"
        if not source_path.exists():
            errors.append(f"{table}: 缺少翻译源 {source_path}")
            continue
        translation = json.loads(source_path.read_text(encoding="utf-8"))
        rows = load_catalog(args.catalogs, table)
        by_key = {row["key"]: row for row in rows}

        strings = {}
        stringsdict = {}
        translated_count = 0
        plural_count = 0

        for row in rows:
            key = row["key"]
            zh = translation.get(key)
            if zh is None:
                if row["translate"]:
                    missing.append(f"{table}: {key!r}")
                continue
            if not isinstance(zh, str):
                errors.append(f"{table}: {key!r} 的译文不是字符串")
                continue
            translated_count += 1

            if row["plural"] is not None:
                plural_count += 1
                if not compatible("%#@value@", row["text"]):
                    errors.append(f"{table}: {key!r} 的源文本无法按复数格式读取")
                elif not plural_form_fits(zh, row["text"]):
                    errors.append(f"{table}: {key!r} 的复数译文占位符不匹配：{zh!r}")
                stringsdict[key] = {
                    "NSStringLocalizedFormatKey": "%#@value@",
                    "value": {
                        "NSStringFormatSpecTypeKey": "NSStringPluralRuleType",
                        "NSStringFormatValueTypeKey": "lld",
                        "other": zh,
                    },
                }
            else:
                if not compatible(zh, row["text"]):
                    errors.append(
                        f"{table}: {key!r} 的占位符不匹配\n  源文本: {row['text']!r}\n  译文:   {zh!r}"
                    )
                strings[key] = zh

            limit = max_length.get(key)
            if limit is not None and visible_length(zh) > limit:
                errors.append(f"{table}: {key!r} 译文过长（{visible_length(zh)} > {limit}）：{zh!r}")

        for key in translation:
            if key not in by_key:
                unused.append(f"{table}: {key!r}")

        outputs[table] = (strings, stringsdict)
        print(f"{table}: 已写入 {translated_count} 条译文（其中复数规则 {plural_count} 条）")

    if missing:
        print(f"\n缺少译文 {len(missing)} 条：", file=sys.stderr)
        for line in missing[:20]:
            print(f"  {line}", file=sys.stderr)
        if len(missing) > 20:
            print(f"  … 以及另外 {len(missing) - 20} 条", file=sys.stderr)
    if unused:
        print(f"\n源文件中有 {len(unused)} 条目录中不存在或无需翻译的键：", file=sys.stderr)
        for line in unused[:20]:
            print(f"  {line}", file=sys.stderr)
        if len(unused) > 20:
            print(f"  … 以及另外 {len(unused) - 20} 条", file=sys.stderr)
    if errors:
        print(f"\n发现 {len(errors)} 个错误：", file=sys.stderr)
        for line in errors:
            print(f"  {line}", file=sys.stderr)

    if errors or (args.strict and missing):
        print("\n校验失败，未写入文件。", file=sys.stderr)
        return 1

    if args.check:
        print("\n校验通过（--check，未写入文件）。")
        return 0

    args.out.mkdir(parents=True, exist_ok=True)
    for table, (strings, stringsdict) in outputs.items():
        for suffix, data in ((".strings", strings), (".stringsdict", stringsdict)):
            path = args.out / f"{table}{suffix}"
            path.write_bytes(plistlib.dumps(data, fmt=plistlib.FMT_XML, sort_keys=True))
            print(f"已写入 {path}")

    print("\n完成。运行 ./install.sh 把译文安装到 Cling。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
