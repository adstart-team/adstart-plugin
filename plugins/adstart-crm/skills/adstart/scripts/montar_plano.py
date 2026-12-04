#!/usr/bin/env python3
"""Monta `plano-<loja>.html`, o plano de CRM interativo, a partir de um JSON.

Uso (no sandbox de código do Claude ou do ChatGPT, ou em qualquer máquina com Python 3.8+):
    python3 <pasta-da-skill>/scripts/montar_plano.py plano.json -o plano-<loja>.html
    python3 <pasta-da-skill>/scripts/montar_plano.py --exemplo -o plano-exemplo.html

O template (`assets/plano.html`) monta a página no navegador a partir do JSON embutido: este script só
confere o JSON (esquema em references/plano-html.md), avisa o que está errado e troca o marcador do JSON.
Só biblioteca padrão e nenhum acesso à rede: funciona em sandbox sem internet.
"""

import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "plano.html"
EXEMPLO = HERE.parent / "assets" / "plano-exemplo.json"
MARCADOR = "__PLANO_JSON__"
CANAIS = {"email", "whatsapp", "sms", "push"}
TIPOS_NO = {"inicio", "segmento", "canal", "espera", "decisao", "tag", "fim"}
HEX = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
DATA = re.compile(r"^\d{1,2}/\d{1,2}(/\d{2,4})?$")
SCRIPT = re.compile(r"<script\b.*?</script>", re.S | re.I)


def conferir_documento(doc, onde, erros):
    """Mesmas regras que o backend da Adstart aplica ao EmailEditorDocument (email.md, seção 6.2)."""
    if not isinstance(doc, dict) or not isinstance(doc.get("root"), dict):
        erros.append(f"{onde}: documento sem 'root'")
        return
    filhos = ((doc["root"].get("data") or {}).get("childrenIds")) or []
    if not filhos:
        erros.append(f"{onde}: root.data.childrenIds vazio")
    pais = {}

    def visitar(ids, pai):
        for i in ids:
            if i not in doc:
                erros.append(f"{onde}: o bloco '{i}' é citado em {pai} mas não existe")
                continue
            if i in pais:
                erros.append(f"{onde}: o bloco '{i}' tem dois pais ({pais[i]} e {pai}); duplique com outro id")
                continue
            pais[i] = pai
            b = doc[i]
            props = ((b.get("data") or {}).get("props")) or {}
            if b.get("type") == "ColumnsContainer":
                cols = props.get("columns") or []
                if len(cols) != 4 or len(props.get("fixedWidths") or []) != 4:
                    erros.append(f"{onde}: '{i}' (ColumnsContainer) precisa de 'columns' e 'fixedWidths' com 4 itens")
                for c in cols:
                    visitar((c or {}).get("childrenIds") or [], i)
            if b.get("type") == "Products":
                ids_ = props.get("selectedProductIds") or []
                prods = [p.get("itemId") for p in (props.get("selectedProducts") or [])]
                if ids_ != prods:
                    erros.append(f"{onde}: '{i}' selectedProductIds diferente (ou fora de ordem) dos itemId de selectedProducts")

    visitar(filhos, "root")
    orfaos = [k for k in doc if k != "root" and k not in pais]
    if orfaos:
        erros.append(f"{onde}: blocos órfãos (não citados em nenhum childrenIds), remova: {', '.join(orfaos[:6])}")


def conferir_nos(nos, onde, ids_msg, avisos):
    for n in nos or []:
        if n.get("tipo", "canal") not in TIPOS_NO:
            avisos.append(f"{onde}: tipo de nó '{n.get('tipo')}' desconhecido (use {', '.join(sorted(TIPOS_NO))})")
        if n.get("msg") and n["msg"] not in ids_msg:
            avisos.append(f"{onde}: o nó '{n.get('t')}' aponta para a mensagem '{n['msg']}', que não existe")
        for ramo in ("sim", "nao"):
            if n.get(ramo):
                conferir_nos(n[ramo], onde, ids_msg, avisos)


def conferir_mensagem(m, onde, erros, avisos, datada):
    canal = str(m.get("canal") or "email").lower()
    if canal not in CANAIS:
        erros.append(f"{onde}: canal '{canal}' (use email, whatsapp, sms ou push)")
    if datada and not DATA.match(str(m.get("data") or "")):
        erros.append(f"{onde}: 'data' precisa ser dd/mm ou dd/mm/aaaa (veio {m.get('data')!r})")
    if canal == "email":
        if m.get("preview_html"):
            limpo = SCRIPT.sub("", m["preview_html"])
            if limpo != m["preview_html"]:
                avisos.append(f"{onde}: <script> removido do preview_html")
                m["preview_html"] = limpo
        elif m.get("documento"):
            conferir_documento(m["documento"], onde, erros)
        elif not (m.get("corpo_html") or m.get("banner")):
            avisos.append(f"{onde}: email sem documento, preview_html nem corpo_html: a prévia sai vazia")
        if not (m.get("assuntos") or m.get("assunto")):
            avisos.append(f"{onde}: email sem assunto")
    elif canal == "whatsapp":
        w = m.get("whatsapp") or {}
        if not (w.get("corpo") or m.get("corpo")):
            erros.append(f"{onde}: WhatsApp sem corpo")
        if len(w.get("botoes") or []) > 10:
            avisos.append(f"{onde}: mais de 10 botões no WhatsApp")
    elif canal == "sms":
        n = len(str(m.get("corpo") or ""))
        if not n:
            erros.append(f"{onde}: SMS sem corpo")
        elif n > 160:
            avisos.append(f"{onde}: SMS com {n} caracteres (acima de 160 vira mais de uma mensagem)")
    elif canal == "push":
        p = m.get("push") or {}
        if not (p.get("titulo") or m.get("titulo")):
            avisos.append(f"{onde}: push sem título")


# ---------- rascunho -> EmailEditorDocument no modelo da loja ----------

def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(h):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(h)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def _contraste(a, b):
    x, y = _lum(a), _lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def _sobre(cor, escuro):
    return "#FFFFFF" if _contraste(cor, "#FFFFFF") >= _contraste(cor, escuro) else escuro


def _pad(t, r, b, l):
    return {"top": t, "right": r, "bottom": b, "left": l}


def _limpar_corpo(html_):
    """Tira saudação e assinatura da carta e devolve (texto curto, itens de lista)."""
    itens = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<li[^>]*>(.*?)</li>", html_ or "", re.S)]
    paras = [p.strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", html_ or "", re.S)]
    saud = re.compile(r"^(ol[aá]|oi|oie|bom dia|boa tarde|ei)\b", re.I)
    assin = re.compile(r"^(bom trabalho|abra[cç]o|equipe|at[eé] logo|obrigad|um abra)", re.I)
    bons = []
    for p in paras:
        limpo = re.sub(r"<(?!/?(b|strong|i|em)\b)[^>]+>", " ", p).strip()
        texto_puro = re.sub(r"<[^>]+>", "", limpo).strip()
        if not texto_puro or (saud.match(texto_puro) and len(texto_puro) < 40) or assin.match(texto_puro):
            continue
        bons.append(re.sub(r"\s+", " ", limpo))
    return " ".join(bons[:2]), itens


def _modelo_vitrine(m):
    alvo = " ".join(str(m.get(k) or "") for k in ("tema", "titulo", "nome", "ideia")).lower()
    for chaves, modelo in ((("carrinho",), "abandonedCart"), (("naveg", "viu e n", "visitou"), "recentlyViewed"),
                           (("pós", "pos-compra", "pós-compra", "recompra", "2ª", "segunda compra", "reposi"), "similarToRecentlyViewed"),
                           (("oferta", "black", "promo", "liquida", "cupom", "queima"), "offers")):
        if any(c in alvo for c in chaves):
            return modelo
    return "topSelling"


def documento_do_rascunho(m, loja):
    """Monta um EmailEditorDocument válido, com a cara de email de e-commerce da loja, a partir dos campos
    do rascunho (titulo, texto ou corpo_html, banner ou hero, cupom, botao, produtos) e do modelo em loja.email."""
    me = loja.get("email") or {}
    prim = loja.get("cor_primaria") or "#1C45D6"
    txt = loja.get("cor_texto") or "#111111"
    escura = me.get("cor_escura") or (txt if _contraste(txt, "#FFFFFF") >= 7 else "#111111")
    fonte = loja.get("fonte") or "Helvetica, Arial, sans-serif"
    sobre_prim = _sobre(prim, txt)
    destaque_escuro = prim if _contraste(prim, escura) >= 3 else "#FFFFFF"
    estilo_btn = me.get("botao") or "rounded"
    doc, ordem = {}, []

    def add(i, tipo, props, style):
        style = dict(style)
        style.setdefault("fontFamily", fonte)
        doc[i] = {"type": tipo, "data": {"props": props, "style": style}}
        ordem.append(i)
        return i

    def texto(i, t, size, cor, pad, bg=None, weight=None, html_=False, lh=1.5):
        st = {"textAlign": "center", "fontSize": size, "lineHeight": lh, "color": cor, "padding": pad}
        if bg:
            st["backgroundColor"] = bg
        if weight:
            st["fontWeight"] = weight
        props = {"text": t}
        if html_:
            props["isHtml"] = True
        return add(i, "Text", props, st)

    link = m.get("link") or loja.get("site") or "https://"
    if me.get("beneficios"):
        texto("topbar", me["beneficios"], 11, "#FFFFFF", _pad(9, 32, 9, 32), escura, 600)
    if loja.get("logo"):
        add("logo", "Image", {"url": loja["logo"], "alt": loja.get("nome", ""), "linkUrl": loja.get("site") or link,
                              "width": int(me.get("logo_largura") or 160)}, {"textAlign": "center", "padding": _pad(22, 24, 12, 24)})
    else:
        add("logo", "Heading", {"text": loja.get("nome", ""), "level": "h2"},
            {"textAlign": "center", "fontSize": 26, "fontWeight": 800, "color": txt, "padding": _pad(22, 24, 12, 24)})
    if me.get("menu"):
        add("nav", "Menu", {"items": me["menu"][:5]}, {"textAlign": "center", "color": txt, "fontSize": 13, "padding": _pad(0, 24, 14, 24)})

    banner = m.get("banner") or {}
    assunto = ((m.get("assuntos") or [{}])[0] or {}).get("t") or m.get("assunto") or ""
    titulo = m.get("titulo_email") or banner.get("titulo") or assunto
    eyebrow = m.get("eyebrow") or banner.get("rotulo")
    hero = m.get("hero") or m.get("img")
    if hero:
        add("hero", "Image", {"url": hero, "alt": titulo, "linkUrl": link, "width": 600}, {"textAlign": "center", "padding": _pad(0, 0, 0, 0)})
        if eyebrow:
            texto("eyebrow", eyebrow.upper(), 12, txt, _pad(24, 32, 0, 32), None, 700)
        add("title", "Heading", {"text": titulo, "level": "h1"},
            {"textAlign": "center", "fontSize": 28, "fontWeight": 800, "color": "#111111", "padding": _pad(8, 24, 6, 24)})
    else:
        if eyebrow:
            texto("eyebrow", eyebrow.upper(), 12, sobre_prim, _pad(36, 32, 4, 32), prim, 700)
        add("title", "Heading", {"text": titulo, "level": "h1"},
            {"textAlign": "center", "fontSize": 32, "fontWeight": 800, "color": sobre_prim, "backgroundColor": prim,
             "padding": _pad(4 if eyebrow else 36, 32, 36, 32)})

    corpo = m.get("texto")
    itens = m.get("itens") or []
    if not corpo and m.get("corpo_html"):
        corpo, itens2 = _limpar_corpo(m["corpo_html"])
        itens = itens or itens2
    if corpo:
        texto("lead", corpo, 15, "#333333", _pad(20 if not hero else 4, 32, 8, 32), html_=bool(re.search(r"<(b|strong|i|em)\b", corpo)))

    cupom = m.get("cupom") or {}
    if cupom.get("codigo"):
        add("coupon", "Coupon", {"code": cupom["codigo"], "url": cupom.get("url") or link, "showCopyIcon": True},
            {"textAlign": "center", "backgroundColor": "#FFFFFF", "boxBackgroundColor": prim, "borderStyle": "dashed",
             "color": sobre_prim, "fontSize": 26, "fontWeight": 800, "letterSpacing": 3, "padding": _pad(12, 24, 6, 24)})
        if cupom.get("regras"):
            texto("rules", cupom["regras"], 11, "#6B7280", _pad(4, 32, 4, 32))
    if m.get("botao"):
        add("cta", "Button", {"text": m["botao"], "url": link, "buttonBackgroundColor": prim, "buttonTextColor": sobre_prim,
                              "buttonStyle": estilo_btn, "size": "large"},
            {"textAlign": "center", "fontWeight": 700, "padding": _pad(16, 24, 16 if itens else 28, 24)})
    if itens:
        texto("itens", " · ".join(itens[:4]), 12, "#6B7280", _pad(0, 40, 24, 40))

    prods = m.get("produtos") or []
    vt = m.get("vitrine_titulo") or "Selecionados para você"
    if prods or m.get("vitrine") or m.get("vitrine_modelo"):
        add("ptitle", "Heading", {"text": vt, "level": "h2"},
            {"textAlign": "center", "fontSize": 20, "fontWeight": 700, "color": "#111111", "padding": _pad(24, 24, 10, 24)})
        tpl = {"buttonLabel": m.get("botao_produto") or "Comprar",
               "visibility": {"showImage": True, "showTitle": True, "showPrice": True, "showPriceComparison": True, "showButton": True}}
        if prods:
            prods = prods[:4]
            lay = {1: "single-column", 2: "two-columns", 3: "three-columns"}.get(len(prods), "two-columns")
            add("products", "Products", {"mode": "fixed", "layout": lay, "feedId": m.get("feed_id") or me.get("feed_id") or "FEED_ID",
                                         "selectedProductIds": [p.get("itemId") for p in prods], "selectedProducts": prods, "template": tpl},
                {"padding": _pad(4, 20, 8, 20)})
        else:
            add("products", "SmartProducts", {"model": m.get("vitrine_modelo") or _modelo_vitrine(m), "fallbackModel": "topSelling",
                                              "placement": re.sub(r"[^a-z0-9]+", "-", str(m.get("id") or "email").lower()),
                                              "limit": 4, "layout": "two-columns", "template": tpl},
                {"padding": _pad(4, 20, 8, 20)})
        if m.get("nota_precos") or me.get("nota_precos"):
            texto("prices", m.get("nota_precos") or me["nota_precos"], 11, "#6B7280", _pad(2, 32, 8, 32))
        if m.get("botao"):
            add("cta2", "Button", {"text": m.get("botao_final") or m["botao"], "url": link, "buttonBackgroundColor": prim,
                                   "buttonTextColor": sobre_prim, "buttonStyle": estilo_btn, "size": "large"},
                {"textAlign": "center", "fontWeight": 700, "padding": _pad(12, 24, 32, 24)})

    selos = (me.get("selos") or [])[:3]
    if selos:
        cols = []
        for k, s_ in enumerate(selos, 1):
            add(f"s{k}h", "Heading", {"text": s_.get("t", ""), "level": "h3"},
                {"textAlign": "center", "fontSize": 14, "fontWeight": 700, "color": destaque_escuro, "backgroundColor": escura, "padding": _pad(0, 8, 2, 8)})
            add(f"s{k}s", "Text", {"text": s_.get("s", "")},
                {"textAlign": "center", "fontSize": 12, "lineHeight": 1.5, "color": "#E5E7EB", "backgroundColor": escura, "padding": _pad(0, 4, 0, 4)})
            ordem.remove(f"s{k}h"); ordem.remove(f"s{k}s")
            cols.append({"childrenIds": [f"s{k}h", f"s{k}s"]})
        n = len(cols)
        if n == 1:
            ordem.extend(cols[0]["childrenIds"])
            doc["s1h"]["data"]["style"]["padding"] = _pad(22, 24, 2, 24)
            doc["s1s"]["data"]["style"]["padding"] = _pad(0, 24, 22, 24)
        else:
            larg = {2: [50, 50, None, None], 3: [33, 33, 34, None]}[n]
            while len(cols) < 4:
                cols.append({"childrenIds": []})
            add("trust", "ColumnsContainer", {"columnsCount": n, "columnsGap": 12, "fixedWidths": larg, "columns": cols},
                {"backgroundColor": escura, "padding": _pad(22, 16, 22, 16)})
    ajuda = me.get("ajuda") or {}
    if ajuda.get("titulo"):
        add("help-title", "Heading", {"text": ajuda["titulo"], "level": "h2"},
            {"textAlign": "center", "fontSize": 18, "fontWeight": 700, "color": sobre_prim, "backgroundColor": prim, "padding": _pad(22, 24, 4, 24)})
        if ajuda.get("texto"):
            texto("help-text", ajuda["texto"], 14, sobre_prim, _pad(0, 32, 6, 32), prim)
        if ajuda.get("botao") and ajuda.get("url"):
            add("help-btn", "Button", {"text": ajuda["botao"], "url": ajuda["url"], "buttonBackgroundColor": escura, "buttonTextColor": "#FFFFFF",
                                       "buttonStyle": estilo_btn, "size": "large"},
                {"textAlign": "center", "fontWeight": 700, "backgroundColor": prim, "padding": _pad(6, 24, 22, 24)})
    if me.get("redes"):
        add("footer-social", "Social", {"theme": "custom-circle", "iconSize": 28, "iconSpacing": 12,
                                        "items": [dict(r, color=destaque_escuro) for r in me["redes"][:5]]},
            {"textAlign": "center", "backgroundColor": escura, "padding": _pad(24, 24, 8, 24)})
    if me.get("rodape"):
        texto("footer-text", me["rodape"], 11, "#BDBDBD", _pad(6, 32, 4, 32), escura, html_="<br" in me["rodape"])
    texto("footer-why", me.get("porque") or f"Você recebe este email porque comprou ou se cadastrou na {loja.get('nome', 'loja')}.",
          11, "#9CA3AF", _pad(4, 32, 24, 32), escura)
    doc["root"] = {"type": "EmailLayout", "data": {"childrenIds": ordem}}
    return doc


def completar_rascunhos(d):
    """Para todo email sem preview_html nem documento, monta o documento no modelo da loja."""
    loja = d.get("loja") or {}
    feitos = 0
    msgs = list(d.get("envios") or [])
    for a in (d.get("automacoes") or {}).get("itens") or []:
        msgs += a.get("mensagens") or []
    for m in msgs:
        if str(m.get("canal") or "email").lower() != "email" or m.get("preview_html") or m.get("documento"):
            continue
        m["documento"] = documento_do_rascunho(m, loja)
        m["documento_auto"] = True
        feitos += 1
    return feitos


def conferir(d, base):
    erros, avisos = [], []
    loja = d.get("loja") or {}
    if not loja.get("nome"):
        erros.append("loja.nome é obrigatório")
    for k in ("cor_primaria", "cor_texto", "cor_secundaria"):
        if loja.get(k) and not HEX.match(str(loja[k])):
            erros.append(f"loja.{k} precisa ser hex (#RRGGBB), veio {loja[k]!r}")
    if not loja.get("cor_primaria"):
        avisos.append("sem loja.cor_primaria: a página sai no azul da Adstart e avisa no topo")
    if not loja.get("logo"):
        avisos.append("sem loja.logo: só o nome da loja no cabeçalho")
    elif not re.match(r"^https?://", str(loja["logo"])) and not str(loja["logo"]).startswith("data:image/"):
        avisos.append("loja.logo não é uma URL http(s): a imagem não vai aparecer")

    vistos = set()
    envios = d.get("envios") or []
    autos = (d.get("automacoes") or {}).get("itens") or []
    todas = [(m, f"envios[{i}]", True) for i, m in enumerate(envios)]
    for ai, a in enumerate(autos):
        for mi, m in enumerate(a.get("mensagens") or []):
            todas.append((m, f"automacoes.itens[{ai}].mensagens[{mi}]", False))
    for m, onde, datada in todas:
        if m.get("id"):
            if m["id"] in vistos:
                erros.append(f"{onde}: id '{m['id']}' repetido")
            vistos.add(m["id"])
        conferir_mensagem(m, f"{onde} ({m.get('id') or m.get('tema') or '?'})", erros, avisos, datada)
    for ai, a in enumerate(autos):
        conferir_nos(a.get("nos"), f"automacoes.itens[{ai}]", vistos, avisos)
    for fi, f in enumerate((d.get("estrategia_fluxo") or {}).get("fluxos") or []):
        conferir_nos(f.get("nos"), f"estrategia_fluxo.fluxos[{fi}]", vistos, avisos)

    for x in d.get("extras") or []:
        md = x.get("md")
        if isinstance(md, str) and md.endswith(".md") and "\n" not in md:
            p = (base / md) if not pathlib.Path(md).is_absolute() else pathlib.Path(md)
            if p.exists():
                x["md"] = p.read_text(encoding="utf-8")
            else:
                avisos.append(f"extras: arquivo {md} não encontrado; a seção sai vazia")
                x["md"] = ""
    return erros, avisos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", nargs="?", help="o plano em JSON (references/plano-html.md)")
    ap.add_argument("-o", "--saida", help="arquivo HTML de saída (padrão: plano-<loja>.html ao lado do JSON)")
    ap.add_argument("--exemplo", action="store_true", help="monta o exemplo que vem com a skill")
    ap.add_argument("--forcar", action="store_true", help="gera mesmo com erros no JSON")
    ap.add_argument("--sem-modelo", action="store_true", help="não monta o email no modelo da loja a partir do rascunho")
    ap.add_argument("--exportar-documentos", metavar="PASTA", help="grava o documento de cada email em PASTA/<id>.json (ponto de partida do portão 3)")
    a = ap.parse_args(argv)
    if a.exemplo:
        origem = EXEMPLO
    elif a.json:
        origem = pathlib.Path(a.json)
    else:
        ap.error("informe o JSON do plano ou --exemplo")
    try:
        d = json.loads(origem.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ERRO: JSON inválido em {origem}: linha {e.lineno}, coluna {e.colno}: {e.msg}")
        return 2
    auto = 0 if a.sem_modelo else completar_rascunhos(d)
    erros, avisos = conferir(d, origem.resolve().parent)
    for x in avisos:
        print("aviso:", x)
    for x in erros:
        print("ERRO:", x)
    if erros and not a.forcar:
        print(f"{len(erros)} erro(s): corrija o JSON e rode de novo (ou --forcar para gerar assim).")
        return 1
    tpl = TEMPLATE.read_text(encoding="utf-8")
    if tpl.count(MARCADOR) != 1:
        print(f"ERRO: o template {TEMPLATE} não tem o marcador {MARCADOR}")
        return 2
    dados = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    dados = dados.replace("</", "<\\/").replace("<!--", "<\\!--")
    pagina = tpl.replace(MARCADOR, dados)
    slug = re.sub(r"[^a-z0-9]+", "-", (d.get("loja") or {}).get("nome", "loja").lower()).strip("-") or "loja"
    # a pasta da skill é só leitura no Claude e no ChatGPT: sem -o, grava na pasta atual (exemplo) ou ao lado do JSON
    padrao = pathlib.Path.cwd() if a.exemplo else origem.resolve().parent
    saida = pathlib.Path(a.saida) if a.saida else padrao / f"plano-{slug}.html"
    try:
        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_text(pagina, encoding="utf-8")
    except OSError as e:
        print(f"ERRO: não consegui gravar {saida} ({e.strerror}). Use -o com uma pasta gravável, "
              "ex.: -o /mnt/user-data/outputs/plano.html (Claude) ou -o /mnt/data/plano.html (ChatGPT).")
        return 2
    if a.exportar_documentos:
        pasta = pathlib.Path(a.exportar_documentos)
        pasta.mkdir(parents=True, exist_ok=True)
        todas_m = list(d.get("envios") or []) + [m for x in (d.get("automacoes") or {}).get("itens") or [] for m in (x.get("mensagens") or [])]
        n_exp = 0
        for m in todas_m:
            if m.get("documento"):
                nome_arq = re.sub(r"[^\w.-]+", "-", str(m.get("id") or "email")) + ".json"
                (pasta / nome_arq).write_text(json.dumps(m["documento"], ensure_ascii=False, indent=1), encoding="utf-8")
                n_exp += 1
        print(f"documentos: {n_exp} em {pasta}")
    envios = d.get("envios") or []
    autos = (d.get("automacoes") or {}).get("itens") or []
    n_msgs = len(envios) + sum(len(x.get("mensagens") or []) for x in autos)
    reais = sum(1 for m in envios + [m for x in autos for m in (x.get("mensagens") or [])] if m.get("preview_html"))
    docs = sum(1 for m in envios + [m for x in autos for m in (x.get("mensagens") or [])] if m.get("documento") and not m.get("preview_html"))
    print(f"ok: {saida} · {len(pagina) // 1024} KB · {len(envios)} envio(s), {len(autos)} automação(ões), "
          f"{n_msgs} mensagens ({auto} emails montados no modelo da loja a partir do rascunho, {docs - auto} com documento próprio, {reais} com o HTML da Adstart)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
