#!/usr/bin/env python3
"""Gera `plano-<slug>.html`, a página co-branded (loja + Adstart) do plano de CRM.

Uso (da pasta de trabalho da loja):
    python3 <pasta-da-skill>/scripts/render_plano.py --slug casa-verde [--json plano-casa-verde.json] \
        [--kit adstart-brand-kit-casa-verde.md] [--out plano-casa-verde.html]

Fonte dos dados: `plano-<slug>.json` (esquema em references/plano-json.md), escrito pelo orquestrador a partir
dos .md. Sem JSON, o script monta uma versão mínima: resumo do dossiê como "ponto de partida" e cada .md
(estratégia, calendário, ofertas, audiências) como seção extra convertida de markdown.
O kit de marca dá logo, cores e fonte; sem kit, paleta da Adstart e aviso. Só biblioteca padrão.
"""

import argparse
import datetime as dt
import html
import json
import os
import pathlib
import re
import base64
import urllib.request
import sys

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
ADSTART = {"primaria": "#1C45D6", "texto": "#141414", "fonte": '"Manrope", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'}
LABELS = {"estrategia": ("Estratégia", "Estratégia do período"), "calendario": ("Calendário", "Calendário de campanhas"),
          "ofertas": ("Ofertas", "Política de oferta"), "audiencias": ("Audiências", "Audiências e tamanhos reais"),
          "cdp": ("Dados", "Dados do nicho (CDP)"), "importacao": ("Importação", "O que foi importado")}


# ---------- markdown mínimo → html

def inline(md):
    s = html.escape(md, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s


def table_html(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c or "---") for c in r)]
    if not cells:
        return ""
    head, body = cells[0], cells[1:]
    out = ["<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"]
    for r in body:
        r = r + [""] * (len(head) - len(r))
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r[:len(head)]) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def md_to_html(md):
    lines = md.splitlines()
    out, i, n = [], 0, len(lines)
    para, in_code, code, lists = [], False, [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>"); para.clear()

    def close(to=-1):
        while lists and lists[-1][1] > to:
            out.append(f"</{lists.pop()[0]}>")

    while i < n:
        line = lines[i]
        if line.strip().startswith("```"):
            flush(); close()
            if in_code:
                out.append("<pre>" + html.escape("\n".join(code)) + "</pre>"); code, in_code = [], False
            else:
                in_code = True
            i += 1; continue
        if in_code:
            code.append(line); i += 1; continue
        if not line.strip():
            flush(); close(); i += 1; continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            flush(); close()
            lv = len(m.group(1))
            if lv > 1:
                out.append(f"<h{min(6, lv + 1)}>{inline(m.group(2).strip())}</h{min(6, lv + 1)}>")
            i += 1; continue
        if line.strip().startswith("|"):
            flush(); close(); rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i]); i += 1
            out.append(table_html(rows)); continue
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", line):
            flush(); close(); out.append("<hr>"); i += 1; continue
        m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
        if m:
            flush(); ind = len(m.group(1)); kind = "ol" if m.group(2)[0].isdigit() else "ul"
            close(ind)
            if not lists or lists[-1][1] < ind or lists[-1][0] != kind:
                if lists and lists[-1][1] == ind:
                    out.append(f"</{lists.pop()[0]}>")
                out.append(f"<{kind}>"); lists.append((kind, ind))
            out.append(f"<li>{inline(m.group(3))}</li>"); i += 1; continue
        if line.startswith(">"):
            flush(); close(); q = []
            while i < n and lines[i].startswith(">"):
                q.append(lines[i].lstrip("> ").rstrip()); i += 1
            out.append("<blockquote>" + inline(" ".join(q)) + "</blockquote>"); continue
        para.append(line.strip()); i += 1
    flush(); close()
    return "\n".join(out)


# ---------- kit de marca e cores

def read_kit(path):
    kit = {}
    if not path or not os.path.exists(path):
        return kit
    t = open(path, encoding="utf-8").read()
    m = re.search(r"\*\*Loja\*\*:\s*([^·\n]+)", t)
    if m:
        kit["nome"] = m.group(1).strip()
    m = re.search(r"\*\*Loja\*\*:[^\n]*?(https?://\S+)", t)
    if m:
        kit["site"] = m.group(1).rstrip("·).,;")
    m = re.search(r"\*\*Logo[^\n]*?\*\*:\s*(https?://\S+|\S+\.(?:png|jpe?g|webp|gif|svg)\b\S*)", t, re.I)
    if m:
        kit["logo"] = m.group(1).rstrip("·).,;")
    cores = {}
    for papel, hexa in re.findall(r"\|\s*([^|\n]+?)\s*\|\s*`?(#[0-9a-fA-F]{3,6})`?", t):
        cores[papel.strip().lower()] = hexa
    kit["cores"] = cores
    for key, labels in (("cor_primaria", ("primária", "primaria")), ("cor_texto", ("texto",)), ("cor_secundaria", ("secundária", "secundaria", "apoio", "destaque"))):
        for lab in labels:
            if lab in cores:
                kit[key] = cores[lab]; break
    m = re.search(r"\*\*Pilha no email\*\*[^`\n]*`([^`]+)`", t)
    if m:
        kit["fonte"] = m.group(1)
    return kit


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(h):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = hex_rgb(h)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def text_over(h, dark="#141414"):
    """Branco ou o texto escuro da loja, o que contrastar mais com a cor."""
    return "#FFFFFF" if contrast(h, "#FFFFFF") >= contrast(h, dark) else dark


def ink_for(accent, texto):
    """Cor para texto em destaque sobre fundo branco: a primária só se for legível (≥ 4,5:1); senão o texto da loja."""
    return accent if contrast(accent, "#FFFFFF") >= 4.5 else texto


def soft_of(h):
    r, g, b = hex_rgb(h)
    return "#%02X%02X%02X" % tuple(int(c + (255 - c) * 0.9) for c in (r, g, b))


# ---------- dados

def resumo_dossie(path):
    if not path or not os.path.exists(path):
        return ""
    md = open(path, encoding="utf-8").read()
    m = re.search(r"##\s*1\.\s*Resumo executivo[^\n]*\n(.*?)(?=\n##\s|\Z)", md, re.S)
    return m.group(1).strip() if m else ""


def fallback_data(slug, loja):
    d = {"loja": {"nome": loja}, "plano": {"etiqueta": "Adstart · Plano de CRM", "titulo": f"Plano de CRM da {loja}",
         "titulo_dim": "Versão gerada dos arquivos, sem refino.", "ano": dt.date.today().year}, "extras": []}
    res = resumo_dossie(f"dossie-{slug}.md")
    if res:
        d["extras"].append({"titulo": "Ponto de partida", "nav": "Diagnóstico", "etiqueta": "Resumo do raio-x", "html": md_to_html(res)})
    for key in ("estrategia", "calendario", "ofertas", "audiencias", "cdp"):
        f = f"{key}-{slug}.md"
        if os.path.exists(f):
            nav, titulo = LABELS[key]
            d["extras"].append({"titulo": titulo, "nav": nav, "md": f})
    return d


UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def _get(url, timeout=15):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()


def embed_fonts(families):
    """Baixa do Google Fonts os woff2 (subconjunto latin) e devolve CSS com data: URIs, para a página
    abrir com a fonte certa mesmo offline ou num visualizador que bloqueia recursos externos. None se falhar."""
    url = "https://fonts.googleapis.com/css2?" + "&".join("family=" + f for f in families) + "&display=swap"
    try:
        css = _get(url).decode("utf-8")
    except Exception:
        return None
    blocks = [b for sub, b in re.findall(r"/\* (\w[\w-]*) \*/\s*(@font-face\s*\{[^}]*\})", css) if sub == "latin"]
    if not blocks:
        blocks = re.findall(r"@font-face\s*\{[^}]*\}", css)
    out = []
    for b in blocks:
        m = re.search(r"url\((https://[^)]+)\)", b)
        if not m:
            continue
        try:
            data = _get(m.group(1))
        except Exception:
            return None
        out.append(b.replace(m.group(1), "data:font/woff2;base64," + base64.b64encode(data).decode("ascii")))
    return "\n".join(out) if out else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--json", default=None)
    ap.add_argument("--kit", default=None)
    ap.add_argument("--loja", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--sem-fontes", action="store_true", help="não embute as fontes (mantém o link do Google Fonts)")
    a = ap.parse_args(argv)
    slug = a.slug
    kit = read_kit(a.kit or f"adstart-brand-kit-{slug}.md")
    jpath = a.json or (f"plano-{slug}.json" if os.path.exists(f"plano-{slug}.json") else None)
    avisos = []
    if jpath:
        d = json.load(open(jpath, encoding="utf-8"))
    else:
        d = fallback_data(slug, a.loja or kit.get("nome") or slug.replace("-", " ").title())
        avisos.append(f"sem plano-{slug}.json: página mínima a partir dos .md (ver references/plano-json.md)")
    loja = d.setdefault("loja", {})
    for k in ("nome", "site", "logo", "cor_primaria", "cor_texto", "cor_secundaria", "fonte"):
        if not loja.get(k) and kit.get(k):
            loja[k] = kit[k]
    loja["nome"] = a.loja or loja.get("nome") or slug.replace("-", " ").title()
    if not loja.get("cor_primaria"):
        avisos.append("sem cor primária no kit: paleta da Adstart"); loja["cor_primaria"] = ADSTART["primaria"]
    if not loja.get("logo"):
        avisos.append("sem logo da loja no kit: só o nome no cabeçalho")
    primaria = loja["cor_primaria"]
    texto = loja.get("cor_texto") or ADSTART["texto"]
    ink = ink_for(primaria, texto)
    sec = loja.get("cor_secundaria") or texto
    if contrast(sec, "#FFFFFF") < 3:
        sec = texto
    fonte = loja.get("fonte") or ADSTART["fonte"]
    fonte_google = re.split(r"[,]", fonte)[0].strip().strip('"\'').replace(" ", "+") or "Manrope"
    for e in d.get("envios", []):
        if e.get("preview_html"):
            e["preview_html"] = re.sub(r"<script\b.*?</script>", "", e["preview_html"], flags=re.S | re.I)
    for x in d.get("extras", []):
        if x.get("md") and not x.get("html"):
            if os.path.exists(x["md"]):
                x["html"] = md_to_html(open(x["md"], encoding="utf-8").read())
            else:
                avisos.append(f"extra não encontrado: {x['md']}"); x["html"] = ""
    if avisos:
        d.setdefault("plano", {}).setdefault("destaques", []).insert(0, "atenção: " + "; ".join(avisos))

    adstart_logo = re.sub(r"<\?xml[^>]*\?>\s*", "", (ASSETS / "adstart-logo.svg").read_text(encoding="utf-8")).strip()
    logo_html = f'<img src="{html.escape(loja["logo"])}" alt="">' if loja.get("logo") else ""
    titulo = (d.get("plano") or {}).get("titulo") or f"Plano de CRM · {loja['nome']}"
    sub = (d.get("plano") or {}).get("brand_sub") or "Plano de CRM"
    dados = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    page = ((ASSETS / "plano-template.html").read_text(encoding="utf-8")
            .replace("{{TITULO}}", html.escape(f"{titulo} · {loja['nome']}"))
            .replace("{{LOJA_NOME}}", html.escape(loja["nome"])).replace("{{LOJA_LOGO_HTML}}", logo_html)
            .replace("{{BRAND_SUB}}", html.escape(sub)).replace("{{ADSTART_LOGO}}", adstart_logo)
            .replace("{{COR_PRIMARIA}}", primaria).replace("{{COR_SOBRE_PRIMARIA}}", text_over(primaria, texto))
            .replace("{{COR_SUAVE}}", soft_of(primaria)).replace("{{COR_TEXTO}}", texto).replace("{{COR_INK}}", ink).replace("{{COR_SECUNDARIA}}", sec)
            .replace("{{FONTE}}", fonte).replace("{{FONTE_GOOGLE}}", fonte_google)
            .replace("{{DADOS_JSON}}", dados))
    nota_fontes = ""
    if not a.sem_fontes:
        css = embed_fonts([fonte_google + ":wght@400;500;600;700;800"])
        if css:
            page, n = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]*">',
                              lambda m: "<style id=\"fontes\">\n" + css + "\n</style>", page, count=1)
            nota_fontes = f" · fontes embutidas ({len(css) // 1024} KB)" if n else ""
        else:
            avisos.append(f"fonte {fonte_google.replace('+', ' ')} não embutida (sem rede ou não está no Google Fonts); a página depende do link")
    out = a.out or f"plano-{slug}.html"
    pathlib.Path(out).write_text(page, encoding="utf-8")
    print(f"{out} · {len(page) // 1024} KB{nota_fontes}" + (" · " + "; ".join(avisos) if avisos else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
