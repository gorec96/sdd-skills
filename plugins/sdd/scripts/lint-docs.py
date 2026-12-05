#!/usr/bin/env python3
"""Counts what the writing rules make countable, on a generated docs/ folder.

The five Writing rules (skills/docs/SKILL.md § Conventions) and the page shape (§4) split in
two: what a script can count (sentence words, page lines, file rows, nested
bullets) and what only a reread catches (opening sentence, steps, plain words, bold,
domain terms). Each violation carries a label naming its rule. This counts the
first half, so "number of corrections" is a before/after diff and not an estimate.

Advisory, never a gate: it always exits 0. The separator is the page's FIRST `##`,
never the Italian string -- docs generated in another language localize it.

Usage:
  lint-docs.py <docs-dir>
  lint-docs.py --selftest
"""
import re
import sys
from pathlib import Path

MAX_WORDS = 25
MAX_LINES = 120
MAX_FILES = 7
SEPARATOR = re.compile(r"^## ")
NESTED = re.compile(r"^(?:\s{2,}|\t)(?:[-*]|\d+\.)\s")
INLINE_CODE = re.compile(r"`[^`]*`")
DOC_LINK = re.compile(r"\]\(\d\d-[a-z0-9-]+(?:-\d)?\.md\)")
TECHNICAL = re.compile(r"/v\d|\b(?:GET|POST|PUT|PATCH|DELETE)\b|\.(?:ts|js|py|go|php|rb)\b|\(\.\./")
PRODUCT = re.compile(r"\b[A-Z][A-Za-z0-9]*\.js\b")  # Next.js, D3.js: a product's name, which the readable part may carry
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀÈÉÌÒÙ`*\[\d])")  # a sentence may open with code, bold, a link or a number
FILE_CELL = re.compile(r"^`[^`]*[/.][^`]*`$")  # `orders.service.ts`, `dto/`: a path, not a role or a field name


def body_lines(lines):
    """-> [(lineno, text)] outside fenced blocks, tables, headings and comments."""
    out, fence = [], False
    for n, raw in enumerate(lines, 1):
        if raw.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence or not raw.strip():
            continue
        if raw.startswith(("#", "|", "<!--")):
            continue
        out.append((n, raw))
    return out


def sentences(text):
    """Split on .!? + uppercase; inline code masked and list/quote markers dropped."""
    masked = INLINE_CODE.sub(lambda m: "`" + "x" * (len(m.group()) - 2) + "`", text)
    stripped = re.sub(r"^\s*(?:>\s*)*(?:\d+\.|[-*])?\s*", "", masked)
    return [s for s in SENTENCE_END.split(stripped) if s.strip()]


def file_table_rows(lines, start):
    """First cells of the first table under `start` whose first row names a file: a table of roles, fields or
    states opens with inline code too, and is no file table."""
    fence, rows, seen = False, None, False
    for raw in lines[start:]:
        if raw.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if raw.startswith("|"):
            cells = [c.strip() for c in raw.strip("|").split("|")]
            if not seen:
                if not cells or not FILE_CELL.match(cells[0]):
                    continue  # header or a non-file table: keep looking
                seen, rows = True, []
            if set(cells[0]) <= set("-: "):
                continue  # the |---|---| separator row
            rows.append(cells[0])
        elif seen:
            break
    return rows


def lint(path):
    lines = path.read_text().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    add = lambda n, req, msg: out.append((n, req, msg))

    if len(lines) > MAX_LINES:
        add(len(lines), "page-length", f"{len(lines)} lines > {MAX_LINES} — split into {path.stem}-1.md / -2.md")

    heads = [i for i, l in enumerate(lines) if SEPARATOR.match(l)]
    sep = heads[0] if heads else None
    if path.name != "README.md" and sep is None:
        add(1, "no-separator", "warning: no `##` section — no separator, legitimate only without technical detail")

    for n, raw in body_lines(lines):
        if NESTED.match(raw):
            add(n, "nested-list", "nested list — hierarchical content becomes a code block")
        for s in sentences(raw):
            w = sum(1 for tok in s.split() if re.search(r"\w", tok))  # a dash or an arrow standing alone is no word
            if w > MAX_WORDS:
                add(n, "sentence-length", f"{w} words > {MAX_WORDS}: {s.strip()[:50]}…")
        if sep is not None and n - 1 < sep:
            prose = "".join(part if i % 2 else PRODUCT.sub("", part) for i, part in enumerate(re.split(r"(`[^`]*`)", raw)))  # `App.js` in code is a file
            m = TECHNICAL.search(DOC_LINK.sub("]()", prose))
            if m:
                add(n, "above-separator", f"{m.group()!r} above the separator — technical detail belongs below it")

    if sep is not None:
        rows = file_table_rows(lines, sep)
        if rows:
            # The overflow row links the folder or holds `…`: whatever is not one file's name is not counted.
            files = sum(1 for r in rows if FILE_CELL.match(r) and r.strip("` ") != "...")
            if files > MAX_FILES:
                add(sep + 1, "file-table", f"{files} files > {MAX_FILES} — keep 7 and add one row linking the folder")
    return sorted(out)


def cmd_lint(docs_dir):
    pages = sorted(Path(docs_dir).glob("*.md"))
    if not pages:
        sys.exit(f"no .md pages in {docs_dir}")
    total, dirty = 0, 0
    for p in pages:
        found = lint(p)
        for n, req, msg in found:
            print(f"{p.name}:{n}  {req}  {msg}")
        total += len(found)
        dirty += bool(found)
    print(f"\n{total} violation(s) in {dirty} of {len(pages)} page(s)")


def selftest():
    import tempfile

    def sentence(n):
        """An n-word sentence, built rather than counted by hand."""
        return " ".join(["Parola"] * (n - 1)) + " finale."

    clean = ["<!-- @generated: 2026-09-21 -->", "# 01 — Posizioni", "",
             "Qui l'azienda pubblica le posizioni aperte e ne segue lo stato.", "",
             "1. Crei una posizione.", "2. La apri alle candidature.", "",
             "## Dettaglio tecnico", "", "> Cartella: [`src/positions/`](../src/positions/)", "",
             "| File | Ruolo |", "|---|---|"] + \
            [f"| `f{i}.ts` | Ruolo {i} |" for i in range(7)] + \
            ["| `…` | Il resto: [`src/positions/`](../src/positions/) |", "",
             sentence(MAX_WORDS), "", "> " + sentence(MAX_WORDS)]
    assert len(clean[-3].split()) == MAX_WORDS, clean[-3]
    assert len(clean[-1].split()) == MAX_WORDS + 1, clean[-1]  # the `>` marker, dropped by sentences()

    dirty = ["# 02 — Sporca", "",
             sentence(MAX_WORDS + 1),
             "Chiama `GET /v1/positions` e leggi `positions.controller.ts`.",
             "> Cartella: [`src/positions/`](../src/positions/)", "",
             "## Dettaglio tecnico", "", "- primo", "  - annidato", "",
             "| File | Ruolo |", "|---|---|"] + \
            [f"| `g{i}.ts` | Ruolo {i} |" for i in range(8)] + [""] * 110
    assert len(dirty[2].split()) == MAX_WORDS + 1, dirty[2]

    with tempfile.TemporaryDirectory() as d:
        docs = Path(d)
        (docs / "01-clean.md").write_text("\n".join(clean) + "\n")
        (docs / "02-dirty.md").write_text("\n".join(dirty) + "\n")
        (docs / "README.md").write_text("# Docs\n\nIndice delle pagine.\n")

        assert lint(docs / "01-clean.md") == [], lint(docs / "01-clean.md")
        assert lint(docs / "README.md") == [], lint(docs / "README.md")  # no separator expected

        reqs = [r for _, r, _ in lint(docs / "02-dirty.md")]
        for r in ("file-table", "sentence-length", "nested-list", "page-length"):
            assert reqs.count(r) == 1, (r, reqs)
        assert reqs.count("above-separator") == 2, reqs  # inline code + the blockquote folder link
        assert "no-separator" not in reqs, reqs  # its first ## IS the separator

        ok = ["# 03 — Ordini", "", "L'interfaccia è scritta in Next.js (framework web) e i grafici usano D3.js (libreria di grafici).", "",
              "Il campo cambia solo quando " + " ".join(["parola"] * 10) + " finale. `closed` resta fermo " + " ".join(["parola"] * 8) + " fine.",
              "Una posizione nasce sempre " + " ".join(["parola"] * 12) + " così. **open** è lo stato " + " ".join(["parola"] * 7) + " fine.",
              "- `nodeId` — " + " ".join(["parola"] * 23) + " fine.", "",
              "## Dettaglio tecnico", "", "### Ruoli", "", "| Ruolo | Cosa fa |", "|---|---|"] + \
             [f"| `role{i}` | Ruolo {i} |" for i in range(9)] + ["", "### File e responsabilità", "", "| File | Ruolo |", "|---|---|"] + \
             [f"| `f{i}.ts` | Ruolo {i} |" for i in range(7)] + ["| [`src/orders/`](../src/orders/) | Tutti gli altri file |"]
        (docs / "03-ok.md").write_text("\n".join(ok) + "\n")
        assert lint(docs / "03-ok.md") == [], lint(docs / "03-ok.md")  # none of these is a violation
        bad = ok[:8] + ["Leggi `Header.js` e orders.service.js prima.", "- `nodeId` — " + " ".join(["parola"] * 24) + " fine.", ""] + ok[8:-1] + ["| `f7.ts` | Ruolo 7 |"]
        (docs / "04-bad.md").write_text("\n".join(bad) + "\n")
        reqs = [r for _, r, _ in lint(docs / "04-bad.md")]
        assert sorted(reqs) == ["above-separator", "file-table", "sentence-length"], lint(docs / "04-bad.md")  # the real ones still fire
    print("selftest ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if a[0] == "--selftest":
        selftest()
    else:
        cmd_lint(a[0])
