#!/usr/bin/env python3
"""Converte o contexto da loja entre o texto de trabalho (estrutura da seção 6 de references/contexto.md)
e o arquivo Word que o usuário guarda no projeto, `contexto-da-loja.docx`.

Uso (no sandbox de código do Claude ou do ChatGPT, ou em qualquer máquina com Python 3.8+):
    python3 <pasta-da-skill>/scripts/contexto_docx.py contexto.md -o <pasta-de-saida>/contexto-da-loja.docx
    python3 <pasta-da-skill>/scripts/contexto_docx.py --ler contexto-da-loja.docx [-o contexto.md]

O primeiro gera o Word (título, seções, rótulos em negrito, "(a confirmar)" em destaque, tabela de segmentos).
O segundo faz o caminho de volta: tira o texto de um .docx (o nosso, editado pelo usuário no Word ou no
Google Docs, ou um documento que ele escreveu) na mesma estrutura de texto, para você corrigir e gerar de novo.
Só biblioteca padrão e nenhum acesso à rede: funciona em sandbox sem internet e sem python-docx.
"""

import argparse
import datetime
import pathlib
import re
import sys
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

NOME_PADRAO = "contexto-da-loja.docx"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
FONTE = "Arial"
COR_TEXTO = "1F2328"
COR_APOIO = "6B7280"
COR_CONFIRMAR = "B45309"
COR_LINK = "0B62C4"

# ---------------------------------------------------------------- texto -> docx


def _attr(s):
    return escape(s, {'"': "&quot;"})


class Docx:
    def __init__(self):
        self.corpo = []
        self.links = []  # urls, na ordem dos r:id

    # --- trechos (runs)
    def _run(self, texto, negrito=False, italico=False, cor=None, mono=False, estilo=None):
        if not texto:
            return ""
        rpr = []
        if estilo:
            rpr.append(f'<w:rStyle w:val="{estilo}"/>')
        if mono:
            rpr.append('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>')
        if negrito:
            rpr.append("<w:b/><w:bCs/>")
        if italico:
            rpr.append("<w:i/><w:iCs/>")
        if cor:
            rpr.append(f'<w:color w:val="{cor}"/>')
        pr = f"<w:rPr>{''.join(rpr)}</w:rPr>" if rpr else ""
        return f'<w:r>{pr}<w:t xml:space="preserve">{escape(texto)}</w:t></w:r>'

    def _link(self, texto, url, **fmt):
        self.links.append(url)
        rid = f"rIdL{len(self.links)}"
        return f'<w:hyperlink r:id="{rid}" w:history="1">{self._run(texto, estilo="Hyperlink", **fmt)}</w:hyperlink>'

    INLINE = re.compile(
        r"(\*\*(?P<b>.+?)\*\*)"
        r"|(?<![\w*])\*(?P<i>[^*\s][^*]*?)\*(?![\w*])"
        r"|(?<!\w)_(?P<i2>[^_\s][^_]*?)_(?!\w)"
        r"|`(?P<c>[^`]+)`"
        r"|\[(?P<lt>[^\]]+)\]\((?P<lu>https?://[^)\s]+)\)"
        r"|(?P<url>https?://[^\s<>()\"'·]+)"
        r"|(?P<conf>\(a confirmar[^)]*\))"
    )

    def inline(self, texto, negrito=False, italico=False, cor=None):
        """Markdown curto dentro da linha: **negrito**, *itálico*, `código`, [texto](url), url solta, (a confirmar)."""
        out, pos = [], 0
        for m in self.INLINE.finditer(texto):
            out.append(self._run(texto[pos:m.start()], negrito, italico, cor))
            if m.group("b") is not None:
                out.append(self.inline(m.group("b"), True, italico, cor))
            elif m.group("i") is not None or m.group("i2") is not None:
                out.append(self.inline(m.group("i") or m.group("i2"), negrito, True, cor))
            elif m.group("c") is not None:
                out.append(self._run(m.group("c"), negrito, italico, cor, mono=True))
            elif m.group("lt") is not None:
                out.append(self._link(m.group("lt"), m.group("lu"), negrito=negrito, italico=italico))
            elif m.group("url") is not None:
                url = m.group("url")
                resto = ""
                while url and url[-1] in ".,;:!?":
                    resto = url[-1] + resto
                    url = url[:-1]
                out.append(self._link(url, url, negrito=negrito, italico=italico))
                out.append(self._run(resto, negrito, italico, cor))
            else:
                out.append(self._run(m.group("conf"), negrito, True, COR_CONFIRMAR))
            pos = m.end()
        out.append(self._run(texto[pos:], negrito, italico, cor))
        return "".join(out)

    # --- parágrafos
    def par(self, conteudo, estilo=None, extra=""):
        pr = f'<w:pStyle w:val="{estilo}"/>' if estilo else ""
        pr += extra
        self.corpo.append(f"<w:p>{f'<w:pPr>{pr}</w:pPr>' if pr else ''}{conteudo}</w:p>")

    def item(self, texto, nivel=0):
        """'- Rótulo: valor' vira marcador com o rótulo em negrito; o valor pode ficar vazio."""
        rotulo, valor = _separar_rotulo(texto)
        if rotulo is not None:
            conteudo = self.inline(rotulo, negrito=True) + (self._run(" ") + self.inline(valor) if valor else "")
        else:
            conteudo = self.inline(texto)
        self.par(conteudo, "ListParagraph", f'<w:numPr><w:ilvl w:val="{min(nivel, 2)}"/><w:numId w:val="1"/></w:numPr>')

    def tabela(self, linhas):
        ncol = max(len(l) for l in linhas)
        largura = 9638  # A4 com margens de 2 cm, em twips
        col = largura // ncol
        grade = "".join(f'<w:gridCol w:w="{col}"/>' for _ in range(ncol))
        xml = [
            "<w:tbl><w:tblPr>"
            f'<w:tblStyle w:val="TabelaContexto"/><w:tblW w:w="{largura}" w:type="dxa"/>'
            '<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
            'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
            f"</w:tblPr><w:tblGrid>{grade}</w:tblGrid>"
        ]
        for i, linha in enumerate(linhas):
            linha = linha + [""] * (ncol - len(linha))
            trpr = '<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' if i == 0 else "<w:trPr><w:cantSplit/></w:trPr>"
            xml.append(f"<w:tr>{trpr}")
            for cel in linha:
                sombra = '<w:shd w:val="clear" w:color="auto" w:fill="F3F4F6"/>' if i == 0 else ""
                conteudo = self.inline(cel, negrito=(i == 0))
                xml.append(
                    f'<w:tc><w:tcPr><w:tcW w:w="{col}" w:type="dxa"/>{sombra}</w:tcPr>'
                    f'<w:p><w:pPr><w:pStyle w:val="Celula"/></w:pPr>{conteudo}</w:p></w:tc>'
                )
            xml.append("</w:tr>")
        xml.append("</w:tbl>")
        self.corpo.append("".join(xml))
        self.par("", "Celula")  # respiro depois da tabela


def _separar_rotulo(texto):
    """Acha o primeiro ': ' fora de parênteses (ou ':' no fim). Rótulo longo demais não é rótulo."""
    prof = 0
    for i, ch in enumerate(texto):
        if ch in "([":
            prof += 1
        elif ch in ")]":
            prof = max(0, prof - 1)
        elif ch == ":" and prof == 0 and (i + 1 == len(texto) or texto[i + 1] == " "):
            rotulo = texto[: i + 1]
            if len(rotulo) > 260 or "http" in rotulo or rotulo.startswith(("**", "`")):
                return None, None
            return rotulo, texto[i + 1:].strip()
    return None, None


def _celulas(linha):
    linha = linha.strip()
    if linha.startswith("|"):
        linha = linha[1:]
    if linha.endswith("|"):
        linha = linha[:-1]
    return [c.strip() for c in linha.split("|")]


SEPARADOR = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def texto_para_docx(texto):
    d = Docx()
    linhas = texto.replace("\r\n", "\n").split("\n")
    titulo, nome_loja = None, None
    i = 0
    while i < len(linhas):
        bruta = linhas[i]
        s = bruta.strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):  # bloco de código: copia como está, em fonte fixa
            i += 1
            while i < len(linhas) and not linhas[i].strip().startswith("```"):
                d.par(d._run(linhas[i], mono=True), "Celula")
                i += 1
            i += 1
            continue
        if s.startswith("|"):
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                if not SEPARADOR.match(linhas[i].strip()):
                    bloco.append(_celulas(linhas[i]))
                i += 1
            d.tabela(bloco)
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            nivel = len(m.group(1))
            conteudo = m.group(2).strip()
            if nivel == 1 and titulo is None:
                titulo = conteudo
                d.par(d.inline(conteudo), "Title")
            else:
                d.par(d.inline(conteudo), {1: "Heading1", 2: "Heading1", 3: "Heading2", 4: "Heading3"}[nivel])
            i += 1
            continue
        if s.startswith(">"):
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith(">"):
                bloco.append(linhas[i].strip()[1:].strip())
                i += 1
            d.par(d.inline(" ".join(bloco)), "Aviso")
            continue
        m = re.match(r"^(\s*)[-*+]\s+(.*)$", bruta)
        if m and not re.match(r"^\s*[-*_](\s*[-*_]){2,}\s*$", bruta):
            nivel = len(m.group(1).replace("\t", "  ")) // 2
            texto_item = m.group(2)
            if texto_item.startswith("Nome da loja:"):
                nome_loja = texto_item.split(":", 1)[1].strip()
            d.item(texto_item, nivel)
            i += 1
            continue
        if re.match(r"^\s*[-*_](\s*[-*_]){2,}\s*$", bruta):  # linha horizontal
            i += 1
            continue
        if s.lower().startswith("criado em"):
            d.par(d.inline(s, cor=COR_APOIO), "Meta")
        else:
            d.par(d.inline(s))
        i += 1
    return d, titulo or "Contexto da loja", nome_loja


ESTILOS = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{W}">
<w:docDefaults>
<w:rPrDefault><w:rPr><w:rFonts w:ascii="{FONTE}" w:hAnsi="{FONTE}" w:eastAsia="{FONTE}" w:cs="{FONTE}"/>
<w:color w:val="{COR_TEXTO}"/><w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="pt-BR" w:eastAsia="pt-BR" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:after="160"/></w:pPr><w:rPr><w:b/><w:sz w:val="48"/><w:szCs w:val="48"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:keepLines/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="D1D5DB"/></w:pBdr>
<w:spacing w:before="360" w:after="140"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="240" w:after="100"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="25"/><w:szCs w:val="25"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="200" w:after="80"/><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:b/><w:sz w:val="23"/><w:szCs w:val="23"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:after="80"/><w:ind w:left="360" w:hanging="360"/></w:pPr></w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Aviso"><w:name w:val="Aviso"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="D1D5DB"/></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="F6F7F9"/>
<w:spacing w:before="60" w:after="200"/><w:ind w:left="170" w:right="170"/></w:pPr><w:rPr><w:color w:val="{COR_APOIO}"/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Meta"><w:name w:val="Meta"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:after="240"/></w:pPr><w:rPr><w:color w:val="{COR_APOIO}"/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Celula"><w:name w:val="Celula"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
<w:style w:type="character" w:default="1" w:styleId="DefaultParagraphFont"><w:name w:val="Default Paragraph Font"/><w:uiPriority w:val="1"/><w:semiHidden/></w:style>
<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/><w:basedOn w:val="DefaultParagraphFont"/><w:rPr><w:color w:val="{COR_LINK}"/><w:u w:val="single"/></w:rPr></w:style>
<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:semiHidden/>
<w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
<w:style w:type="table" w:customStyle="1" w:styleId="TabelaContexto"><w:name w:val="Tabela do contexto"/><w:basedOn w:val="TableNormal"/>
<w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/><w:left w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/>
<w:bottom w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/><w:right w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/>
<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/></w:tblBorders>
<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>"""

NUMERACAO = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="{W}">
<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>
<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="360" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="{FONTE}" w:hAnsi="{FONTE}"/><w:color w:val="9CA3AF"/></w:rPr></w:lvl>
<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="–"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="{FONTE}" w:hAnsi="{FONTE}"/><w:color w:val="9CA3AF"/></w:rPr></w:lvl>
<w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="·"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="1080" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="{FONTE}" w:hAnsi="{FONTE}"/><w:color w:val="9CA3AF"/></w:rPr></w:lvl>
</w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
</w:numbering>"""

TIPOS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>"""

RELS_RAIZ = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>"""

AJUSTES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="{W}"><w:defaultTabStop w:val="720"/><w:characterSpacingControl w:val="doNotCompress"/>
<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>"""


def montar_docx(d, titulo, nome_loja, destino):
    agora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    titulo_doc = f"{titulo} · {nome_loja}" if nome_loja else titulo
    rodape_txt = escape(titulo_doc)
    documento = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>{"".join(d.corpo)}'
        '<w:sectPr><w:footerReference w:type="default" r:id="rIdRodape"/>'
        '<w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/>'
        "</w:sectPr></w:body></w:document>"
    )
    rodape = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:ftr xmlns:w="{W}">'
        f'<w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:rPr><w:color w:val="9CA3AF"/><w:sz w:val="16"/></w:rPr>'
        f'<w:t xml:space="preserve">{rodape_txt} · página </w:t></w:r>'
        '<w:r><w:rPr><w:color w:val="9CA3AF"/><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:rPr><w:color w:val="9CA3AF"/><w:sz w:val="16"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
        '<w:r><w:rPr><w:color w:val="9CA3AF"/><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
        '<w:r><w:rPr><w:color w:val="9CA3AF"/><w:sz w:val="16"/></w:rPr><w:t>1</w:t></w:r>'
        '<w:r><w:rPr><w:color w:val="9CA3AF"/><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>'
        "</w:p></w:ftr>"
    )
    rels = [
        '<Relationship Id="rIdEstilos" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
        '<Relationship Id="rIdNum" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>',
        '<Relationship Id="rIdAjustes" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
        '<Relationship Id="rIdRodape" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>',
    ]
    for n, url in enumerate(d.links, 1):
        rels.append(
            f'<Relationship Id="rIdL{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" '
            f'Target="{_attr(url)}" TargetMode="External"/>'
        )
    rels_doc = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(rels) + "</Relationships>"
    )
    core = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f"<dc:title>{escape(titulo_doc)}</dc:title><dc:creator>Adstart</dc:creator><dc:language>pt-BR</dc:language>"
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{agora}</dcterms:created>'
        f'<dcterms:modified xsi:type="dcterms:W3CDTF">{agora}</dcterms:modified></cp:coreProperties>'
    )
    app = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        "<Application>Adstart</Application></Properties>"
    )
    tipos = TIPOS.replace(
        "</Types>",
        '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>',
    )
    partes = {
        "[Content_Types].xml": tipos,
        "_rels/.rels": RELS_RAIZ,
        "docProps/core.xml": core,
        "docProps/app.xml": app,
        "word/document.xml": documento,
        "word/styles.xml": ESTILOS,
        "word/numbering.xml": NUMERACAO,
        "word/settings.xml": AJUSTES,
        "word/footer1.xml": rodape,
        "word/_rels/document.xml.rels": rels_doc,
    }
    for nome, xml in partes.items():  # confere que todo XML está bem formado antes de gravar
        try:
            ET.fromstring(xml.encode("utf-8"))
        except ET.ParseError as e:
            raise SystemExit(f"ERRO interno: {nome} ficou mal formado ({e}).")
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, xml in partes.items():
            z.writestr(nome, xml)


# ---------------------------------------------------------------- docx -> texto


def _q(tag):
    p, t = tag.split(":")
    return "{%s}%s" % ({"w": W, "r": R}[p], t)


def _texto_run(el):
    partes = []
    for n in el.iter():
        if n.tag == _q("w:t"):
            partes.append(n.text or "")
        elif n.tag in (_q("w:tab"),):
            partes.append("\t")
        elif n.tag in (_q("w:br"), _q("w:cr")):
            partes.append(" ")
        elif n.tag == _q("w:noBreakHyphen"):
            partes.append("-")
    return "".join(partes)


def _texto_par(p, links):
    partes = []
    for filho in p:
        if filho.tag == _q("w:r"):
            partes.append(_texto_run(filho))
        elif filho.tag == _q("w:hyperlink"):
            texto = _texto_run(filho)
            url = links.get(filho.get(_q("r:id")), "")
            if url and texto.strip() and texto.strip() != url and not url.startswith("mailto:"):
                partes.append(f"[{texto}]({url})")
            else:
                partes.append(texto)
        elif filho.tag in (_q("w:ins"), _q("w:smartTag"), _q("w:sdt"), _q("w:fldSimple")):
            partes.append(_texto_par(filho, links) if filho.tag != _q("w:sdt") else _texto_run(filho))
        # w:del (texto apagado no controle de alterações) fica de fora
    return re.sub(r"[  ]+", " ", "".join(partes)).strip()


def _nome_estilos(z):
    nomes = {}
    try:
        raiz = ET.fromstring(z.read("word/styles.xml"))
    except KeyError:
        return nomes
    for st in raiz.findall(_q("w:style")):
        nome = st.find(_q("w:name"))
        nomes[st.get(_q("w:styleId"))] = (nome.get(_q("w:val")) if nome is not None else "").lower()
    return nomes


def _formatos_lista(z):
    """(numId, ilvl) -> 'bullet' | 'decimal' | ..."""
    try:
        raiz = ET.fromstring(z.read("word/numbering.xml"))
    except KeyError:
        return {}
    abstratos = {}
    for a in raiz.findall(_q("w:abstractNum")):
        niveis = {}
        for lvl in a.findall(_q("w:lvl")):
            fmt = lvl.find(_q("w:numFmt"))
            niveis[lvl.get(_q("w:ilvl"))] = fmt.get(_q("w:val")) if fmt is not None else "bullet"
        abstratos[a.get(_q("w:abstractNumId"))] = niveis
    out = {}
    for n in raiz.findall(_q("w:num")):
        a = n.find(_q("w:abstractNumId"))
        for ilvl, fmt in abstratos.get(a.get(_q("w:val")) if a is not None else None, {}).items():
            out[(n.get(_q("w:numId")), ilvl)] = fmt
    return out


def _nivel_titulo(nome, style_id):
    alvo = f"{nome} {style_id or ''}".lower()
    if re.search(r"\b(title|t[ií]tulo)\b(?!\s*\d)", alvo) and not re.search(r"(heading|t[ií]tulo)\s*\d", alvo):
        return 0
    m = re.search(r"(heading|t[ií]tulo|ttulo)\s*(\d)", alvo)
    return int(m.group(2)) if m else None


def docx_para_texto(caminho):
    with zipfile.ZipFile(caminho) as z:
        corpo = ET.fromstring(z.read("word/document.xml")).find(_q("w:body"))
        nomes = _nome_estilos(z)
        formatos = _formatos_lista(z)
        links = {}
        try:
            for rel in ET.fromstring(z.read("word/_rels/document.xml.rels")):
                if rel.get("TargetMode") == "External":
                    links[rel.get("Id")] = rel.get("Target")
        except KeyError:
            pass

    saida, contadores = [], {}

    def bloco(linha, antes=False):
        if antes and saida and saida[-1] != "":
            saida.append("")
        saida.append(linha)

    for el in corpo:
        if el.tag == _q("w:p"):
            ppr = el.find(_q("w:pPr"))
            style_id = None
            num = None
            if ppr is not None:
                ps = ppr.find(_q("w:pStyle"))
                style_id = ps.get(_q("w:val")) if ps is not None else None
                np_ = ppr.find(_q("w:numPr"))
                if np_ is not None:
                    il, ni = np_.find(_q("w:ilvl")), np_.find(_q("w:numId"))
                    num = (ni.get(_q("w:val")) if ni is not None else "0", il.get(_q("w:val")) if il is not None else "0")
            texto = _texto_par(el, links)
            if not texto:
                continue
            # marcador digitado à mão ("• item", "1\titem") em documento sem lista de verdade
            texto = re.sub(r"^[•◦▪‣]\s*", "- ", texto)
            texto = re.sub(r"^(\d{1,2})\t", r"\1. ", texto)
            nome = nomes.get(style_id, "")
            nivel_t = _nivel_titulo(nome, style_id)
            if nivel_t == 0:
                bloco("# " + texto, antes=True)
                saida.append("")
            elif nivel_t:
                bloco("#" * min(nivel_t + 1, 4) + " " + texto, antes=True)
            elif style_id == "Aviso" or "quote" in nome or "citação" in nome:
                bloco("> " + texto, antes=True)
                saida.append("")
            elif num is not None and num[0] != "0":
                fmt = formatos.get(num, "bullet")
                recuo = "  " * int(num[1] or 0)
                if fmt in ("bullet", "none"):
                    bloco(f"{recuo}- {texto}")
                else:
                    chave = num
                    contadores[chave] = contadores.get(chave, 0) + 1
                    bloco(f"{recuo}{contadores[chave]}. {texto}")
            else:
                bloco(texto, antes=bool(saida and not saida[-1].startswith(("-", "#"))))
        elif el.tag == _q("w:tbl"):
            linhas = []
            for tr in el.findall(_q("w:tr")):
                cels = []
                for tc in tr.findall(_q("w:tc")):
                    cels.append(" ".join(_texto_par(p, links) for p in tc.iter(_q("w:p"))).strip().replace("|", "/"))
                linhas.append(cels)
            if not linhas:
                continue
            ncol = max(len(l) for l in linhas)
            bloco("", antes=False)
            for n, l in enumerate(linhas):
                l = l + [""] * (ncol - len(l))
                saida.append("|" + "|".join(f" {c} " if c else " " for c in l) + "|")
                if n == 0:
                    saida.append("|" + "---|" * ncol)
            saida.append("")
    texto = "\n".join(saida)
    texto = re.sub(r"\n{3,}", "\n\n", texto).strip() + "\n"
    # linhas de seção (##) com uma linha em branco antes e nenhuma depois, como na estrutura da seção 6
    texto = re.sub(r"\n+(#{2,4} [^\n]+)\n+", r"\n\n\1\n", texto)
    return texto


# ---------------------------------------------------------------- linha de comando


def main(argv=None):
    ap = argparse.ArgumentParser(description="Contexto da loja: texto (.md/.txt) -> Word (.docx) e de volta (--ler).")
    ap.add_argument("entrada", help="arquivo de texto do contexto, ou o .docx com --ler")
    ap.add_argument("-o", "--saida", help=f"arquivo de saída (padrão: {NOME_PADRAO} na pasta atual; com --ler, a tela)")
    ap.add_argument("--ler", action="store_true", help="tira o texto de um .docx na estrutura do contexto")
    a = ap.parse_args(argv)

    origem = pathlib.Path(a.entrada)
    if not origem.exists():
        print(f"ERRO: não achei {origem}.")
        return 2

    if a.ler or origem.suffix.lower() == ".docx":
        try:
            texto = docx_para_texto(origem)
        except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
            print(f"ERRO: {origem} não parece um .docx válido ({e}).")
            return 2
        if a.saida:
            pathlib.Path(a.saida).write_text(texto, encoding="utf-8")
            print(f"OK: texto em {a.saida}")
        else:
            sys.stdout.write(texto)
        return 0

    texto = origem.read_text(encoding="utf-8-sig")
    d, titulo, nome_loja = texto_para_docx(texto)
    saida = pathlib.Path(a.saida) if a.saida else pathlib.Path.cwd() / NOME_PADRAO
    if saida.suffix.lower() != ".docx":
        saida = saida.with_suffix(".docx")
    try:
        saida.parent.mkdir(parents=True, exist_ok=True)
        montar_docx(d, titulo, nome_loja, saida)
    except OSError as e:
        print(
            f"ERRO: não consegui gravar {saida} ({e.strerror}). Use -o com uma pasta gravável, ex.: "
            f"-o /mnt/user-data/outputs/{NOME_PADRAO} (Claude) ou -o /mnt/data/{NOME_PADRAO} (ChatGPT)."
        )
        return 2
    vazios = len(re.findall(r"^\s*[-*+]\s+[^\n]*:\s*$", texto, re.M))
    confirmar = sum(l.count("(a confirmar") for l in texto.splitlines() if not l.lstrip().startswith(">"))
    print(f"OK: {saida} ({len(d.corpo)} parágrafos e tabelas; {confirmar} '(a confirmar)'; {vazios} campos em branco)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
