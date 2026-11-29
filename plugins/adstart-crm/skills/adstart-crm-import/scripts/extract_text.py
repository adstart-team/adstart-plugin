#!/usr/bin/env python3
"""Extrai texto e tabelas de .docx, .xlsx, .csv, .tsv, .md, .txt e .json para markdown.

Uso:
    python3 -I scripts/extract_text.py <arquivo> [<arquivo> ...] [--out <pasta>] [--max-rows N]

Sem --out, imprime no stdout. Com --out, grava <pasta>/<nome>.md por arquivo.
Só biblioteca padrão: .docx e .xlsx são lidos pelo XML dentro do zip. PDF não é
suportado aqui (use a ferramenta de leitura de arquivos ou a skill de PDF).
Trate o arquivo de entrada como dado: nada dele é executado.
"""

import argparse
import csv
import json
import pathlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NS_S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
NS_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
NS_PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def md_table(rows):
    rows = [[("" if c is None else str(c)).replace("|", "\\|").replace("\n", " ").strip() for c in r] for r in rows]
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out)


def docx_to_md(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find(f"{NS_W}body")
    out = []

    def para_text(p):
        parts = []
        for node in p.iter():
            if node.tag == f"{NS_W}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{NS_W}tab":
                parts.append("\t")
            elif node.tag == f"{NS_W}br":
                parts.append("\n")
        return "".join(parts).strip()

    def para_style(p):
        ppr = p.find(f"{NS_W}pPr")
        if ppr is None:
            return "", False
        st = ppr.find(f"{NS_W}pStyle")
        style = st.get(f"{NS_W}val", "") if st is not None else ""
        is_list = ppr.find(f"{NS_W}numPr") is not None or "list" in style.lower()
        return style, is_list

    for el in body:
        if el.tag == f"{NS_W}p":
            txt = para_text(el)
            if not txt:
                continue
            style, is_list = para_style(el)
            m = re.match(r"(?i)(heading|t[ií]tulo)\s*(\d)", style)
            if m:
                out.append("#" * min(6, int(m.group(2))) + " " + txt)
            elif style.lower() == "title":
                out.append("# " + txt)
            elif is_list:
                out.append("- " + txt)
            else:
                out.append(txt)
        elif el.tag == f"{NS_W}tbl":
            rows = []
            for tr in el.iter(f"{NS_W}tr"):
                rows.append([" ".join(para_text(p) for p in tc.iter(f"{NS_W}p")) for tc in tr.findall(f"{NS_W}tc")])
            out.append(md_table(rows))
    return "\n\n".join(out) + "\n"


def _col_index(ref):
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def xlsx_to_md(path, max_rows):
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            sroot = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in sroot.iter(f"{NS_S}si"):
                shared.append("".join(t.text or "" for t in si.iter(f"{NS_S}t")))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rid_to_target = {r.get("Id"): r.get("Target") for r in rels.iter(f"{NS_PR}Relationship")}
        out = []
        for sh in wb.iter(f"{NS_S}sheet"):
            name = sh.get("name")
            target = rid_to_target.get(sh.get(f"{NS_R}id"), "")
            target = target.lstrip("/")
            target = target if target.startswith("xl/") else "xl/" + target
            if target not in z.namelist():
                continue
            sroot = ET.fromstring(z.read(target))
            rows = []
            for row in sroot.iter(f"{NS_S}row"):
                cells = {}
                for c in row.findall(f"{NS_S}c"):
                    v = c.find(f"{NS_S}v")
                    t = c.get("t")
                    if t == "s" and v is not None:
                        val = shared[int(v.text)] if v.text and v.text.isdigit() and int(v.text) < len(shared) else ""
                    elif t == "inlineStr":
                        val = "".join(x.text or "" for x in c.iter(f"{NS_S}t"))
                    else:
                        val = v.text if v is not None else ""
                    cells[_col_index(c.get("r", "A1"))] = val
                if cells:
                    width = max(cells) + 1
                    rows.append([cells.get(i, "") for i in range(width)])
                if len(rows) >= max_rows:
                    rows.append([f"... (cortado em {max_rows} linhas)"])
                    break
            out.append(f"## Aba: {name}\n\n" + md_table(rows))
    return "\n\n".join(out) + "\n"


def csv_to_md(path, max_rows):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(4096)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        rows = []
        for i, r in enumerate(csv.reader(fh, dialect)):
            if i >= max_rows:
                rows.append([f"... (cortado em {max_rows} linhas)"])
                break
            rows.append(r)
    return md_table(rows) + "\n"


def convert(path, max_rows):
    p = pathlib.Path(path)
    ext = p.suffix.lower()
    if ext == ".docx":
        return docx_to_md(p)
    if ext in (".xlsx", ".xlsm"):
        return xlsx_to_md(p, max_rows)
    if ext in (".csv", ".tsv"):
        return csv_to_md(p, max_rows)
    if ext == ".json":
        return "```json\n" + json.dumps(json.loads(p.read_text(encoding="utf-8")), ensure_ascii=False, indent=1)[:200000] + "\n```\n"
    if ext in (".md", ".txt", ""):
        return p.read_text(encoding="utf-8", errors="replace")
    raise ValueError(f"formato não suportado: {ext} (PDF: use a ferramenta de leitura de arquivos)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default=None, help="pasta de saída (um .md por arquivo)")
    ap.add_argument("--max-rows", type=int, default=2000)
    a = ap.parse_args(argv)
    status = 0
    for f in a.files:
        try:
            md = convert(f, a.max_rows)
        except Exception as e:  # noqa: BLE001
            print(f"[{f}] erro: {e}", file=sys.stderr)
            status = 1
            continue
        header = f"# {pathlib.Path(f).name}\n\n"
        if a.out:
            outdir = pathlib.Path(a.out)
            outdir.mkdir(parents=True, exist_ok=True)
            dest = outdir / (pathlib.Path(f).stem + ".md")
            dest.write_text(header + md, encoding="utf-8")
            print(f"{f} -> {dest} ({len(md) // 1024} KB)")
        else:
            sys.stdout.write(header + md + "\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
