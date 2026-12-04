#!/usr/bin/env python3
"""Valida um EmailEditorDocument da Adstart antes de enviá-lo ao MCP.

Uso:
    python3 validate_document.py document.json [--variables variables.json] [--brand-kit kit.json]

kit.json (o kit de marca da conversa, references/email.md seção 3):
    {"logo": "https://.../logo.png", "colors": ["#0F766E", "#F0FDF9", "#1F2937"],
     "font": "Manrope, Helvetica, Arial, sans-serif", "button": "pill"}
Também aceita o kit em markdown (cores hex e a linha do logo).

Confere o contrato do builder (root, ids, aninhamento, props obrigatórias,
limites de cada componente), regras visuais (contraste, cores hex) e sinais
de conversão (um h1, um CTA, cupom em Coupon, sem descadastro manual).

Saída: lista de ERROS (bloqueiam a criação ou quebram o email) e AVISOS
(provavelmente errado, confira). Código de saída 1 se houver erro.
Só usa a biblioteca padrão.
"""

import json
import re
import sys

ALLOWED_TYPES = {
    "Text", "Heading", "Button", "Image", "Divider", "ColumnsContainer",
    "Html", "Menu", "Social", "Coupon", "Products", "SmartProducts",
}
COLUMN_CHILDREN = {
    "Text", "Heading", "Button", "Image", "Divider", "Html", "Menu",
    "Social", "Coupon", "ColumnsContainer",
}
REQUIRED_PROPS = {
    "Text": ["text"],
    "Heading": ["text"],
    "Button": ["text", "url"],
    "Image": ["url"],
    "Divider": [],
    "ColumnsContainer": ["columnsCount", "columns", "fixedWidths"],
    "Html": ["contents"],
    "Menu": ["items"],
    "Social": ["items"],
    "Coupon": ["code"],
    "Products": ["mode", "layout", "feedId", "selectedProductIds", "selectedProducts"],
    "SmartProducts": ["model", "fallbackModel", "placement", "limit", "layout"],
}
PRODUCT_LAYOUTS = {"single-column", "two-columns", "three-columns", "four-grid"}
SMART_LAYOUTS = {"single-column", "two-columns", "three-columns"}
SMART_MODELS = {
    "recentlyViewed", "abandonedCart", "similarToRecentlyViewed",
    "topSelling", "offers", "fallbackFeedTop",
}
SMART_FALLBACKS = {"topSelling", "offers", "fallbackFeedTop"}
BUTTON_STYLES = {"rectangle", "pill", "rounded"}
BUTTON_SIZES = {"x-small", "small", "medium", "large"}
SOCIAL_THEMES = {
    "circle", "circle-black", "circle-white", "custom-circle", "square",
    "square-black", "custom-square", "round", "round-black", "custom-rounded",
}
SOCIAL_NETWORKS = {
    "facebook", "instagram", "whatsapp", "youtube", "twitter", "x", "linkedin",
    "telegram", "tiktok", "pinterest", "vimeo", "snapchat", "reddit",
    "messenger", "tripadvisor", "meetup", "producthunt", "rss", "tinder",
    "tumblr", "applemusic", "spotify", "soundcloud", "yelp", "medium",
    "skype", "flickr", "github", "googleplus", "discord", "email",
}
SNAPSHOT_REQUIRED = ["itemId", "title", "imageLink", "link", "priceAmount", "priceCurrency"]
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
PLACEHOLDER_RE = re.compile(r"\{\{\s*([a-zA-Z0-9_.]+)\s*\}\}")
UNSUB_RE = re.compile(r"(descadastr|cancelar (a )?inscri|unsubscribe|não quero mais receber)", re.I)
SPAM_WORDS = ["clique aqui", "imperdível", "não perca", "urgente", "grátis!!!", "corra"]

errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def is_url(value):
    return isinstance(value, str) and (value.startswith("http://") or value.startswith("https://") or value.startswith("{{"))


def check_cart_link(value, where):
    if not isinstance(value, str):
        return
    if "{{cartLink}}" in value:
        err(f"{where}: '{{{{cartLink}}}}' derruba o backend na criação (verificado); use a URL fixa do carrinho da loja e registre a pendência")
    elif "{{cart_link}}" in value:
        warn(f"{where}: '{{{{cart_link}}}}' passa cru para o href e a substituição no envio não foi confirmada; prefira a URL fixa do carrinho")


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(rgb):
    def chan(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (chan(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    l1, l2 = luminance(hex_to_rgb(fg)), luminance(hex_to_rgb(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_hex(value, where):
    if value is None:
        return False
    if not isinstance(value, str) or not HEX_RE.match(value):
        warn(f"{where}: cor '{value}' não é hex (#RRGGBB); clientes de email podem ignorar")
        return False
    return True


def check_contrast(fg, bg, where, large=False):
    if not (check_hex(fg, where) and check_hex(bg, where)):
        return
    ratio = contrast(fg, bg)
    minimum = 3.0 if large else 4.5
    if ratio < minimum:
        err(f"{where}: contraste {ratio:.2f}:1 entre {fg} e {bg} abaixo de {minimum}:1")


def collect_text(doc):
    texts = []
    for bid, block in doc.items():
        if bid == "root":
            continue
        props = (block.get("data") or {}).get("props") or {}
        for key in ("text", "code", "contents"):
            if isinstance(props.get(key), str):
                texts.append((bid, props[key]))
    return texts


PLACEHOLDER_IMG_RE = re.compile(r"placehold\.co|placeholder\.com|via\.placeholder|dummyimage|example\.com|picsum\.photos|lorempixel|/logo\.svg$|\.svg(\?|$)", re.I)
NEUTRAL_HEX = {"#fff", "#ffffff", "#000", "#000000"}


def load_brand_kit(path):
    """Lê o kit de marca (JSON ou markdown) e devolve cores hex, URL do logo, pilha de fonte e forma do botão."""
    text = open(path, encoding="utf-8").read()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict):
        colors = {str(c).lower() for c in (data.get("colors") or []) if HEX_RE.match(str(c))}
        return {"colors": colors, "logo": data.get("logo"), "font": data.get("font"), "button": data.get("button")}
    colors = {c.lower() for c in re.findall(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", text)}
    logo = None
    m = re.search(r"logo[^\n]*?(https?://\S+)", text, re.I)
    if m:
        logo = m.group(1).rstrip("·).,;`")
    return {"colors": colors, "logo": logo, "font": None, "button": None}


def is_neutral(h):
    h = h.lower()
    if h in NEUTRAL_HEX:
        return True
    if len(h) == 4:
        h = "#" + "".join(ch * 2 for ch in h[1:])
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return max(r, g, b) - min(r, g, b) <= 30  # cinzas, inclusive os levemente azulados de texto secundário


def check_brand(doc, kit):
    """Com o kit: primeiro bloco = logo do kit; nenhuma imagem placeholder; cores do document no kit ou neutras."""
    root_children = ((doc.get("root") or {}).get("data") or {}).get("childrenIds") or []
    first = doc.get(root_children[0]) if root_children else None
    first_props = ((first or {}).get("data") or {}).get("props") or {}
    for bid, block in doc.items():
        if bid == "root" or block.get("type") != "Image":
            continue
        url = ((block.get("data") or {}).get("props") or {}).get("url") or ""
        if not re.match(r"^https?://", url):
            err(f"'{bid}': Image sem URL pública http(s) ('{url[:40]}')")
        elif PLACEHOLDER_IMG_RE.search(url):
            err(f"'{bid}': imagem placeholder ou SVG ('{url[:60]}'); use a imagem real em PNG/JPG")
    if kit:
        if kit.get("logo"):
            if not first or first.get("type") != "Image" or first_props.get("url") != kit["logo"]:
                err(f"primeiro bloco não é o logo do kit ({kit['logo']}); o email abre com o logo da loja, não com o nome em texto")
        else:
            warn("kit de marca sem URL de logo: preencha antes de criar o template")
        used = set()
        def walk(o):
            if isinstance(o, dict):
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
            elif isinstance(o, str) and HEX_RE.match(o):
                used.add(o.lower())
        walk(doc)
        strange = sorted(c for c in used if c not in kit["colors"] and not is_neutral(c))
        if strange:
            err(f"cores fora do kit de marca: {strange}; só as do kit mais neutros")
        if kit["colors"] and not any(c in used for c in kit["colors"] if not is_neutral(c)):
            warn("nenhuma cor do kit aparece no document: o email não vai parecer da loja")
        for bid, block in doc.items():
            if bid == "root" or not isinstance(block, dict):
                continue
            data = block.get("data") or {}
            props, style = data.get("props") or {}, data.get("style") or {}
            if kit.get("font") and block.get("type") in ("Heading", "Text"):
                ff = style.get("fontFamily")
                if not ff:
                    warn(f"'{bid}': sem fontFamily; use a pilha do kit ({kit['font']})")
                elif ff.replace(" ", "").lower() != kit["font"].replace(" ", "").lower():
                    err(f"'{bid}': fontFamily '{ff}' diferente da pilha do kit ({kit['font']})")
            if kit.get("button") and block.get("type") == "Button" and props.get("buttonStyle") not in (None, kit["button"]):
                warn(f"'{bid}': botão '{props.get('buttonStyle')}', mas o site usa '{kit['button']}'")


def validate(doc, declared_vars):
    if not isinstance(doc, dict):
        err("document precisa ser um objeto JSON")
        return
    root = doc.get("root")
    if not isinstance(root, dict):
        err("falta 'root'")
        return
    if root.get("type") != "EmailLayout":
        err("root.type deve ser 'EmailLayout'")
    root_children = ((root.get("data") or {}).get("childrenIds")) or []
    if not isinstance(root_children, list) or not root_children:
        err("root.data.childrenIds deve ser uma lista com ao menos um bloco")
        root_children = []

    referenced = set()
    parents = {}

    def ref(child_id, parent_id):
        referenced.add(child_id)
        parents.setdefault(child_id, []).append(parent_id)
        if child_id not in doc:
            err(f"'{parent_id}' referencia '{child_id}', que não existe no document")

    for cid in root_children:
        ref(cid, "root")

    counts = {"h1": 0, "Button": 0, "Coupon": 0, "Heading": 0, "Html": 0, "Image": 0, "Products": 0, "SmartProducts": 0}
    button_urls = []

    for bid, block in doc.items():
        if bid == "root":
            continue
        if not isinstance(block, dict):
            err(f"'{bid}': bloco precisa ser objeto")
            continue
        btype = block.get("type")
        data = block.get("data")
        if btype == "Countdown":
            err(f"'{bid}': Countdown aparece no jsonSchema mas não no catálogo e exige imageToken sem origem; coloque o prazo em Heading/Text")
            continue
        if btype not in ALLOWED_TYPES:
            err(f"'{bid}': type '{btype}' não existe no catálogo do builder (se o catálogo passou a listá-lo, confira props e exemplo lá antes de usar)")
            continue
        if not isinstance(data, dict):
            err(f"'{bid}': falta 'data'")
            continue
        props = data.get("props")
        style = data.get("style") or {}
        if btype != "Divider" and not isinstance(props, dict):
            err(f"'{bid}' ({btype}): falta data.props")
            continue
        props = props or {}
        for p in REQUIRED_PROPS[btype]:
            if p not in props or props[p] in (None, "", []):
                err(f"'{bid}' ({btype}): prop obrigatória '{p}' ausente ou vazia")

        # estilos comuns
        for key in ("backgroundColor", "color"):
            if style.get(key) is not None:
                check_hex(style[key], f"'{bid}' style.{key}")
        pad = style.get("padding")
        if pad is not None and not isinstance(pad, dict):
            err(f"'{bid}': style.padding deve ser objeto {{top,right,bottom,left}}")
        font_size = style.get("fontSize")

        if btype in ("Text", "Heading", "Coupon") and style.get("color") and style.get("backgroundColor"):
            check_contrast(style["color"], style["backgroundColor"], f"'{bid}'", large=bool(font_size and font_size >= 24))

        if btype == "Heading":
            counts["Heading"] += 1
            level = props.get("level")
            if level not in (None, "h1", "h2", "h3"):
                err(f"'{bid}': level '{level}' inválido (h1, h2, h3)")
            if level == "h1" or (level is None and counts["Heading"] == 1):
                counts["h1"] += 1
            if len(props.get("text", "")) > 90:
                warn(f"'{bid}': título com {len(props['text'])} caracteres; chamadas curtas convertem melhor (≤ 45)")

        if btype == "Text":
            text = props.get("text", "")
            if "<img" in text.lower():
                err(f"'{bid}': <img> dentro de Text; use o componente Image")
            if ("<" in text and ">" in text) and not props.get("isHtml"):
                warn(f"'{bid}': parece HTML mas isHtml não está true; as tags vão aparecer como texto")
            if UNSUB_RE.search(text):
                warn(f"'{bid}': texto de descadastro manual; o backend já adiciona o footer de unsubscribe")
            if len(text) > 600:
                warn(f"'{bid}': parágrafo com {len(text)} caracteres; quebre em blocos menores")

        if btype == "Button":
            counts["Button"] += 1
            if not is_url(props.get("url")):
                err(f"'{bid}': url '{props.get('url')}' precisa começar com https:// ou ser variável {{{{...}}}}")
            button_urls.append(props.get("url"))
            check_cart_link(props.get("url"), f"'{bid}'")
            if props.get("buttonStyle") is not None and props.get("buttonStyle") not in BUTTON_STYLES:
                err(f"'{bid}': buttonStyle inválido (rectangle, pill, rounded)")
            if props.get("size") is not None and props.get("size") not in BUTTON_SIZES:
                err(f"'{bid}': size inválido (x-small, small, medium, large)")
            if re.search(r"[*_#\[\]]", props.get("text", "")):
                warn(f"'{bid}': markdown no texto do botão não renderiza")
            if len(props.get("text", "").split()) > 5:
                warn(f"'{bid}': texto do botão longo; use verbo + objeto em 2 a 4 palavras")
            bg = props.get("buttonBackgroundColor")
            fg = props.get("buttonTextColor") or "#FFFFFF"
            if bg:
                check_contrast(fg, bg, f"'{bid}' (botão)")
            else:
                warn(f"'{bid}': botão sem buttonBackgroundColor; defina a cor primária da marca")

        if btype == "Image":
            counts["Image"] += 1
            if not is_url(props.get("url")):
                err(f"'{bid}': url da imagem precisa ser https:// pública")
            if not props.get("alt"):
                warn(f"'{bid}': imagem sem alt; com imagens bloqueadas o leitor não vê nada")
            if props.get("linkUrl") is not None and not is_url(props["linkUrl"]):
                err(f"'{bid}': linkUrl inválida")
            check_cart_link(props.get("linkUrl"), f"'{bid}'")
            w = props.get("width")
            if isinstance(w, (int, float)) and w > 600:
                warn(f"'{bid}': width {w} acima do canvas de 600")

        if btype == "ColumnsContainer":
            cols = props.get("columns")
            widths = props.get("fixedWidths")
            count = props.get("columnsCount")
            if count not in (2, 3, 4):
                err(f"'{bid}': columnsCount deve ser 2, 3 ou 4")
            if not isinstance(cols, list) or len(cols) != 4:
                err(f"'{bid}': columns precisa ter exatamente 4 itens (use {{\"childrenIds\": []}} nos vazios)")
                cols = []
            if not isinstance(widths, list) or len(widths) != 4:
                err(f"'{bid}': fixedWidths precisa ter exatamente 4 posições (null nas vazias)")
            for i, col in enumerate(cols):
                for cid in (col or {}).get("childrenIds") or []:
                    ref(cid, bid)
                    child = doc.get(cid)
                    if isinstance(child, dict) and child.get("type") not in COLUMN_CHILDREN:
                        err(f"'{bid}' coluna {i}: '{cid}' ({child.get('type')}) não pode ficar dentro de colunas")
                    if isinstance(child, dict) and child.get("type") == "Text" and len(((child.get('data') or {}).get('props') or {}).get("text", "")) > 160 and count and count >= 3:
                        warn(f"'{bid}' coluna {i}: texto longo em {count} colunas fica ilegível")

        if btype == "Html":
            counts["Html"] += 1
            contents = props.get("contents", "").lower()
            for forbidden in ("<!doctype", "<html", "<head", "<body", "<script", "<style"):
                if forbidden in contents:
                    err(f"'{bid}': Html não pode conter {forbidden}")
            warn(f"'{bid}': bloco Html não é editável no editor visual; confirme que nenhum componente resolve")

        if btype == "Menu":
            items = props.get("items") or []
            if len(items) > 5:
                err(f"'{bid}': Menu aceita até 5 links")
            for it in items:
                if not it.get("label") or not is_url(it.get("url")):
                    err(f"'{bid}': item de Menu precisa de label e url válida")

        if btype == "Social":
            theme = props.get("theme")
            if theme is not None and theme not in SOCIAL_THEMES:
                err(f"'{bid}': theme '{theme}' inválido")
            items = props.get("items") or []
            if len(items) > 5:
                warn(f"'{bid}': {len(items)} ícones sociais; 2 a 4 fica mais limpo")
            for it in items:
                if it.get("network") not in SOCIAL_NETWORKS:
                    err(f"'{bid}': network '{it.get('network')}' não aceita")
                if not is_url(it.get("url")):
                    err(f"'{bid}': url de rede social inválida")
                if it.get("color") is not None:
                    check_hex(it["color"], f"'{bid}' social.color")
                    if theme and not theme.startswith("custom-"):
                        warn(f"'{bid}': color só vale nos temas custom-*")

        if btype == "Coupon":
            counts["Coupon"] += 1
            code = props.get("code", "")
            if code != code.strip() or " " in code:
                warn(f"'{bid}': código do cupom com espaço; confira")
            if props.get("url") is not None and not is_url(props["url"]):
                err(f"'{bid}': url do cupom inválida")
            check_cart_link(props.get("url"), f"'{bid}'")
            for key in ("boxBackgroundColor",):
                if style.get(key) is not None:
                    check_hex(style[key], f"'{bid}' style.{key}")
            if style.get("borderStyle") not in (None, "solid", "dashed", "dotted", "none"):
                err(f"'{bid}': borderStyle inválido")

        if btype == "Products":
            counts["Products"] += 1
            if props.get("mode") != "fixed":
                err(f"'{bid}': mode deve ser 'fixed'")
            if props.get("layout") not in PRODUCT_LAYOUTS:
                err(f"'{bid}': layout inválido")
            ids = props.get("selectedProductIds") or []
            snaps = props.get("selectedProducts") or []
            if len(ids) > 4:
                err(f"'{bid}': até 4 produtos por bloco Products")
            snap_ids = [s.get("itemId") for s in snaps if isinstance(s, dict)]
            if ids != snap_ids:
                err(f"'{bid}': selectedProductIds {ids} precisa bater, na ordem, com os itemId de selectedProducts {snap_ids}")
            for s in snaps:
                for f in SNAPSHOT_REQUIRED:
                    if s.get(f) in (None, ""):
                        err(f"'{bid}': snapshot '{s.get('itemId')}' sem '{f}'; copie o item de list_product_feed_items")
                if s.get("salePriceAmount") is not None and s.get("priceAmount") is not None and s["salePriceAmount"] >= s["priceAmount"]:
                    warn(f"'{bid}': salePriceAmount não é menor que priceAmount em '{s.get('itemId')}'")
            if str(props.get("feedId", "")).upper() in ("FEED_ID", "FEED-ID", ""):
                warn(f"'{bid}': feedId é placeholder; pegue o id real em list_product_feeds")
            layout = props.get("layout")
            if layout == "single-column" and len(ids) > 1:
                warn(f"'{bid}': single-column com {len(ids)} produtos; considere two-columns")
            if layout in ("three-columns", "four-grid") and any(len(s.get("title", "")) > 40 for s in snaps):
                warn(f"'{bid}': títulos longos em {layout}; two-columns lê melhor no celular")

        if btype == "SmartProducts":
            counts["SmartProducts"] += 1
            if props.get("model") not in SMART_MODELS:
                err(f"'{bid}': model inválido")
            if props.get("fallbackModel") not in SMART_FALLBACKS:
                err(f"'{bid}': fallbackModel inválido (topSelling, offers, fallbackFeedTop)")
            if props.get("layout") not in SMART_LAYOUTS:
                err(f"'{bid}': layout inválido (single-column, two-columns, three-columns)")
            limit = props.get("limit")
            if not isinstance(limit, int) or limit < 1 or limit > 6:
                warn(f"'{bid}': limit {limit}; 2 a 4 produtos é o ideal")
            if not isinstance(props.get("placement"), str) or not props.get("placement"):
                err(f"'{bid}': placement precisa ser string não vazia")

    # órfãos
    for bid in doc:
        if bid != "root" and bid not in referenced:
            warn(f"'{bid}' não é citado em nenhum childrenIds (bloco órfão, será ignorado)")
    for cid, ps in parents.items():
        if len(ps) > 1:
            err(f"'{cid}' é citado por mais de um pai: {ps}")

    # sinais de conversão
    if counts["h1"] == 0:
        warn("nenhum Heading h1: o email precisa de uma promessa principal")
    if counts["h1"] > 1:
        warn(f"{counts['h1']} h1; deixe só um")
    if counts["Button"] == 0:
        err("nenhum Button: todo email de campanha precisa de um CTA")
    if counts["Button"] > 2:
        warn(f"{counts['Button']} botões; um CTA primário (repetido no máximo uma vez) converte mais")
    if counts["Button"] == 2 and len(set(button_urls)) > 1:
        warn("dois botões com URLs diferentes; o segundo deveria ser link em texto")
    if counts["Coupon"] > 1:
        warn("mais de um Coupon; um cupom por email")
    if counts["Image"] == 0:
        warn("nenhuma Image: faltou o logo da loja no topo?")
    if root_children and (doc.get(root_children[0]) or {}).get("type") != "Image":
        warn("primeiro bloco não é Image: o logo costuma abrir o email")

    # anatomia de loja e entregabilidade
    total_text = sum(len(t) for b, t in collect_text(doc) if doc[b]["type"] in ("Text", "Heading"))
    if counts["Image"] > 0 and total_text < 200:
        warn(f"só {total_text} caracteres de texto para {counts['Image']} imagens: email quase só de imagem penaliza entregabilidade e some com imagens bloqueadas")
    urls = set()
    product_links = 0
    for bid, block in doc.items():
        if bid == "root":
            continue
        props = (block.get("data") or {}).get("props") or {}
        for key in ("url", "linkUrl"):
            if props.get(key):
                urls.add(props[key])
        for it in props.get("items") or []:
            if isinstance(it, dict) and it.get("url"):
                urls.add(it["url"])
        if block.get("type") == "Products":
            product_links += len(props.get("selectedProducts") or [])
        if block.get("type") == "SmartProducts":
            product_links += int(props.get("limit") or 0)
        for _, t in collect_text({bid: block}):
            urls.update(re.findall(r'href="([^"]+)"', t))
    link_count = len(urls) + product_links
    if link_count > 20:
        warn(f"~{link_count} destinos de link no email; acima de ~20 pesa no filtro de spam e dilui o clique")
    all_text_low = " ".join(t.lower() for _, t in collect_text(doc))
    if not re.search(r"(você recebe (este|esse) e-?mail|recebe (este|esse) e-?mail porque)", all_text_low):
        warn("rodapé sem a linha 'Você recebe este email porque...'; identifica a origem do contato e reduz denúncias de spam")
    if not re.search(r"(frete|troca|parcel|sem juros|entrega)", all_text_low):
        warn("nenhuma menção a frete, troca, parcelamento ou entrega: emails de loja costumam remover essas objeções (barra de benefícios ou texto perto do CTA), se a loja as tiver")

    # cupom em texto
    for bid, text in collect_text(doc):
        if doc[bid]["type"] in ("Text", "Heading") and re.search(r"\bcupom\b[^.]{0,40}\b[A-Z0-9]{4,}\b", text, re.I):
            if counts["Coupon"] == 0:
                warn(f"'{bid}': código de cupom em texto sem bloco Coupon; use o componente Coupon")
        low = text.lower()
        for w in SPAM_WORDS:
            if w in low:
                warn(f"'{bid}': evite '{w}'")
        if re.search(r"!{2,}", text):
            warn(f"'{bid}': '!!' no texto; no máximo uma exclamação por email")
        if doc[bid]["type"] in ("Text", "Heading") and re.search(r"\b(lead|ticket|oportunidade|workflow|régua)\b", low):
            warn(f"'{bid}': vocabulário de CRM ('lead', 'ticket'...) não é a voz da loja")

    # variáveis
    found = set()
    for _, text in collect_text(doc):
        found.update(PLACEHOLDER_RE.findall(text))
    for bid, block in doc.items():
        if bid == "root":
            continue
        props = (block.get("data") or {}).get("props") or {}
        for key in ("url", "linkUrl"):
            if isinstance(props.get(key), str):
                found.update(PLACEHOLDER_RE.findall(props[key]))
    if found:
        print(f"Variáveis usadas: {sorted(found)}")
    needs_decl = {"first_name": "firstName"}
    for ph, vtype in needs_decl.items():
        if ph in found:
            warn(f"'{{{{{ph}}}}}' usado: o MCP não persiste variables (verificado em 16 out 2026); registre na description que a variável '{vtype}' deve ser configurada no editor, ou escreva sem o nome")
            if declared_vars is None:
                pass
            elif not any(v.get("type") == vtype for v in declared_vars):
                err(f"'{{{{{ph}}}}}' usado mas nenhuma variável type '{vtype}' declarada")
    if declared_vars:
        for v in declared_vars:
            if v.get("type") == "cdp" and not ((v.get("metadata") or {}).get("fieldApiName")):
                err("variável cdp sem metadata.fieldApiName")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    path = argv[1]
    declared = None
    kit = None
    if "--brand-kit" in argv:
        kit = load_brand_kit(argv[argv.index("--brand-kit") + 1])
    if "--variables" in argv:
        vpath = argv[argv.index("--variables") + 1]
        with open(vpath, encoding="utf-8") as f:
            declared = json.load(f)
    with open(path, encoding="utf-8") as f:
        try:
            doc = json.load(f)
        except json.JSONDecodeError as e:
            print(f"ERRO: JSON inválido: {e}")
            return 1
    validate(doc, declared)
    if isinstance(doc, dict):
        check_brand(doc, kit)
    for e in errors:
        print(f"ERRO: {e}")
    for w in warnings:
        print(f"AVISO: {w}")
    blocks = len([k for k in doc if k != "root"]) if isinstance(doc, dict) else 0
    print(f"\n{blocks} blocos · {len(errors)} erros · {len(warnings)} avisos")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
