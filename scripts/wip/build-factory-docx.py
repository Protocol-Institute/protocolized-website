#!/Users/Venkat/.local/venvs/protocolized-website/bin/python
"""build-factory-docx.py — one .docx of a WIP volume for the [jdbb] studio factory.

    scripts/wip/build-factory-docx.py <slug> [--parts] [--styles]

Takes the included (not dropped) entries of wip/<slug>/project.json, in contents order,
from the drafts build-manuscript.py last synced into archive/chapters/, and writes
wip/<slug>/build/<slug>-factory-YYYYMMDD.docx (gitignored: it holds contributors' drafts).

The target is the factory's manuscript contract (github.com/djinna/jdbbs-manifest, pinned
below; studio.jdbb.net/help/send-your-manuscript.md): one .docx whose paragraph *style names*
say what each paragraph is. Converted with the factory's own reference.docx and
factory-docx.lua, fetched at the pinned commit into build/factory/.

The look is plain (US Letter, one font, no colors): it's a working copy for editing, and
the factory ignores fonts and spacing anyway. Made to be edited in Google Docs, which keeps only Normal, Title, Subtitle and Heading 1-6.
So by default every other factory style is written as the factory's text marker at the start
of the paragraph ([[quote]], [[epigraph]], [[code]], [[break]]), which survives Google Docs
and which the factory turns back into the style. --styles writes real styles instead.

Each chapter: Heading 1 with the title from project.json, then a Subtitle paragraph with
the authors (the byline). With --parts, Heading 1 is the part and Heading 2 the chapter
(the transmittal must then say the book has parts).

Structure and style names only: the authors' words are never changed. Per chapter it
  - drops the draft's own title and byline lines (re-made from project.json),
  - turns short all-bold paragraphs with a standard section name (Abstract, References,
    About the author…) into sub-heads,
  - re-levels the draft's headings under the chapter heading, keeping their order
    (the factory reads only Heading 1-3, so deeper levels are clamped to 3),
  - strips bold/italic/underline wrapped around a whole heading or link,
  - writes quotes, code and scene breaks as markers (see above).
Every change is listed on the console. PDF-only drafts are converted from their text
layer: check them against the PDF.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = "https://raw.githubusercontent.com/djinna/jdbbs-manifest"
MANIFEST_REF = "035d6b7feb9defb2c0026a7c5d38049f82b462c1"   # v0.2, read 2026-12-21
MANIFEST_FILES = {
    "reference.docx": "skills/jdbb-factory-manuscript/assets/reference.docx",
    "factory-docx.lua": "skills/jdbb-factory-manuscript/scripts/factory-docx.lua",
}
SECTION_NAMES = re.compile(
    r"^(abstract|summary|introduction|conclusions?|references|bibliography|works cited|sources|"
    r"notes|endnotes|acknowledge?ments|about the authors?|author bios?|bios?|"
    r"ai[- ]assistance( note)?|a note on ai( assistance)?)\s*[:.]?$", re.I)


# ── pandoc AST helpers ─────────────────────────────────────────────────────────

def pandoc_json(path: Path, media: Path) -> dict:
    fmt = {".docx": "docx", ".md": "markdown"}[path.suffix]
    out = subprocess.run(["pandoc", "-f", fmt, "-t", "json", path.name, f"--extract-media={media}"],
                         check=True, capture_output=True, text=True, cwd=path.parent).stdout
    return json.loads(out)


def stringify(x) -> str:
    if isinstance(x, list):
        return "".join(stringify(i) for i in x)
    if not isinstance(x, dict):
        return ""
    t, c = x.get("t"), x.get("c")
    if t == "Str":
        return c
    if t in ("Space", "SoftBreak", "LineBreak"):
        return " "
    if t in ("Note",):
        return ""
    if t in ("Link", "Image"):
        return stringify(c[1])
    if t in ("Code", "Math", "RawInline"):
        return c[1]
    if t in ("Quoted",):
        return '"' + stringify(c[1]) + '"'
    if t in ("Cite",):
        return stringify(c[1])
    if t in ("Span",):
        return stringify(c[1])
    if isinstance(c, list):
        return stringify(c)
    return ""


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def unwrap(inlines: list) -> list:
    """Strip Strong/Emph/Underline/Span that wrap the whole run (and stray spaces at the ends)."""
    while True:
        core = [i for i in inlines if i.get("t") not in ("Space", "SoftBreak")]
        if len(core) == 1 and core[0]["t"] in ("Strong", "Emph", "Underline"):
            inlines = core[0]["c"]
        elif len(core) == 1 and core[0]["t"] == "Span":
            inlines = core[0]["c"][1]
        else:
            break
    while inlines and inlines[0].get("t") in ("Space", "SoftBreak"):
        inlines = inlines[1:]
    while inlines and inlines[-1].get("t") in ("Space", "SoftBreak"):
        inlines = inlines[:-1]
    return inlines


def all_bold(inlines: list) -> bool:
    core = [i for i in inlines if i.get("t") not in ("Space", "SoftBreak")]
    return bool(core) and all(i["t"] == "Strong" for i in core)


def text_inlines(s: str) -> list:
    out = []
    for i, w in enumerate(s.split(" ")):
        if i:
            out.append({"t": "Space"})
        out.append({"t": "Str", "c": w})
    return out


def para(inlines: list) -> dict:
    return {"t": "Para", "c": inlines}


def raw_marker(name: str) -> dict:
    """A [[marker]] as raw OOXML text, so factory-docx.lua doesn't mistake it for a wiki-link."""
    return {"t": "RawInline", "c": ["openxml", f'<w:r><w:t xml:space="preserve">[[{name}]] </w:t></w:r>']}


def marker(name: str, inlines: list) -> dict:
    return para([raw_marker(name)] + inlines)


def styled(style: str, blocks: list) -> dict:
    return {"t": "Div", "c": [["", [], [["custom-style", style]]], blocks]}


def walk_inlines(blocks: list, fn) -> None:
    """Apply fn to every inline list inside blocks (in place)."""
    def inl(lst):
        lst[:] = fn(lst)
        for i in lst:
            c = i.get("c")
            t = i.get("t")
            if t in ("Emph", "Strong", "Underline", "Strikeout", "Superscript", "Subscript", "SmallCaps"):
                inl(c)
            elif t in ("Link", "Image", "Span"):
                inl(c[1])
            elif t == "Quoted":
                inl(c[1])
            elif t == "Note":
                blk(c)

    def blk(bl):
        for b in bl:
            t, c = b.get("t"), b.get("c")
            if t in ("Para", "Plain"):
                inl(c)
            elif t == "Header":
                inl(c[2])
            elif t in ("BlockQuote",):
                blk(c)
            elif t == "Div":
                blk(c[1])
            elif t in ("BulletList",):
                for item in c:
                    blk(item)
            elif t == "OrderedList":
                for item in c[1]:
                    blk(item)
            elif t == "LineBlock":
                for line in c:
                    inl(line)
    blk(blocks)


def link_unwrap(lst: list) -> list:
    for i in lst:
        if i.get("t") == "Link":
            i["c"][1] = unwrap(i["c"][1]) or i["c"][1]
    return lst


# ── PDF fallback ───────────────────────────────────────────────────────────────

def pdf_blocks(path: Path) -> list:
    """Paragraphs from a PDF's text layer; lines in a larger font than the body become headers."""
    doc = fitz.open(path)
    spans = []
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    if s["text"].strip():
                        spans.append(round(s["size"], 1))
    body = max(set(spans), key=spans.count) if spans else 10
    out = []
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            lines = b.get("lines", [])
            text = " ".join("".join(s["text"] for s in l["spans"]) for l in lines)
            text = re.sub(r"\s+", " ", text).strip()
            if not text or re.fullmatch(r"\d+", text):
                continue                       # empty or a page number
            size = max((s["size"] for l in lines for s in l["spans"]), default=body)
            if size > body + 1.5 and len(text) < 150:
                out.append({"t": "Header", "c": [1 if size > body + 5 else 2, ["", [], []], text_inlines(text)]})
            elif out and out[-1]["t"] == "Para" and not re.search(r"[.!?:\"”)]$", stringify(out[-1]["c"])):
                out[-1]["c"] += [{"t": "Space"}] + text_inlines(text)   # a paragraph split by a page break
            else:
                out.append(para(text_inlines(text)))
    return out


# ── one chapter ────────────────────────────────────────────────────────────────

def authors_str(a: list[str]) -> str:
    return a[0] if len(a) == 1 else ", ".join(a[:-1]) + " and " + a[-1]


def clean_chapter(e: dict, blocks: list, base: int, use_markers: bool, log) -> list:
    title_n = norm(e["title"])
    surnames = [norm(a).split()[-1] for a in e["authors"] if norm(a)]

    # 1. Drop the draft's own title and byline from the opening blocks. Short lines that are
    #    neither (an essay subtitle, a talk note, a date) are kept, and the scan goes on past
    #    them; it stops at the first heading or full paragraph of text.
    name_words = set(" ".join(norm(a) for a in e["authors"]).split()) | {"by", "and"}
    out, kept = [], []
    for k, b in enumerate(blocks):
        t = b["t"]
        if k >= 8 or t not in ("Header", "Para", "Plain", "HorizontalRule"):
            break
        if t == "HorizontalRule":
            log("dropped a rule under the title")
            continue
        raw = stringify(b["c"][2] if t == "Header" else b["c"])
        txt = norm(raw)
        if not txt:
            continue
        if (title_n.startswith(txt[:40]) or txt.startswith(title_n[:40]) or txt in title_n) \
                and len(txt) <= len(title_n) + 40:
            log(f"dropped the draft's title line “{raw[:60]}”")
            continue
        words = txt.split()
        residue = [w for w in words if w not in name_words]
        if t in ("Para", "Plain") and len(words) > len(residue) and len(residue) <= 3 and len(raw) < 200:
            log(f"dropped byline “{raw[:70]}”")
            continue
        if t == "Header" or len(raw) > 200:
            break
        kept.append(b)                      # short line of the author's own: keep it
    else:
        k = len(blocks)
    blocks = kept + blocks[k:]
    n_open = len(kept)

    # 2. All-bold paragraphs with a standard section name → headers (level fixed below).
    levels = sorted({b["c"][0] for b in blocks if b["t"] == "Header"})
    pseudo = levels[0] if levels else 1
    for k, b in enumerate(blocks):
        if b["t"] in ("Para", "Plain") and all_bold(b["c"]):
            name = stringify(b["c"]).strip()
            if SECTION_NAMES.match(name):
                blocks[k] = {"t": "Header", "c": [pseudo, ["", [], []], unwrap(b["c"])]}
                log(f"bold “{name}” → sub-head")

    # 3. Re-level headings under the chapter heading; strip whole-heading formatting.
    levels = sorted({b["c"][0] for b in blocks if b["t"] == "Header"})
    remap = {lv: min(base + r, 3) for r, lv in enumerate(levels)}
    for b in blocks:
        if b["t"] == "Header":
            b["c"][0] = remap[b["c"][0]]
            b["c"][1] = ["", [], []]
            b["c"][2] = unwrap(b["c"][2])
    if levels:
        log("headings " + ", ".join(f"H{a}→H{b}" for a, b in remap.items() if a != b) if any(a != b for a, b in remap.items()) else "headings kept")
    if any(r - 1 + base > 3 for r in range(1, len(levels) + 1)):
        log(f"⚠ {len(levels)} heading levels: the deepest are clamped to Heading 3")

    # 4. Quotes, code, scene breaks → markers (or styles).
    final = []
    for k, b in enumerate(blocks):
        t = b["t"]
        if t == "BlockQuote":
            epigraph = len(final) <= n_open   # before any text but the kept opening lines
            name = "epigraph" if epigraph else "quote"
            inner = [x for x in b["c"] if x["t"] in ("Para", "Plain")]
            if len(inner) != len(b["c"]) or not use_markers:
                final.append(styled("Epigraph" if epigraph else "Block Quote", b["c"]) if not use_markers else b)
                if use_markers and len(inner) != len(b["c"]):
                    log(f"⚠ a quotation holding lists or headings left as is (check it)")
                continue
            for x in inner:
                final.append(marker(name, x["c"]))
            log(f"{name}: {len(inner)} paragraph(s) marked")
        elif t == "CodeBlock":
            lines = b["c"][1].split("\n")
            if use_markers:
                final += [marker("code", [{"t": "Code", "c": [["", [], []], ln or " "]}]) for ln in lines]
            else:
                final.append(styled("Code Block", [para([{"t": "Code", "c": [["", [], []], ln]}]) for ln in lines]))
            log(f"code block ({len(lines)} lines)")
        elif t == "HorizontalRule":
            if final and k < len(blocks) - 1:
                final.append(para([raw_marker("break")]) if use_markers
                             else styled("Section Break", [para([{"t": "Str", "c": "* * *"}])]))
                log("rule → scene break")
        else:
            final.append(b)

    walk_inlines(final, link_unwrap)
    return final


# ── images ─────────────────────────────────────────────────────────────────────

MAX_PX = 2400            # print wants ≥ 1100 px for full width; more only adds bytes
HEAVY = 1_500_000        # re-encode rasters heavier than this as JPEG


def shrink_images(blocks: list) -> int:
    """Downscale big figures and re-encode heavy ones as JPEG, so the file stays under the
    factory's 50 MB. Rewrites the Image targets in blocks. Returns bytes saved."""
    saved, done = 0, {}

    def fix(lst):
        nonlocal saved
        for i in lst:
            if i.get("t") != "Image":
                continue
            src = Path(i["c"][2][0])
            if src in done:
                i["c"][2][0] = str(done[src]); continue
            new = src
            try:
                before = src.stat().st_size
                with Image.open(src) as im:
                    if max(im.size) > MAX_PX or before > HEAVY:
                        im.thumbnail((MAX_PX, MAX_PX))
                        if before > HEAVY and im.mode in ("RGB", "RGBA", "P", "L"):
                            rgb = Image.new("RGB", im.size, "white")
                            rgba = im.convert("RGBA")
                            rgb.paste(rgba, mask=rgba.split()[3])
                            new = src.with_name(src.stem + "-print.jpg")
                            rgb.save(new, "JPEG", quality=88, optimize=True)
                        else:
                            new = src.with_name(src.stem + "-print" + src.suffix)
                            im.save(new)
                        saved += before - new.stat().st_size
            except Exception as ex:
                print(f"    (left {src.name} as is: {ex})")
            done[src] = new
            i["c"][2][0] = str(new)
        return lst

    walk_inlines(blocks, fix)
    return saved


# ── plain look ─────────────────────────────────────────────────────────────────

KEEP_SIZE = {"Heading1": 32, "Heading2": 28, "Heading3": 24, "Subtitle": 24}   # half-points


def plainify(docx: Path) -> None:
    """A plain working copy: US Letter, 1-inch margins, one font, no colors. Only the look
    changes; style names (all the factory reads) and the text are untouched."""
    import zipfile, shutil
    tmp = docx.with_suffix(".tmp")
    with zipfile.ZipFile(docx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename in ("word/styles.xml", "word/stylesWithEffects.xml"):
                x = data.decode()
                x = re.sub(r"<w:color [^>]*/>|<w:rFonts [^>]*/>", "", x)
                def style(m):
                    sid = m.group(1)
                    body = re.sub(r"<w:szCs? [^>]*/>", "", m.group(0))
                    if sid in KEEP_SIZE:
                        body = body.replace("</w:rPr>", f'<w:sz w:val="{KEEP_SIZE[sid]}"/></w:rPr>', 1) \
                            if "</w:rPr>" in body else body.replace("</w:style>", f'<w:rPr><w:b/><w:sz w:val="{KEEP_SIZE[sid]}"/></w:rPr></w:style>')
                    return body
                x = re.sub(r'<w:style [^>]*w:styleId="([^"]+)".*?</w:style>', style, x, flags=re.S)
                x = re.sub(r"<w:rPrDefault>.*?</w:rPrDefault>",
                           '<w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:eastAsia="Arial" w:cs="Arial"/>'
                           '<w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>', x, flags=re.S)
                data = x.encode()
            elif item.filename == "word/document.xml":
                x = data.decode()
                x = re.sub(r"<w:pgSz [^>]*/>", '<w:pgSz w:w="12240" w:h="15840"/>', x)
                x = re.sub(r"<w:pgMar [^>]*/>", '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
                           'w:header="720" w:footer="720" w:gutter="0"/>', x)
                data = x.encode()
            elif item.filename == "docProps/thumbnail.jpeg":
                continue
            zout.writestr(item, data)
    shutil.move(tmp, docx)


# ── main ───────────────────────────────────────────────────────────────────────

def fetch_manifest(dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    stamp = dest / "REF"
    if stamp.exists() and stamp.read_text().strip() == MANIFEST_REF and all((dest / n).exists() for n in MANIFEST_FILES):
        return
    for name, path in MANIFEST_FILES.items():
        with urllib.request.urlopen(f"{MANIFEST}/{MANIFEST_REF}/{path}", timeout=30) as r:
            (dest / name).write_bytes(r.read())
    stamp.write_text(MANIFEST_REF + "\n")
    print(f"Fetched the factory's reference.docx and factory-docx.lua at {MANIFEST_REF[:7]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("slug")
    ap.add_argument("--parts", action="store_true", help="Heading 1 = part, Heading 2 = chapter")
    ap.add_argument("--styles", action="store_true", help="real factory styles instead of [[markers]]")
    args = ap.parse_args()

    pdir = ROOT / "wip" / args.slug
    project = json.loads((pdir / "project.json").read_text())
    chapters, build = pdir / "archive" / "chapters", pdir / "build"
    fdir = build / "factory"
    fetch_manifest(fdir)
    media = fdir / "media"

    parts = {p["id"]: p["title"] for p in project.get("parts", [])}
    base = 3 if args.parts else 2           # level of the first sub-head inside a chapter
    chap = 2 if args.parts else 1
    blocks, current_part, warnings = [], None, []
    entries = [e for e in project["contents"] if not e.get("dropped")]
    for n, e in enumerate(entries, 1):
        src = e["source"]
        if src["kind"] == "local":
            path = pdir / src["path"]
        else:
            hits = sorted(chapters.glob(e["id"] + ".*"))
            if not hits:
                sys.exit(f"no synced draft for {e['id']}: run build-manuscript.py first")
            path = hits[0]
        print(f"\n{n:2}. {e['title']}  [{path.name}]")
        log = lambda msg: print("    " + msg)
        if path.suffix == ".pdf":
            body = pdf_blocks(path)
            log("⚠ converted from the PDF's text layer: check paragraphs, headings, notes and figures against the PDF")
            warnings.append(f"{e['title']}: converted from PDF")
        else:
            body = pandoc_json(path, media / e["id"])["blocks"]
        body = clean_chapter(e, body, base, not args.styles, log)

        if args.parts and e.get("part") and parts.get(e["part"]) and e["part"] != current_part:
            blocks.append({"t": "Header", "c": [1, ["", [], []], text_inlines(parts[e["part"]])]})
            current_part = e["part"]
        blocks.append({"t": "Header", "c": [chap, ["", [], []], text_inlines(e["title"])]})
        if e.get("authors"):
            blocks.append(styled("Subtitle", [para(text_inlines(authors_str(e["authors"])))]))
        blocks += body

    saved = shrink_images(blocks)
    if saved:
        print(f"\nImages: {saved / 1e6:.1f} MB saved (max {MAX_PX} px; heavy ones as JPEG)")
    doc = {"pandoc-api-version": [1, 23, 1], "meta": {}, "blocks": blocks}
    ver = subprocess.run(["pandoc", "--version"], capture_output=True, text=True).stdout.split()[1]
    probe = json.loads(subprocess.run(["pandoc", "-f", "markdown", "-t", "json"], input="x",
                                      capture_output=True, text=True).stdout)
    doc["pandoc-api-version"] = probe["pandoc-api-version"]
    out = build / f"{args.slug}-factory-{dt.date.today():%Y%m%d}.docx"
    subprocess.run(["pandoc", "-f", "json", "-o", str(out), "--lua-filter", str(fdir / "factory-docx.lua"),
                    "--reference-doc", str(fdir / "reference.docx"), f"--resource-path={media}"],
                   input=json.dumps(doc), text=True, check=True, cwd=media.parent)
    plainify(out)
    print(f"\nWrote {out.relative_to(ROOT)}  ({len(entries)} chapters, pandoc {ver}, "
          f"{'parts' if args.parts else 'no parts'}, {'styles' if args.styles else 'markers'})")
    for w in warnings:
        print("  ⚠ " + w)


if __name__ == "__main__":
    main()
