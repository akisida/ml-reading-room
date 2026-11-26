"""Builds app/content/turing-1950.json.

Text: extracted from paper.pdf with pdftotext. A paragraph belongs to the PDF page where it starts;
a paragraph cut by a page break is joined back. Text fixes come from FIXES below and from the
"fixes" list in each questions file ([old, new] pairs, applied to the whole paper). In a fix, the
character U+23CE (⏎) is a line break inside one paragraph; such a paragraph is shown as a
monospace block (tables, formulas).

Questions: questions/turing-1950/pNN.json, one file per page:
  {n, title, note, minutes, fixes?: [[old, new]], groups: [{title, kind, instructions, limit?, options?, questions: [{q, a, alt?, opts?, ev: [...], ex}]}]}
kinds: tfng, ynng, gap, short (typed answers, `limit` = max words), mcq (opts A-D),
match (group.options = [{"k": "A", "t": "..."}], answer = option key).
Every evidence quote (`ev`) must occur verbatim in that page's text, or the build fails.

Run:  python -I build_turing.py            build content JSON
      python -I build_turing.py --dump N   print page N text (after fixes and joins)
      python -I build_turing.py --check N  validate questions/turing-1950/pNN.json only
"""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PDF = HERE.parent / "01 - Turing 1950 - Computing Machinery and Intelligence" / "paper.pdf"
QDIR = HERE / "questions" / "turing-1950"
OUT = HERE / "content" / "turing-1950.json"
NL = "⏎"

FIXES = [
    ("apart front the", "apart from the"),
    ("dangerous, If", "dangerous. If"),
    ("'imitation game.\"", "\"imitation game.\""),
    ("hearing -their", "hearing their"),
    ("A : Count", "A: Count"),
    ("possibility than an", "possibility that an"),
    ("in his bead", "in his head"),
    ("the)e operation", "the operation"),
]


def load_questions():
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted(QDIR.glob("p*.json"))]


def is_heading(l):
    return len(l) < 80 and bool(re.match(r"^\d+\. [A-Z]", l) or re.match(r"^\(\d+\) [A-Z]", l))


def paper_pages(fixes, warn=True):
    raw = subprocess.run(["pdftotext", "-enc", "UTF-8", str(PDF), "-"], capture_output=True, check=True).stdout.decode("utf-8")
    raw = raw.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    for a, b in fixes:
        if a not in raw and warn:
            print(f"WARNING fix not applied (text not found): {a!r}", file=sys.stderr)
        raw = raw.replace(a, b)
    pages = [[l.strip() for l in p.splitlines() if l.strip()] for p in raw.split("\f")]
    pages = [p for p in pages if p]
    pages[0] = [l for l in pages[0] if not l.startswith("A. M. Turing (1950)")
                and l not in ("COMPUTING MACHINERY AND INTELLIGENCE", "By A. M. Turing")]
    # join paragraphs cut by a page break
    for i in range(1, len(pages)):
        prev, cur = pages[i - 1], pages[i]
        if prev and cur and not is_heading(cur[0]) and (cur[0][0].islower() or not re.search(r"[.?!:\"')]$", prev[-1])):
            prev[-1] = prev[-1] + " " + cur.pop(0)
    return pages


def to_block(l):
    if is_heading(l):
        return {"h": l}
    if NL in l:
        return {"pre": l.replace(NL, "\n")}
    return {"p": l}


def build(only=None):
    qs = load_questions() if only is None else [json.loads((QDIR / f"p{only:02d}.json").read_text(encoding="utf-8"))]
    pages = paper_pages(FIXES + [tuple(f) for q in qs for f in q.get("fixes", [])])
    qmap = {q["n"]: q for q in qs}
    out_pages, bad = [], 0
    for idx, lines in enumerate(pages, 1):
        if idx not in qmap:
            continue
        q = qmap[idx]
        text = [to_block(l) for l in lines]
        full = " ".join(next(iter(b.values())) for b in text)
        n = 0
        for g in q["groups"]:
            for item in g["questions"]:
                n += 1
                item["id"] = n
                for e in item.get("ev", []):
                    if e not in full:
                        bad += 1
                        print(f"page {idx} q{n}: evidence not found: {e!r}", file=sys.stderr)
                if g["kind"] == "match" and item["a"] not in [o["k"] for o in g["options"]]:
                    bad += 1
                    print(f"page {idx} q{n}: answer {item['a']!r} not among options", file=sys.stderr)
                if g["kind"] == "mcq" and item["a"] not in "ABCD"[: len(item["opts"])]:
                    bad += 1
                    print(f"page {idx} q{n}: bad mcq answer", file=sys.stderr)
                if g["kind"] in ("tfng", "ynng") and item["a"] not in (["TRUE", "FALSE", "NOT GIVEN"] if g["kind"] == "tfng" else ["YES", "NO", "NOT GIVEN"]):
                    bad += 1
                    print(f"page {idx} q{n}: bad {g['kind']} answer", file=sys.stderr)
                if g["kind"] in ("gap", "short") and g.get("limit"):
                    for ans in [item["a"], *item.get("alt", [])]:
                        if len(ans.split()) > g["limit"]:
                            bad += 1
                            print(f"page {idx} q{n}: answer {ans!r} exceeds {g['limit']} words", file=sys.stderr)
        out_pages.append({"n": idx, "title": q["title"], "note": q["note"], "minutes": q.get("minutes", 20),
                          "text": text, "groups": q["groups"], "total": n})
    if bad:
        print(f"FAILED: {bad} problem(s); nothing written", file=sys.stderr)
        sys.exit(1)
    if only is not None:
        print(f"page {only} OK: {out_pages[0]['total']} questions, all evidence found")
        return
    paper = {
        "id": "turing-1950",
        "title": "Computing Machinery and Intelligence",
        "authors": "A. M. Turing",
        "year": 1950,
        "venue": "Mind 59(236): 433–460",
        "about": "Тьюринг заменяет вопрос «может ли машина мыслить?» проверяемой игрой в имитацию и разбирает возражения. В конце статьи он предлагает учить машину как ребёнка, то есть описывает машинное обучение.",
        "totalPages": len(pages),
        "pages": out_pages,
    }
    OUT.write_text(json.dumps(paper, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"written {OUT.name}: {len(out_pages)} of {len(pages)} pages")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--dump":
        qs = load_questions()
        pages = paper_pages(FIXES + [tuple(f) for q in qs for f in q.get("fixes", [])], warn=False)
        sys.stdout.reconfigure(encoding="utf-8")
        for l in pages[int(sys.argv[2]) - 1]:
            print(l, end="\n\n")
    elif len(sys.argv) > 2 and sys.argv[1] == "--check":
        build(int(sys.argv[2]))
    else:
        build()
