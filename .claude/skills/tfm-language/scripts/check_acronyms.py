#!/usr/bin/env python3
"""Ground-truth checker for the acronym protocol of the TFM.

Deriva el orden real de lectura del manuscrito siguiendo los `{{< include >}}`
de content/index.qmd, localiza dónde se define y se usa cada sigla, y lo
cruza con el anexo (content/_sections/annex/siglas.qmd) para que Claude nunca
tenga que adivinar si una sigla está definida, duplicada, usada antes de
tiempo o ausente del anexo.

Uso:
    python3 check_acronyms.py [--root RUTA] [--index RUTA] [--annex RUTA]
                               [--acronym XX] [--format json|text]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

INCLUDE_RE = re.compile(r'\{\{<\s*include\s+["\']?([^"\'>\s]+)["\']?\s*>\}\}')

DEF_RE = re.compile(
    r'(?:\*(?P<italic>[^*\n]{2,80}?)\*'
    r'|(?P<plain>[A-Za-zÁÉÍÓÚÑÜñáéíóúü][\w\-ÁÉÍÓÚÑÜñáéíóúü]*'
    r'(?:\s+[A-Za-zÁÉÍÓÚÑÜñáéíóúü][\w\-ÁÉÍÓÚÑÜñáéíóúü]*){0,5}))'
    r'\s*\(\s*(?P<acr>[A-ZÁÉÍÓÚÑÜ]{2,8})\s*\)'
)

ANNEX_RE = re.compile(r'^\s*-\s+\*\*([A-ZÁÉÍÓÚÑÜ]{2,8})\*\*:\s*(.+?)\s*$')

SPANISH_FUNCTION_WORDS = {"de", "del", "la", "el", "los", "las", "y", "en", "para", "con"}


def looks_spanish(term: str) -> bool:
    lowered = term.lower()
    if re.search(r"[áéíóúñ]", lowered):
        return True
    return any(tok in SPANISH_FUNCTION_WORDS for tok in lowered.split())


def resolve_order(index_path: Path) -> tuple[list[Path], set[Path]]:
    """DFS por los `{{< include >}}` a partir de index.qmd. Devuelve
    (orden_de_lectura, ficheros_visitados).

    Quarto resuelve las rutas de `{{< include >}}` (incluso las anidadas,
    dentro de un fichero que a su vez fue incluido) relativas al directorio
    del documento raíz, no al directorio del fichero que contiene el
    include. Replicamos ese comportamiento aquí para que el orden de
    lectura coincida con el que realmente usa el render."""
    order: list[Path] = []
    visited: set[Path] = set()
    root_dir = index_path.resolve().parent

    def dfs(path: Path) -> None:
        resolved = path.resolve()
        if resolved in visited or not resolved.exists():
            return
        visited.add(resolved)
        order.append(resolved)
        text = resolved.read_text(encoding="utf-8")
        for match in INCLUDE_RE.finditer(text):
            dfs(root_dir / match.group(1))

    dfs(index_path)
    return order, visited


def find_orphan_files(content_dir: Path, visited: set[Path]) -> list[Path]:
    orphans = [p.resolve() for p in sorted(content_dir.rglob("*.qmd"))]
    return [p for p in orphans if p not in visited]


def scan_definitions(path: Path, rank: int | None) -> list[dict]:
    defs = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        for m in DEF_RE.finditer(line):
            term = m.group("italic") or m.group("plain")
            defs.append({
                "file": path,
                "line": line_no,
                "term": term.strip(),
                "acronym": m.group("acr"),
                "italic": m.group("italic") is not None,
                "rank": rank,
                "_acr_span": (m.start("acr"), m.end("acr")),
            })
    return defs


def scan_annex(annex_path: Path) -> dict[str, dict]:
    if not annex_path.exists():
        return {}
    annex = {}
    for line_no, line in enumerate(annex_path.read_text(encoding="utf-8").splitlines(), start=1):
        m = ANNEX_RE.match(line)
        if m:
            annex[m.group(1)] = {"term": m.group(2), "line": line_no}
    return annex


def scan_usages(path: Path, rank: int | None, acronyms: set[str], defs_on_file: list[dict]) -> list[dict]:
    usages = []
    by_line: dict[int, list[tuple[int, int]]] = {}
    for d in defs_on_file:
        by_line.setdefault(d["line"], []).append(d["_acr_span"])

    lines = path.read_text(encoding="utf-8").splitlines()
    for line_no, line in enumerate(lines, start=1):
        def_spans = by_line.get(line_no, [])
        for acr in acronyms:
            for m in re.finditer(r"(?<![*\w])" + re.escape(acr) + r"(?!\w)", line):
                span = (m.start(), m.end())
                if any(span == s for s in def_spans):
                    continue
                usages.append({"file": path, "line": line_no, "acronym": acr, "rank": rank})
    return usages


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def build_report(root: Path, index_path: Path, annex_path: Path) -> dict:
    order, visited = resolve_order(index_path)
    content_dir = index_path.parent
    orphans = find_orphan_files(content_dir, visited)

    file_rank = {p: i for i, p in enumerate(order)}

    all_defs: list[dict] = []
    for p in order:
        all_defs.extend(scan_definitions(p, file_rank[p]))
    for p in orphans:
        all_defs.extend(scan_definitions(p, None))

    annex = scan_annex(annex_path)

    known_acronyms = {d["acronym"] for d in all_defs} | set(annex.keys())

    all_usages: list[dict] = []
    defs_by_file: dict[Path, list[dict]] = {}
    for d in all_defs:
        defs_by_file.setdefault(d["file"], []).append(d)
    for p in order:
        all_usages.extend(scan_usages(p, file_rank[p], known_acronyms, defs_by_file.get(p, [])))
    for p in orphans:
        all_usages.extend(scan_usages(p, None, known_acronyms, defs_by_file.get(p, [])))

    defs_by_acr: dict[str, list[dict]] = {}
    for d in all_defs:
        defs_by_acr.setdefault(d["acronym"], []).append(d)
    usages_by_acr: dict[str, list[dict]] = {}
    for u in all_usages:
        usages_by_acr.setdefault(u["acronym"], []).append(u)

    def sort_key(item: dict) -> tuple[int, int]:
        r = item["rank"]
        return (r if r is not None else 10**9, item["line"])

    duplicate_definitions = []
    for acr, ds in defs_by_acr.items():
        if len(ds) > 1:
            terms = {d["term"] for d in ds}
            duplicate_definitions.append({
                "acronym": acr,
                "occurrences": [{"file": rel(root, d["file"]), "line": d["line"], "term": d["term"]} for d in sorted(ds, key=sort_key)],
                "term_mismatch": len(terms) > 1,
            })

    missing_from_annex = [
        {"acronym": acr, "first_definition": {"file": rel(root, sorted(ds, key=sort_key)[0]["file"]), "line": sorted(ds, key=sort_key)[0]["line"]}}
        for acr, ds in defs_by_acr.items() if acr not in annex
    ]

    annex_unused = [
        {"acronym": acr, "term": info["term"]}
        for acr, info in annex.items()
        if acr not in defs_by_acr and acr not in usages_by_acr
    ]

    used_before_defined = []
    for acr, us in usages_by_acr.items():
        ordered_us = [u for u in us if u["rank"] is not None]
        ordered_ds = [d for d in defs_by_acr.get(acr, []) if d["rank"] is not None]
        if not ordered_us or not ordered_ds:
            continue
        first_use = min((u["rank"], u["line"]) for u in ordered_us)
        first_def = min((d["rank"], d["line"]) for d in ordered_ds)
        if first_use < first_def:
            first_use_item = min(ordered_us, key=lambda u: (u["rank"], u["line"]))
            first_def_item = min(ordered_ds, key=lambda d: (d["rank"], d["line"]))
            used_before_defined.append({
                "acronym": acr,
                "used_at": {"file": rel(root, first_use_item["file"]), "line": first_use_item["line"]},
                "defined_at": {"file": rel(root, first_def_item["file"]), "line": first_def_item["line"]},
            })

    used_without_definition = [
        {"acronym": acr, "first_usage": {"file": rel(root, sorted(us, key=sort_key)[0]["file"]), "line": sorted(us, key=sort_key)[0]["line"]}}
        for acr, us in usages_by_acr.items() if acr not in defs_by_acr
    ]

    italics_needs_judgment = []
    for d in all_defs:
        spanish_looking = looks_spanish(d["term"])
        ambiguous = (d["italic"] and spanish_looking) or (not d["italic"] and not spanish_looking)
        if ambiguous:
            italics_needs_judgment.append({
                "acronym": d["acronym"],
                "term": d["term"],
                "file": rel(root, d["file"]),
                "line": d["line"],
                "italicized": d["italic"],
                "note": "Revisar con el criterio de origen (regla 3): el script no puede decidirlo por sí solo.",
            })

    issues = {
        "duplicate_definitions": duplicate_definitions,
        "missing_from_annex": missing_from_annex,
        "used_before_defined": used_before_defined,
        "used_without_definition": used_without_definition,
        "annex_unused": annex_unused,
        "italics_needs_judgment": italics_needs_judgment,
    }

    error_count = (
        len(duplicate_definitions) + len(missing_from_annex)
        + len(used_before_defined) + len(used_without_definition)
    )
    informational_count = len(annex_unused) + len(italics_needs_judgment)

    return {
        "order": [{"file": rel(root, p), "rank": i} for i, p in enumerate(order)],
        "unordered_files": [rel(root, p) for p in orphans],
        "definitions": [
            {"file": rel(root, d["file"]), "line": d["line"], "acronym": d["acronym"], "term": d["term"], "italic": d["italic"]}
            for d in sorted(all_defs, key=sort_key)
        ],
        "annex": {acr: {"term": info["term"], "line": info["line"]} for acr, info in annex.items()},
        "issues": issues,
        "summary": {
            "total_acronyms": len(known_acronyms),
            "errors": error_count,
            "informational": informational_count,
        },
    }


def filter_by_acronym(report: dict, acronym: str) -> dict:
    acronym = acronym.upper()
    filtered = dict(report)
    filtered["definitions"] = [d for d in report["definitions"] if d["acronym"] == acronym]
    filtered["annex"] = {k: v for k, v in report["annex"].items() if k == acronym}
    filtered["issues"] = {
        key: [item for item in items if item.get("acronym") == acronym]
        for key, items in report["issues"].items()
    }
    return filtered


def format_text(report: dict) -> str:
    lines = []
    lines.append("=== Orden de lectura ===")
    for entry in report["order"]:
        lines.append(f"  [{entry['rank']}] {entry['file']}")
    if report["unordered_files"]:
        lines.append("  (sin incluir en index.qmd: " + ", ".join(report["unordered_files"]) + ")")

    lines.append("")
    lines.append("=== Definiciones encontradas ===")
    for d in report["definitions"]:
        style = "cursiva" if d["italic"] else "sin cursiva"
        lines.append(f"  {d['file']}:{d['line']} — {d['term']} ({d['acronym']}) [{style}]")

    lines.append("")
    lines.append("=== Anexo (siglas.qmd) ===")
    for acr, info in report["annex"].items():
        lines.append(f"  {acr}: {info['term']} (línea {info['line']})")

    error_count = sum(len(report["issues"][k]) for k in ("missing_from_annex", "duplicate_definitions", "used_before_defined", "used_without_definition"))
    informational_count = sum(len(report["issues"][k]) for k in ("annex_unused", "italics_needs_judgment"))

    lines.append("")
    lines.append(f"=== Errores ({error_count}) ===")
    for item in report["issues"]["missing_from_annex"]:
        loc = item["first_definition"]
        lines.append(f"  [missing_from_annex] {item['acronym']} definida en {loc['file']}:{loc['line']} pero ausente del anexo")
    for item in report["issues"]["duplicate_definitions"]:
        lines.append(f"  [duplicate_definitions] {item['acronym']} definida {len(item['occurrences'])} veces" + (" (con término distinto!)" if item["term_mismatch"] else ""))
        for occ in item["occurrences"]:
            lines.append(f"      {occ['file']}:{occ['line']} — {occ['term']}")
    for item in report["issues"]["used_before_defined"]:
        lines.append(f"  [used_before_defined] {item['acronym']} usada en {item['used_at']['file']}:{item['used_at']['line']} antes de definirse en {item['defined_at']['file']}:{item['defined_at']['line']}")
    for item in report["issues"]["used_without_definition"]:
        loc = item["first_usage"]
        lines.append(f"  [used_without_definition] {item['acronym']} usada en {loc['file']}:{loc['line']} sin definición previa en el cuerpo")

    lines.append("")
    lines.append(f"=== Informativo ({informational_count}) ===")
    for item in report["issues"]["annex_unused"]:
        lines.append(f"  [annex_unused] {item['acronym']} ({item['term']}) está en el anexo pero no se usa aún en el cuerpo")
    for item in report["issues"]["italics_needs_judgment"]:
        lines.append(f"  [italics_needs_judgment] {item['acronym']} ({item['term']}) en {item['file']}:{item['line']} — {'cursiva' if item['italicized'] else 'sin cursiva'}, revisar criterio de origen")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default_root = Path(__file__).resolve().parents[4]
    parser.add_argument("--root", type=Path, default=default_root)
    parser.add_argument("--index", type=Path, default=Path("content/index.qmd"))
    parser.add_argument("--annex", type=Path, default=Path("content/_sections/annex/siglas.qmd"))
    parser.add_argument("--acronym", type=str, default=None)
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args()

    root = args.root.resolve()
    index_path = args.index if args.index.is_absolute() else root / args.index
    annex_path = args.annex if args.annex.is_absolute() else root / args.annex

    if not index_path.exists():
        print(f"error: no existe {index_path}", file=sys.stderr)
        return 1

    report = build_report(root, index_path, annex_path)
    if args.acronym:
        report = filter_by_acronym(report, args.acronym)

    if args.format == "text":
        print(format_text(report))
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
