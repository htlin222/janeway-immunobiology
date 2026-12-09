"""Build a source ledger and proposed release order from the supplied 10th-edition PDF."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

TOC_FIRST, TOC_LAST = 23, 46
CHAPTER_START = (48,139,232,375,492,569,672,766,865,997,1111,1220,1360,1518,1593,1707)
APPENDIX_START = 1817
GLOSSARY_START = 1971
GLOSSARY_END = 2097
HEADING = re.compile(r"^[ \t]*((?:[1-9]|1[0-6]|A)-[1-9]\d*)[ \t]*(?=[A-ZΑ-Ωα-ω])(.+)$", re.M)
FIGURE = re.compile(r"^\s*Fig(?:ure)?\.?\s+((?:\d{1,2}|A)\.\d+[a-z]?)\b", re.M)
BLOCK_BREAK = re.compile(r"\n[ \t]*\n")

def normalize(text):
    return " ".join(re.sub(r"-\s*\n\s*", "-", text).split())

def parse_toc(pages):
    toc = "\n".join(pages[TOC_FIRST-1:TOC_LAST])
    entries = re.split(r"(?m)^[ \t]*\d+\.[ \t]+(?=[A-Z]|\d+-\d+)", toc)
    chapters = {}
    sections = {}
    for entry in entries:
        text = normalize(entry)
        chapter = re.match(r"Chapter (\d+)\s+(.+?)\s+(\d+)(?:\s|$)",text)
        section = re.match(r"((?:\d+|A)-\d+)\s+(.+?)[ \t]*(A-\d+|\d+)(?:\s|$)",text)
        if chapter:
            number, title, print_page = chapter.groups()
            chapters[int(number)] = (title.rstrip("."), print_page)
        elif section:
            number = section[1]
            match = re.match(r"((?:\d+|A)-\d+)\s+(.+?)[ \t]*(A-\d+|\d+)\s*$",text)
            if not match:
                # The last item on a contents page may be followed by a part title.
                match = re.match(r"((?:\d+|A)-\d+)\s+(.+?)[ \t]*(A-\d+|\d+)(?=\s+PART\s+)",text)
            if match:
                _, title, print_page = match.groups()
                sections[number] = (title.rstrip("."), print_page)
    if len(chapters) != 16 or len(sections) < 350:
        raise ValueError(f"Unexpected contents: {len(chapters)} chapters, {len(sections)} sections")
    for group in [str(n) for n in chapters] + ["A"]:
        numbers = [int(key.split("-")[1]) for key in sections if key.startswith(group+"-")]
        if numbers != list(range(1, max(numbers)+1)):
            raise ValueError(f"Nonconsecutive sections for {group}: {numbers}")
    return chapters, sections

def source_blocks(page_number, text, start, stop, anchor):
    units = []
    breaks = [(m.start(),m.end()) for m in BLOCK_BREAK.finditer(text,start,stop)]
    cursor = start
    for end,next_start in [*breaks,(stop,stop)]:
        block = text[cursor:end]
        offset = cursor + len(block) - len(block.lstrip())
        cursor = next_start
        value = normalize(block)
        if not value:
            continue
        line = text.count("\n", 0, offset)+1
        figure = FIGURE.match(block)
        kind = "figure-caption" if figure else "text-block"
        record = {
            "id": f"P{page_number:04}L{line:03}",
            "page": page_number,
            "line": line,
            "kind": kind,
            "anchor": anchor,
            "words": len(value.split()),
            "sha256_12": hashlib.sha256(value.encode()).hexdigest()[:12],
        }
        if figure:
            record["figure"] = figure[1]
        units.append(record)
    if not units and not text.strip() and start == 0:
        units.append({"id":f"P{page_number:04}VIS","page":page_number,"line":None,
                      "kind":"image-or-blank-page","anchor":anchor,"words":0})
    return units

def matches(pages):
    result = {}
    for page, text in enumerate(pages,1):
        if page <= TOC_LAST or page >= 1921:
            continue
        for m in HEADING.finditer(text):
            result.setdefault(m[1],[]).append((page,m.start()))
    return result

def ledger(pages, known):
    found = matches(pages)
    anchors = []
    for i, start in enumerate(CHAPTER_START,1):
        limit = CHAPTER_START[i] if i < 16 else APPENDIX_START
        anchors.append((start,0,f"{i}-intro"))
        if i == 1:
            anchors.append((54,0,"1-origins"))
        summary = next(page for page in range(start,limit)
                       if pages[page-1].lstrip().startswith(f"Summary to Chapter {i}."))
        for key in (x for x in known if x.startswith(f"{i}-")):
            hits = [(p,j) for p,j in found.get(key,[]) if start <= p < summary]
            if not hits:
                raise ValueError(f"Missing heading {key} inside PDF {start}–{summary-1}")
            anchors.append((*hits[0],key))
        anchors.append((summary,0,f"{i}-review"))
        for page in range(summary,limit):
            text = pages[page-1]
            match = re.search(r"(?im)^[ \t]*(?:(?:General|Section) )?References\.?[ \t]*$",text)
            if match:
                anchors.append((page,match.start(),f"{i}-references"))
                break
    anchors.append((APPENDIX_START,0,"A-intro"))
    for key in (x for x in known if x.startswith("A-")):
        hits = [(p,j) for p,j in found.get(key,[]) if APPENDIX_START <= p < 1921]
        if not hits:
            raise ValueError(f"Missing Appendix I heading {key}")
        anchors.append((*hits[0],key))
    anchors.extend([(1921,0,"Appendix-II"),(1960,0,"Appendix-III"),(1967,0,"Appendix-IV"),
                    (GLOSSARY_START,0,"end")])
    anchors.sort()
    blocks = []
    for (p,a,key),(last,b,_) in zip(anchors,anchors[1:]):
        for page in range(p,last+1):
            text = pages[page-1]
            start = a if page == p else 0
            stop = b if page == last else len(text)
            blocks.extend(source_blocks(page,text,start,stop,key))
    if len({x["id"] for x in blocks}) != len(blocks):
        raise ValueError("Duplicate text-block locator")
    return blocks, anchors

def slice_section(units):
    # Keep page slices together and give dense passages additional Shorts.
    package = []
    weight = 0
    charts = 0
    for unit in units:
        if package and unit["page"] != package[-1]["page"] and (weight >= 730 or charts >= 3):
            yield package
            package, weight, charts = [], 0, 0
        package.append(unit)
        weight += unit["words"]
        charts += unit["kind"] == "figure-caption"
    if package:
        yield package

def make_plan(chapters, titles, anchors, blocks, authored):
    plan = []
    for _,_,key in anchors:
        units = [unit for unit in blocks if unit["anchor"] == key]
        if not units or key.endswith("-references"):
            continue
        chapter = key.split("-")[0]
        print_page = titles[key][1] if key in titles else None
        ready = sorted((e for e in authored if e["anchor"] == key),key=lambda x:x["id"])
        for spec in ready:
            subset = [u for u in units if spec["pdf_pages"][0] <= u["page"] <= spec["pdf_pages"][-1]]
            if spec["id"] != f"{len(plan)+1:03}" or not subset:
                raise ValueError(f"Unexpected reel order or missing source pages: {spec['id']}")
            plan.append({"id":spec["id"],"anchor":key,"group":chapter,"title":spec["title"],
                         "pdf_pages":spec["pdf_pages"],"print_start":print_page,
                         "figures":sorted({u["figure"] for u in subset if "figure" in u}),
                         "source_blocks":[u["id"] for u in subset],"status":"scripted",
                         "coverage":"provisional, claims require verification"})
        remaining = [u for u in units if not any(spec["pdf_pages"][0] <= u["page"] <= spec["pdf_pages"][-1]
                                                 for spec in ready)]
        if not remaining:
            continue
        if key in ("1-intro","1-origins"):
            if key == "1-origins":
                pages = {55,56,57,58}
                subsets = [("Meet the immune cells in the lineage tree",
                            [u for u in units if u["page"] in pages])]
            else:
                continue
        else:
            if key in titles:
                title = titles[key][0]
            elif key.startswith("Appendix"):
                title = {"Appendix-II":"CD antigens","Appendix-III":"Cytokines and their receptors",
                         "Appendix-IV":"Chemokines and their receptors"}[key]
            elif key == "A-intro":
                title = "The immunologist’s toolbox"
            elif key.endswith("-intro"):
                title = chapters[int(chapter)][0]
                print_page = chapters[int(chapter)][1]
            else:
                title = f"Chapter {chapter} synthesis and retrieval practice"
            subsets = [(title,section) for section in slice_section(remaining)]
        for index,(title,subset) in enumerate(subsets,1):
            if len(subsets)>1:
                title += f" ({index}/{len(subsets)})"
            plan.append({"id":f"{len(plan)+1:03}","anchor":key,"group":chapter,"title":title,
                         "pdf_pages":[subset[0]["page"],subset[-1]["page"]],
                         "print_start":print_page,
                         "figures":sorted({u["figure"] for u in subset if "figure" in u}),
                         "source_blocks":[u["id"] for u in subset],"status":"planned",
                         "coverage":"source assigned; script pending"})
    covered = {item for reel in plan for item in reel["source_blocks"]}
    required = {u["id"] for u in blocks if not u["anchor"].endswith("-references")}
    if required - covered:
        raise ValueError(f"Teaching blocks have no proposed reel: {sorted(required-covered)[:20]}")
    return plan

def glossary_crossrefs(pages, plan):
    lookup = {}
    for row in plan:
        chapter = row["group"]
        if chapter.isdigit():
            if chapter not in lookup:
                lookup[chapter] = [row["id"],row["id"]]
            else:
                lookup[chapter][1] = row["id"]
    records=[]
    for number in range(GLOSSARY_START,GLOSSARY_END+1):
        text = pages[number-1]
        numbers = set()
        for refs in re.findall(r"\(Chapters?\s+([\d,\s]+)\)",text):
            numbers.update(re.findall(r"\d+",refs))
        records.append({"pdf_page":number,"chapters_and_reel_ranges":
                        {chapter:lookup[chapter] for chapter in sorted(numbers,key=int) if chapter in lookup}})
    return records

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    parser.add_argument("--out",type=Path,default=Path("curriculum"))
    args = parser.parse_args()
    text = subprocess.check_output(["pdftotext","-layout",str(args.pdf),"-"],text=True)
    pages = text.split("\f")
    chapters,titles = parse_toc(pages)
    blocks,anchors = ledger(pages,titles)
    authored = [json.loads(p.read_text()) for p in Path("jobs/janeway-opening/reels").glob("*.json")]
    plan = make_plan(chapters,titles,anchors,blocks,authored)
    args.out.mkdir(exist_ok=True,parents=True)
    glossary = glossary_crossrefs(pages,plan)
    for filename,rows in [("episode-map.json",plan),("source-ledger.json",blocks),
                          ("glossary-crossrefs.json",glossary)]:
        (args.out/filename).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
    counts = Counter(row["group"] for row in plan)
    teaching = sum(not unit["anchor"].endswith("-references") for unit in blocks)
    print(f"{len(titles)} numbered sections; {teaching} teaching locators; {len(plan)} reels")
    print(dict(counts))
    lines = ["# Episode map","","Planned episodes use working titles from the source outline. "
             "A source assignment records where the material belongs. It does not establish that a script explains it.","",
             "PDF page numbers are the physical positions in the supplied ebook.","",
             "| Reel | Source anchor | Working title | PDF pages | Figures | Status |",
             "| --- | --- | --- | --- | --- | --- |"]
    for reel in plan:
        title = reel["title"].replace("|","\\|")
        pages_ref = "–".join(dict.fromkeys(str(x) for x in reel["pdf_pages"]))
        figures = ", ".join(reel["figures"]) or "—"
        lines.append(f"| {reel['id']} | {reel['anchor']} | {title} | {pages_ref} | {figures} | {reel['status']} |")
    (args.out/"episode-map.md").write_text("\n".join(lines)+"\n")

if __name__ == "__main__":
    main()
