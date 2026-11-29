#!/usr/bin/env python3
"""Indicadores de atendimento a partir de uma exportação de tickets ou conversas (skill adstart-cx-review).

Só biblioteca padrão. Rode com `python3 -I` e com o arquivo numa pasta própria (dado não confiável):

    python3 -I analyze_tickets.py tickets.csv --out analysis --hours 9-18 --days 1-6 [--map map.json]
        [--orders N] [--cost-per-contact 12] [--sample-per-agent 8] [--tz -3] [--mask-agents]

Saídas em --out: metrics.json, metrics.md, normalized.csv (mascarado), qa-amostra.csv.
Colunas canônicas (aliases abaixo; map.json sobrescreve): ticket_id, channel, opened_at, first_response_at,
resolved_at, handled_by, agent, reason, subject, first_message, csat, reopened, escalated, messages_count, customer.
"""
import argparse
import csv
import hashlib
import json
import os
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta

# ----------------------------------------------------------------------------- utilidades

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").strip().lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


ALIASES = {
    "ticket_id": ["ticket_id", "id", "ticket", "numero", "nº", "n°", "ticket id", "ticket_number", "conversation_id", "chat_id", "protocolo", "ticket number"],
    "channel": ["channel", "canal", "source", "origem", "via", "meio", "canal de origem"],
    "opened_at": ["opened_at", "created_at", "created at", "criado em", "data de abertura", "abertura", "created", "created time", "create date", "data_criacao", "data de criacao", "inicio", "início", "data"],
    "first_response_at": ["first_response_at", "first_reply_at", "primeira resposta", "primeira_resposta", "first response", "first reply", "primeira resposta em", "data primeira resposta", "first response at"],
    "resolved_at": ["resolved_at", "solved_at", "solved at", "resolved", "resolvido em", "resolvido", "resolucao", "data de resolucao", "closed_at", "closed at", "fechado em", "close date", "closed time", "resolved time", "encerrado em", "fim"],
    "handled_by": ["handled_by", "atendido por", "tipo de atendimento", "atendimento", "handler", "atendido_por"],
    "agent": ["agent", "agente", "atendente", "assignee", "responsavel", "owner", "ticket owner", "operador", "usuario responsavel", "assigned to"],
    "reason": ["reason", "motivo", "tag", "tags", "categoria", "category", "tipo", "type", "ticket type", "classificacao", "assunto categoria", "intent", "intencao"],
    "subject": ["subject", "assunto", "titulo", "ticket name", "title"],
    "first_message": ["first_message", "primeira mensagem", "primeira_mensagem", "descricao", "description", "mensagem", "message", "body", "texto", "conteudo", "comment", "first comment"],
    "csat": ["csat", "satisfaction", "satisfacao", "avaliacao", "nota", "rating", "score", "satisfaction score", "customer satisfaction", "nota do atendimento", "avaliacao do cliente"],
    "reopened": ["reopened", "reaberto", "reabertura", "reopen", "reopens", "reaberturas", "reopened count"],
    "escalated": ["escalated", "transbordo", "transbordado", "escalado", "handoff", "transferido", "transferred", "escalation", "transferido para"],
    "messages_count": ["messages_count", "mensagens", "qtd mensagens", "replies", "message_count", "interacoes", "comments", "n mensagens", "numero de mensagens"],
    "customer": ["customer", "cliente", "requester", "solicitante", "email", "e-mail", "phone", "telefone", "contact", "contato", "customer_id", "requester email", "e-mail do solicitante"],
}

DATE_FORMATS = [
    "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
    "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%d/%m/%y %H:%M:%S", "%d/%m/%y %H:%M", "%d/%m/%y",
    "%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M", "%d-%m-%Y", "%m/%d/%Y %H:%M:%S", "%m/%d/%Y %H:%M", "%m/%d/%Y",
]
OFFSET_RE = re.compile(r"^(.*?)([+-]\d{2}:?\d{2})$")
FRAC_RE = re.compile(r"(\.\d{6})\d+")


def parse_dt(value, tz_hours):
    v = (value or "").strip()
    if not v or v in ("\\N", "null", "None", "-", "NULL"):
        return None
    utc = v.endswith("Z")
    v = v.rstrip("Z")
    v = FRAC_RE.sub(r"\1", v)
    off = None
    m = OFFSET_RE.match(v)
    if m and ("T" in v or " " in v) and len(m.group(1)) >= 10:
        v, off = m.group(1), m.group(2)
    dt = None
    for fmt in DATE_FORMATS:
        try:
            dt = datetime.strptime(v, fmt)
            break
        except ValueError:
            continue
    if dt is None:
        return None
    if utc or off:
        if off:
            sign = 1 if off[0] == "+" else -1
            hh, mm = int(off[1:3]), int(off[-2:])
            dt = dt - sign * timedelta(hours=hh, minutes=mm)
        dt = dt + timedelta(hours=tz_hours)
    return dt


def minutes(a, b):
    if a is None or b is None or b < a:
        return None
    return (b - a).total_seconds() / 60.0


def business_minutes(start, end, h0, h1, days):
    """Minutos úteis entre start e end dentro de [h0, h1) nos dias `days` (weekday 0..6)."""
    if start is None or end is None or end <= start:
        return None
    total = 0.0
    cur = start
    while cur < end:
        if cur.weekday() in days:
            ds = cur.replace(hour=h0, minute=0, second=0, microsecond=0)
            de = cur.replace(hour=h1, minute=0, second=0, microsecond=0) if h1 < 24 else (cur.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1))
            s, e = max(cur, ds), min(end, de)
            if e > s:
                total += (e - s).total_seconds() / 60.0
        cur = (cur + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return total


def in_hours(dt, h0, h1, days):
    return dt is not None and dt.weekday() in days and h0 <= dt.hour < h1


def pct(values, p):
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None
    k = max(0, min(len(vals) - 1, int(round(p / 100.0 * len(vals) + 0.5)) - 1))
    return vals[k]


def mean(values):
    vals = [v for v in values if v is not None]
    return statistics.mean(vals) if vals else None


def truthy(v):
    s = norm(v)
    if not s or s in ("0", "false", "nao", "no", "n", "none", "null", "-", "\\n"):
        return False
    if s in ("1", "true", "sim", "yes", "y", "x", "s"):
        return True
    try:
        return float(s.replace(",", ".")) > 0
    except ValueError:
        return True  # texto não vazio (ex.: nome de quem recebeu o transbordo)


# ----------------------------------------------------------------------------- taxonomia (ver references/taxonomia-motivos.md)

TAXONOMY = [
    ("PE3", "pedido_entrega", "Extravio ou consta entregue", "pos", "nao", ["extravi", "consta entregue", "consta como entregue", "nao recebi", "nunca chegou", "perdido", "roubado", "sumiu"]),
    ("PE2", "pedido_entrega", "Atraso na entrega", "pos", "parcial", ["atras", "passou do prazo", "ainda nao chegou", "fora do prazo", "demorando", "ta demorando", "esta demorando", "ja era pra ter chegado"]),
    ("PE4", "pedido_entrega", "Alteracao de pedido ou endereco", "pos", "parcial", ["alterar endereco", "mudar endereco", "trocar endereco", "alterar o pedido", "mudar o pedido", "endereco errado", "corrigir endereco"]),
    ("PE5", "pedido_entrega", "Nota fiscal e comprovantes", "pos", "sim", ["nota fiscal", "nf-e", "nfe", "danfe", "comprovante", "segunda via da nota"]),
    ("PE6", "pedido_entrega", "Pedido pago aguardando aprovacao", "pos", "sim", ["aguardando pagamento", "aguardando aprovacao", "pagamento em analise", "em analise", "nao aprovou", "ja paguei", "paguei e"]),
    ("PE1", "pedido_entrega", "Status do pedido (dentro do prazo)", "pos", "sim", ["cade meu pedido", "cade o pedido", "onde esta meu pedido", "onde esta o pedido", "status do pedido", "status do meu pedido", "rastreio", "rastrear", "rastreamento", "codigo de rastreio", "previsao de entrega", "quando chega", "ja foi enviado", "foi postado", "foi enviado", "andamento do pedido", "status do meu pedido"]),
    ("TD3", "troca_devolucao", "Defeito, avaria ou produto errado", "pos", "nao", ["defeito", "defeituoso", "quebrado", "quebrou", "rasgado", "rasgou", "avaria", "avariado", "amassado", "veio errado", "produto errado", "item errado", "faltando", "faltou", "incompleto", "manchado", "veio com defeito"]),
    ("TD4", "troca_devolucao", "Garantia e assistencia", "pos", "parcial", ["garantia", "assistencia", "parou de funcionar", "conserto"]),
    ("TD2", "troca_devolucao", "Devolucao e reembolso", "pos", "parcial", ["devolu", "devolver", "reembolso", "estorno", "meu dinheiro", "dinheiro de volta", "cancelar o pedido", "cancelar pedido", "quero cancelar", "cancelamento"]),
    ("TD1", "troca_devolucao", "Troca por escolha errada ou arrependimento", "pos", "parcial", ["troca", "trocar", "nao serviu", "nao coube", "modelo errado", "voltagem errada", "ficou grande", "ficou pequeno", "ficou apertado", "arrependimento", "quero outro"]),
    ("PF2", "pagamento", "Cobranca indevida ou estorno pendente", "pos", "nao", ["cobranca indevida", "cobrado duas vezes", "cobrou duas", "cobraram duas", "duplicad", "estorno nao caiu", "nao recebi o estorno", "cobranca duplicada"]),
    ("PF3", "pagamento", "Pix ou boleto expirado, segunda via", "pre", "sim", ["boleto venceu", "boleto vencido", "pix expirou", "pix venceu", "gerar outro boleto", "segunda via do boleto", "novo pix", "outro pix", "boleto"]),
    ("PF1", "pagamento", "Pagamento recusado ou checkout", "pre", "parcial", ["recusado", "recusou", "nao consigo pagar", "nao consigo finalizar", "nao consigo comprar", "erro no pagamento", "cartao nao passa", "pagamento negado", "nao aceita meu cartao", "erro ao pagar", "nao finaliza"]),
    ("PV5", "pre_venda", "Cupom e promocao", "pre", "sim", ["cupom", "cupom nao funciona", "cupom invalido", "cupom nao aplica", "cupom expirado", "desconto", "promocao", "oferta", "cashback", "codigo promocional", "black friday", "liquidacao", "vale com"]),
    ("PV2", "pre_venda", "Escolha de tamanho, medida ou modelo", "pre", "sim", ["tamanho", "medida", "caimento", "veste", "numeracao", "qual tamanho", "tabela de medidas", "fica grande", "fica pequeno", "qual modelo", "qual escolher", "voltagem", "bivolt", "dimensoes", "capacidade"]),
    ("PV3", "pre_venda", "Frete e prazo antes da compra", "pre", "sim", ["frete", "prazo de entrega", "entrega para", "entregam em", "entregam para", "quanto fica a entrega", "frete gratis", "chega em quantos dias", "prazo para"]),
    ("PV4", "pre_venda", "Pagamento e parcelamento", "pre", "sim", ["parcel", "em quantas vezes", "quantas vezes", "aceita pix", "aceita cartao", "formas de pagamento", "sem juros", "boleto parcelado", "pagar no pix"]),
    ("PV6", "pre_venda", "Confianca e institucional", "pre", "parcial", ["confiavel", "e seguro", "seguro comprar", "golpe", "cnpj", "loja fisica", "endereco da loja", "onde fica a loja", "horario de funcionamento", "horario de atendimento", "que horas"]),
    ("PV7", "pre_venda", "Pedido assistido pelo atendimento", "pre", "nao", ["quero comprar", "fazer o pedido", "fazer um pedido", "finalizar a compra", "me ajuda a comprar", "monta o pedido", "orcamento", "comprar pelo whatsapp", "como compro"]),
    ("PV1", "pre_venda", "Disponibilidade e informacao de produto", "pre", "parcial", ["tem em estoque", "tem estoque", "tem na cor", "tem na ", "disponivel", "disponibilidade", "quando volta", "reposicao", "vai repor", "composicao", "material", "diferenca entre", "e original", "serve para", "compativel", "qual a cor", "tem no tamanho"]),
    ("CD1", "conta", "Login, senha e cadastro", "pre", "sim", ["senha", "login", "entrar na conta", "cadastro", "cadastrar", "nao consigo acessar", "minha conta", "acessar a conta"]),
    ("CD2", "conta", "Dados pessoais e LGPD", "pos", "nao", ["lgpd", "excluir meus dados", "apagar meus dados", "meus dados", "privacidade", "de onde tiraram meu"]),
    ("MC1", "marketing", "Descadastro ou reclamacao de mensagem", "pos", "sim", ["parem de mandar", "para de mandar", "descadastr", "nao quero receber", "nao quero mais receber", "cancelar inscricao", "sair da lista", "me tira", "me tirem", "spam", "remover meu numero", "remover meu email"]),
    ("MC2", "marketing", "Mensagem automatica ou fora de horario", "ruido", "ruido", ["mensagem automatica", "resposta automatica", "fora do horario", "estamos fora", "retornaremos", "auto-reply", "autoreply", "nao monitorada", "this is an automatic", "automatic reply", "out of office"]),
    ("MC3", "marketing", "Fornecedor, parceria ou spam", "ruido", "ruido", ["parceria", "fornecedor", "proposta comercial", "divulgacao", "influenc", "publi ", "permuta", "representante comercial"]),
    ("RO1", "reclamacao", "Reclamacao formal e orgaos", "pos", "nao", ["reclame aqui", "procon", "advogado", "processar", "processo judicial", "juizado", "absurdo", "vergonha", "pessimo", "nunca mais", "descaso", "enganad"]),
    ("RO2", "reclamacao", "Elogio e feedback", "pos", "nao", ["parabens", "adorei", "amei", "obrigad", "excelente", "muito bom", "otimo atendimento", "recomendo"]),
]
TAX_BY_CODE = {t[0]: t for t in TAXONOMY}
TAX_KW = [(t[0], [norm(k) for k in t[5]]) for t in TAXONOMY]
AVOID_HOW = {"PE1": "comunicacao_proativa", "PE2": "comunicacao_proativa", "PE5": "transacional", "PE6": "transacional", "PF3": "transacional",
             "TD1": "autosservico", "TD2": "autosservico", "PE4": "autosservico", "CD1": "autosservico",
             "PV1": "site_pdp", "PV2": "site_pdp", "PV3": "site_pdp", "PV4": "site_pdp", "PV6": "site_pdp", "PF1": "site_pdp",
             "PV5": "sincronizacao_crm", "MC1": "frequencia_crm",
             "PE3": "origem", "TD3": "origem", "TD4": "origem", "PF2": "origem", "RO1": "origem", "CD2": "origem"}
SPECIFIC_ORDER = {code: i for i, (code, _) in enumerate(TAX_KW)}


def classify(subject, message):
    s, m = norm(subject), norm(message)
    best, best_score = None, 0
    for code, kws in TAX_KW:
        score = sum(2 * s.count(k) + m.count(k) for k in kws)
        if score > best_score or (score == best_score and score > 0 and SPECIFIC_ORDER[code] < SPECIFIC_ORDER[best]):
            best, best_score = code, score
    return best if best_score > 0 else "OU"


def map_tag(tag):
    """Mapeia a tag do helpdesk para um código: código explícito (ex.: 'PE1'), ou palavras-chave da própria tag."""
    t = norm(tag)
    if not t:
        return None
    m = re.match(r"^(pv|pe|td|pf|cd|mc|ro)([1-7])\b", t)
    if m:
        return (m.group(1) + m.group(2)).upper()
    code = classify(tag, "")
    return code if code != "OU" else None


BOT_RE = re.compile(r"(^|[^a-z])(ia|bot|ai|assistente|assistant|robo|automat|virtual|cortex|chatbot|agente virtual)([^a-z]|$)")


def norm_handler(hb, agent):
    s, a = norm(hb), norm(agent)
    if s:
        if re.search(r"mist|hibrid|ambos|ia\+|transbord|ia e humano", s):
            return "misto"
        if BOT_RE.search(s):
            return "ia"
        if re.search(r"human|atendente|agente|agent|pessoa|manual|operador", s):
            return "humano"
    if a and BOT_RE.search(a):
        return "ia"
    if a:
        return "humano"
    return "desconhecido"


CSAT_TEXT = {"otimo": 5, "excelente": 5, "muito bom": 5, "bom": 4, "good": 4, "satisfeito": 5, "sim": 5, "yes": 5, "regular": 3, "neutro": 3,
             "ruim": 2, "bad": 2, "pessimo": 1, "muito ruim": 1, "insatisfeito": 1, "nao": 1, "no": 1, "offered": None, "good_with_comment": 4, "bad_with_comment": 2}


def parse_csat(v):
    s = norm(v)
    if not s:
        return None
    if s in CSAT_TEXT:
        return CSAT_TEXT[s]
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
CPF_RE = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
PHONE_RE = re.compile(r"(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b")
LONGNUM_RE = re.compile(r"\b\d{6,}\b")


def mask(text):
    t = text or ""
    t = EMAIL_RE.sub("[email]", t)
    t = CPF_RE.sub("[cpf]", t)
    t = PHONE_RE.sub("[tel]", t)
    t = LONGNUM_RE.sub("[num]", t)
    return t


def pseudonym(v):
    s = norm(v)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:10] if s else ""


# ----------------------------------------------------------------------------- leitura

def read_rows(path):
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        sample = f.read(20000)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        rows = [r for r in reader]
        headers = reader.fieldnames or []
    return headers, rows


def resolve_columns(headers, mapping):
    found, by_norm = {}, {norm(h): h for h in headers}
    for canon, src in (mapping or {}).items():
        if src in headers:
            found[canon] = src
    for canon, aliases in ALIASES.items():
        if canon in found:
            continue
        for a in aliases:
            if norm(a) in by_norm:
                found[canon] = by_norm[norm(a)]
                break
    return found


def normalize(rows, cols, args):
    h0, h1 = args.hours
    days = args.days
    out = []
    g = lambda r, c: (r.get(cols[c]) if c in cols else None) or ""
    for i, r in enumerate(rows, 1):
        opened = parse_dt(g(r, "opened_at"), args.tz)
        first = parse_dt(g(r, "first_response_at"), args.tz)
        resolved = parse_dt(g(r, "resolved_at"), args.tz)
        agent = g(r, "agent").strip()
        handled = norm_handler(g(r, "handled_by"), agent)
        tag_code = map_tag(g(r, "reason")) if "reason" in cols else None
        kw_code = classify(g(r, "subject"), g(r, "first_message")) if ("subject" in cols or "first_message" in cols) else "OU"
        code = tag_code or kw_code
        tax = TAX_BY_CODE.get(code)
        escalated = truthy(g(r, "escalated")) if "escalated" in cols else False
        if handled == "misto":
            escalated = True
        mc = g(r, "messages_count").strip()
        try:
            mc = int(float(mc.replace(",", "."))) if mc else None
        except ValueError:
            mc = None
        out.append({
            "ticket_id": g(r, "ticket_id").strip() or str(i),
            "channel": norm(g(r, "channel")) or "desconhecido",
            "opened_at": opened, "first_response_at": first, "resolved_at": resolved,
            "handled_by": handled, "agent": agent if handled != "ia" else (agent or "IA"),
            "reason_code": code, "reason": tax[2] if tax else "Outros", "group": tax[1] if tax else "outros",
            "pre_pos": tax[3] if tax else "indefinido", "avoidable": tax[4] if tax else "nao",
            "avoid_how": AVOID_HOW.get(code, "" if code == "OU" else "—"),
            "classified_by": "tag" if tag_code else ("palavra-chave" if kw_code != "OU" else "nenhum"),
            "subject": mask(g(r, "subject"))[:200], "first_message": mask(g(r, "first_message"))[:400],
            "csat": parse_csat(g(r, "csat")) if "csat" in cols else None,
            "reopened": truthy(g(r, "reopened")) if "reopened" in cols else None,
            "escalated": escalated, "messages_count": mc,
            "customer": pseudonym(g(r, "customer")) if "customer" in cols else "",
            "frt_min": minutes(opened, first), "frt_business_min": business_minutes(opened, first, h0, h1, days),
            "tmr_h": (minutes(opened, resolved) / 60.0) if minutes(opened, resolved) is not None else None,
            "in_hours": in_hours(opened, h0, h1, days) if opened else None,
        })
    return out


# ----------------------------------------------------------------------------- métricas

def csat_scale(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    mx = max(vals)
    return 5 if mx <= 5 else (10 if mx <= 10 else 100)


def csat_block(values):
    vals = [v for v in values if v is not None]
    scale = csat_scale(vals)
    if not vals:
        return {"n": 0, "satisfeitos_pct": None, "media": None, "escala": None}
    thr = {5: 4, 10: 8, 100: 80}[scale]
    return {"n": len(vals), "satisfeitos_pct": 100.0 * sum(1 for v in vals if v >= thr) / len(vals), "media": statistics.mean(vals), "escala": scale}


def compute(t, args, cols):
    noise = [x for x in t if x["pre_pos"] == "ruido"]
    base = [x for x in t if x["pre_pos"] != "ruido"]
    n = len(base)
    m = {"linhas": len(t), "contatos": n, "ruido": len(noise), "colunas_encontradas": cols, "colunas_ausentes": [c for c in ALIASES if c not in cols], "periodo": None, "nao_disponivel": []}
    opened = [x["opened_at"] for x in base if x["opened_at"]]
    if opened:
        m["periodo"] = {"inicio": min(opened).isoformat(), "fim": max(opened).isoformat(), "dias": max(1, (max(opened) - min(opened)).days + 1), "sem_data": n - len(opened)}
    else:
        m["nao_disponivel"].append("tudo que depende de data: coluna opened_at ausente ou ilegível")
    days_in_period = (m["periodo"] or {}).get("dias", 30)
    scale30 = 30.0 / days_in_period

    # volume e mix
    m["taxa_de_contato_pct"] = (100.0 * n / args.orders) if args.orders else None
    if not args.orders:
        m["nao_disponivel"].append("taxa de contato: passe --orders com os pedidos aprovados do período")
    m["por_canal"] = dict(Counter(x["channel"] for x in base).most_common())
    reasons = Counter(x["reason_code"] for x in base)
    acc, pareto = 0, []
    for code, c in reasons.most_common():
        acc += c
        tax = TAX_BY_CODE.get(code)
        pareto.append({"codigo": code, "motivo": tax[2] if tax else "Outros", "contatos": c, "pct": 100.0 * c / n if n else 0, "acumulado_pct": 100.0 * acc / n if n else 0,
                       "evitavel": tax[4] if tax else "nao", "como_evitar": AVOID_HOW.get(code, ""), "pre_pos": tax[3] if tax else "indefinido"})
    m["motivos"] = pareto
    m["classificacao"] = dict(Counter(x["classified_by"] for x in base))
    if not any(c in cols for c in ("reason", "subject", "first_message")):
        m["nao_disponivel"].append("motivos: sem coluna de tag, assunto ou primeira mensagem")
    ev = sum(1.0 if x["avoidable"] == "sim" else 0.5 if x["avoidable"] == "parcial" else 0.0 for x in base)
    m["evitaveis_pct"] = 100.0 * ev / n if n else None
    m["evitaveis_por_tipo"] = dict(Counter(x["avoid_how"] for x in base if x["avoidable"] in ("sim", "parcial")).most_common())
    m["wismo_pct"] = 100.0 * sum(1 for x in base if x["reason_code"] in ("PE1", "PE2")) / n if n else None
    m["pre_venda_pct"] = 100.0 * sum(1 for x in base if x["pre_pos"] == "pre") / n if n else None
    m["pos_venda_pct"] = 100.0 * sum(1 for x in base if x["pre_pos"] == "pos") / n if n else None
    with_hours = [x for x in base if x["in_hours"] is not None]
    m["fora_do_horario_pct"] = 100.0 * sum(1 for x in with_hours if not x["in_hours"]) / len(with_hours) if with_hours else None
    m["por_dia_semana"] = {d: 0 for d in ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]}
    m["por_hora"] = {h: 0 for h in range(24)}
    for x in base:
        if x["opened_at"]:
            m["por_dia_semana"][["seg", "ter", "qua", "qui", "sex", "sab", "dom"][x["opened_at"].weekday()]] += 1
            m["por_hora"][x["opened_at"].hour] += 1

    # repetidos
    rep = 0
    if "customer" in cols:
        by_cust = defaultdict(list)
        for x in base:
            if x["customer"] and x["opened_at"]:
                by_cust[x["customer"]].append(x)
        for lst in by_cust.values():
            lst.sort(key=lambda x: x["opened_at"])
            for i in range(1, len(lst)):
                prev = [p for p in lst[:i] if p["reason_code"] == lst[i]["reason_code"] and (lst[i]["opened_at"] - p["opened_at"]).days <= 7]
                if prev:
                    lst[i]["repeat"] = True
                    rep += 1
        m["repetidos_pct"] = 100.0 * rep / n if n else None
        m["clientes_com_2_ou_mais_pct"] = 100.0 * sum(1 for lst in by_cust.values() if len(lst) >= 2) / len(by_cust) if by_cust else None
    else:
        m["repetidos_pct"] = None
        m["nao_disponivel"].append("repetidos: sem coluna de cliente")
    for x in base:
        x.setdefault("repeat", False)

    # velocidade
    def speed(sub):
        frt = [x["frt_min"] for x in sub if x["frt_min"] is not None]
        frtb = [x["frt_business_min"] for x in sub if x["frt_business_min"] is not None]
        tmr = [x["tmr_h"] for x in sub if x["tmr_h"] is not None]
        return {"n": len(sub), "frt_p50_min": pct(frt, 50), "frt_p90_min": pct(frt, 90), "frt_util_p50_min": pct(frtb, 50), "frt_util_p90_min": pct(frtb, 90),
                "tmr_p50_h": pct(tmr, 50), "tmr_p90_h": pct(tmr, 90), "sem_primeira_resposta": sum(1 for x in sub if x["frt_min"] is None), "sem_resolucao": sum(1 for x in sub if x["tmr_h"] is None)}
    m["velocidade_geral"] = speed(base)
    m["velocidade_por_canal"] = {ch: speed([x for x in base if x["channel"] == ch]) for ch in m["por_canal"]}
    m["velocidade_por_motivo"] = {p["codigo"]: speed([x for x in base if x["reason_code"] == p["codigo"]]) for p in pareto[:10]}
    if "first_response_at" not in cols:
        m["nao_disponivel"].append("FRT: sem coluna de primeira resposta")
    if "resolved_at" not in cols:
        m["nao_disponivel"].append("TMR e backlog: sem coluna de resolução")
    if "resolved_at" in cols and opened:
        end = max(opened)
        m["backlog_abertos_mais_24h"] = sum(1 for x in base if x["resolved_at"] is None and x["opened_at"] and (end - x["opened_at"]) > timedelta(hours=24) and x["first_response_at"] is None)

    # resolução
    resolved = [x for x in base if x["resolved_at"] is not None] or base
    if "reopened" in cols:
        m["reabertura_pct"] = 100.0 * sum(1 for x in resolved if x["reopened"]) / len(resolved) if resolved else None
        fcr = [x for x in resolved if not x["reopened"] and not x["repeat"] and (x["messages_count"] is None or x["messages_count"] <= 4)]
        m["fcr_pct"] = 100.0 * len(fcr) / len(resolved) if resolved else None
        m["fcr_definicao"] = "não reaberto, sem repetido em 7 dias" + (" e até 4 mensagens (proxy)" if "messages_count" in cols else "")
    else:
        m["reabertura_pct"] = None
        m["fcr_pct"] = (100.0 * sum(1 for x in resolved if not x["repeat"]) / len(resolved)) if (resolved and "customer" in cols) else None
        m["fcr_definicao"] = "proxy fraco: só sem repetido em 7 dias (sem coluna de reabertura)"
        m["nao_disponivel"].append("reabertura: sem coluna reopened")

    # CSAT
    m["csat"] = csat_block([x["csat"] for x in base])
    m["csat_por_motivo"] = {p["codigo"]: csat_block([x["csat"] for x in base if x["reason_code"] == p["codigo"]]) for p in pareto[:10]}
    if "csat" not in cols:
        m["nao_disponivel"].append("CSAT: sem coluna de avaliação")

    # IA
    ia = [x for x in base if x["handled_by"] in ("ia", "misto")]
    hum = [x for x in base if x["handled_by"] == "humano"]
    if ia:
        has_esc = ("escalated" in cols) or ("handled_by" in cols)   # sem marcação de transbordo, "Responsável = IA" não significa resolvido pela IA
        esc = [x for x in ia if x["escalated"]]
        late = [x for x in esc if x["messages_count"] is not None and x["messages_count"] >= 6]
        if not has_esc:
            m["nao_disponivel"].append("contenção e transbordo da IA: a exportação não marca transferência (sem coluna escalated/transbordo nem handled_by); tickets com responsável = IA não significam resolvidos pela IA")
        m["ia"] = {"atendidos": len(ia), "transbordados": len(esc) if has_esc else None, "contencao_pct": (100.0 * (len(ia) - len(esc)) / len(ia)) if has_esc else None, "transbordo_tardio_pct": (100.0 * len(late) / len(esc)) if (has_esc and esc and "messages_count" in cols) else None,
                   "transbordo_tardio_definicao": "transbordo com 6+ mensagens na conversa (proxy)", "csat": csat_block([x["csat"] for x in ia]), "csat_humano": csat_block([x["csat"] for x in hum]),
                   "por_motivo": {p["codigo"]: {"atendidos": len([x for x in ia if x["reason_code"] == p["codigo"]]), "transbordados": (len([x for x in esc if x["reason_code"] == p["codigo"]]) if has_esc else None), "csat": csat_block([x["csat"] for x in ia if x["reason_code"] == p["codigo"]])} for p in pareto[:10]},
                   "ruido_respondido": len([x for x in noise if x["handled_by"] in ("ia", "misto") and x["first_response_at"] is not None])}
    else:
        m["ia"] = None
        m["nao_disponivel"].append("IA: nenhum ticket marcado como IA (handled_by ou agent com nome do bot)")

    # atendentes
    agents = {}
    for x in base:
        key = "IA" if x["handled_by"] == "ia" else (x["agent"] or "(sem atendente)")
        agents.setdefault(key, []).append(x)
    m["atendentes"] = {}
    for k, sub in sorted(agents.items(), key=lambda kv: -len(kv[1])):
        sp = speed(sub)
        m["atendentes"][k] = {"contatos": len(sub), "tipo": "ia" if k == "IA" else "humano", "frt_p50_min": sp["frt_p50_min"], "frt_p90_min": sp["frt_p90_min"], "tmr_p50_h": sp["tmr_p50_h"],
                              "csat": csat_block([x["csat"] for x in sub]), "reabertura_pct": (100.0 * sum(1 for x in sub if x["reopened"]) / len(sub)) if "reopened" in cols else None,
                              "repetidos_pct": (100.0 * sum(1 for x in sub if x["repeat"]) / len(sub)) if "customer" in cols else None,
                              "motivos_top3": [c for c, _ in Counter(x["reason_code"] for x in sub).most_common(3)]}

    # custo e valor
    cost = args.cost_per_contact
    m["custo_por_contato"] = {"valor": cost, "origem": "informado" if args.cost_informed else "premissa da skill (R$ 12 por contato humano)"}
    m["valor_evitaveis_mes"] = {"contatos_evitados_mes": ev * 0.7 * scale30, "valor_mes": ev * 0.7 * scale30 * cost, "premissas": "evitabilidade sim=1, parcial=0,5; adoção 70%; escalado para 30 dias"}
    return m, base, noise


# ----------------------------------------------------------------------------- amostra de QA

def sample(base, m, per_agent, seed=42):
    rnd = random.Random(seed)
    chosen, why = [], {}
    satisfied_thr = {5: 4, 10: 8, 100: 80}.get((m["csat"] or {}).get("escala") or 5, 4)
    groups = defaultdict(list)
    for x in base:
        groups["IA" if x["handled_by"] == "ia" else (x["agent"] or "(sem atendente)")].append(x)
    for key, sub in groups.items():
        risky = []
        for x in sub:
            reasons = []
            if x["csat"] is not None and x["csat"] < satisfied_thr:
                reasons.append("csat baixo")
            if x["reopened"]:
                reasons.append("reaberto")
            if x["escalated"] and x["handled_by"] in ("ia", "misto"):
                reasons.append("transbordado")
            if x.get("repeat"):
                reasons.append("repetido")
            if reasons:
                risky.append((x, reasons))
        longest = sorted([x for x in sub if x["tmr_h"] is not None], key=lambda x: -x["tmr_h"])[: max(1, per_agent // 4)]
        for x in longest:
            if not any(x is r[0] for r in risky):
                risky.append((x, ["mais longo"]))
        rnd.shuffle(risky)
        k_dir = min(len(risky), max(1, per_agent // 2))
        for x, r in risky[:k_dir]:
            chosen.append(x)
            why[x["ticket_id"]] = ", ".join(r)
        rest = [x for x in sub if x["ticket_id"] not in why]
        rnd.shuffle(rest)
        for x in rest[: max(0, per_agent - k_dir)]:
            chosen.append(x)
            why[x["ticket_id"]] = "aleatório"
    top5 = [p["codigo"] for p in m["motivos"][:5]]
    for code in top5:
        have = sum(1 for x in chosen if x["reason_code"] == code)
        if have < 2:
            extra = [x for x in base if x["reason_code"] == code and x["ticket_id"] not in why]
            rnd.shuffle(extra)
            for x in extra[: 2 - have]:
                chosen.append(x)
                why[x["ticket_id"]] = "cobertura do motivo " + code
    return chosen, why


# ----------------------------------------------------------------------------- escrita

def f1(v, suf=""):
    if v is None:
        return "n/d"
    return (f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")) + suf


def fpct(v):
    return f1(v, "%")


def write_md(path, m, chosen, why, args):
    L = []
    L.append("# metrics.md: indicadores de atendimento (gerado por analyze_tickets.py)\n")
    per = m["periodo"] or {}
    L.append(f"Linhas: {m['linhas']} · contatos (sem ruído): {m['contatos']} · ruído: {m['ruido']} · período: {per.get('inicio', 'n/d')} a {per.get('fim', 'n/d')} ({per.get('dias', 'n/d')} dias; {per.get('sem_data', 'n/d')} sem data) · horário comercial: {args.hours[0]}h a {args.hours[1]}h, dias {sorted(d + 1 for d in args.days)} · fuso para datas com Z: {args.tz:+d}h\n")
    L.append("## Colunas\n")
    L.append("Encontradas: " + ", ".join(f"`{k}` ← `{v}`" for k, v in m["colunas_encontradas"].items()) + "\n")
    L.append("Ausentes: " + (", ".join(f"`{c}`" for c in m["colunas_ausentes"]) or "nenhuma") + "\n")
    if m["nao_disponivel"]:
        L.append("Não disponível: " + "; ".join(m["nao_disponivel"]) + "\n")
    L.append("Classificação dos motivos: " + ", ".join(f"{k}: {v}" for k, v in m["classificacao"].items()) + "\n")
    L.append("## Resumo\n")
    L.append("| Indicador | Valor |\n|---|---|")
    L.append(f"| Taxa de contato | {fpct(m['taxa_de_contato_pct'])}{' (contatos ÷ ' + str(args.orders) + ' pedidos)' if args.orders else ''} |")
    L.append(f"| Evitáveis (sim=1, parcial=0,5) | {fpct(m['evitaveis_pct'])} |")
    L.append(f"| WISMO (PE1+PE2) | {fpct(m['wismo_pct'])} |")
    L.append(f"| Pré-venda / pós-venda | {fpct(m['pre_venda_pct'])} / {fpct(m['pos_venda_pct'])} |")
    L.append(f"| Fora do horário | {fpct(m['fora_do_horario_pct'])} |")
    L.append(f"| Repetidos (mesmo cliente, mesmo motivo, 7 dias) | {fpct(m['repetidos_pct'])} |")
    v = m["velocidade_geral"]
    L.append(f"| FRT p50 / p90 (corrido) | {f1(v['frt_p50_min'], ' min')} / {f1(v['frt_p90_min'], ' min')} |")
    L.append(f"| FRT p50 / p90 (útil) | {f1(v['frt_util_p50_min'], ' min')} / {f1(v['frt_util_p90_min'], ' min')} |")
    L.append(f"| TMR p50 / p90 | {f1(v['tmr_p50_h'], ' h')} / {f1(v['tmr_p90_h'], ' h')} |")
    L.append(f"| FCR ({m['fcr_definicao']}) | {fpct(m['fcr_pct'])} |")
    L.append(f"| Reabertura | {fpct(m['reabertura_pct'])} |")
    if "backlog_abertos_mais_24h" in m:
        L.append(f"| Backlog (abertos há mais de 24 h sem resposta no fim do período) | {m['backlog_abertos_mais_24h']} |")
    c = m["csat"]
    L.append(f"| CSAT | {fpct(c['satisfeitos_pct'])} satisfeitos (n={c['n']}, escala {c['escala'] or 'n/d'}, média {f1(c['media'])}) |")
    if m["ia"]:
        ia = m["ia"]
        L.append(f"| IA: atendidos / transbordados / contenção | {ia['atendidos']} / {ia['transbordados'] if ia['transbordados'] is not None else 'n/d'} / {fpct(ia['contencao_pct'])}{'' if ia['contencao_pct'] is not None else ' (a exportação não marca transbordo)'} |")
        L.append(f"| IA: transbordo tardio ({ia['transbordo_tardio_definicao']}) | {fpct(ia['transbordo_tardio_pct'])} |")
        L.append(f"| IA: CSAT IA / humano | {fpct(ia['csat']['satisfeitos_pct'])} (n={ia['csat']['n']}) / {fpct(ia['csat_humano']['satisfeitos_pct'])} (n={ia['csat_humano']['n']}) |")
        L.append(f"| IA: ruído respondido (auto-reply, spam) | {ia['ruido_respondido']} |")
    L.append(f"| Valor dos evitáveis / mês | R$ {f1(m['valor_evitaveis_mes']['valor_mes'])} ({f1(m['valor_evitaveis_mes']['contatos_evitados_mes'])} contatos × R$ {f1(m['custo_por_contato']['valor'])}; {m['custo_por_contato']['origem']}; {m['valor_evitaveis_mes']['premissas']}) |\n")
    L.append("## Por canal\n")
    L.append("| Canal | Contatos | % | FRT p50 (útil) | FRT p90 (útil) | TMR p50 |\n|---|---|---|---|---|---|")
    for ch, n in m["por_canal"].items():
        s = m["velocidade_por_canal"][ch]
        L.append(f"| {ch} | {n} | {fpct(100.0 * n / m['contatos'] if m['contatos'] else None)} | {f1(s['frt_util_p50_min'], ' min')} | {f1(s['frt_util_p90_min'], ' min')} | {f1(s['tmr_p50_h'], ' h')} |")
    L.append("\n## Motivos (Pareto)\n")
    L.append("| Código | Motivo | Contatos | % | Acum. | Evitável | Como evitar | Pré/pós | TMR p50 | CSAT |\n|---|---|---|---|---|---|---|---|---|---|")
    for p in m["motivos"]:
        s = m["velocidade_por_motivo"].get(p["codigo"], {})
        cs = m["csat_por_motivo"].get(p["codigo"], {})
        L.append(f"| {p['codigo']} | {p['motivo']} | {p['contatos']} | {fpct(p['pct'])} | {fpct(p['acumulado_pct'])} | {p['evitavel']} | {p['como_evitar']} | {p['pre_pos']} | {f1(s.get('tmr_p50_h'), ' h')} | {fpct(cs.get('satisfeitos_pct'))} (n={cs.get('n', 0)}) |")
    L.append("\nEvitáveis por tipo: " + (", ".join(f"{k}: {v}" for k, v in m["evitaveis_por_tipo"].items()) or "nenhum") + "\n")
    L.append("## Dia da semana e hora\n")
    L.append("| " + " | ".join(m["por_dia_semana"].keys()) + " |\n|" + "---|" * 7)
    L.append("| " + " | ".join(str(v) for v in m["por_dia_semana"].values()) + " |\n")
    L.append("| Hora | " + " | ".join(str(h) for h in range(24)) + " |\n|---|" + "---|" * 24)
    L.append("| Contatos | " + " | ".join(str(m["por_hora"][h]) for h in range(24)) + " |\n")
    if m["ia"]:
        L.append("## IA por motivo\n")
        L.append("| Código | Atendidos pela IA | Transbordados | CSAT IA |\n|---|---|---|---|")
        for code, d in m["ia"]["por_motivo"].items():
            L.append(f"| {code} | {d['atendidos']} | {d['transbordados'] if d['transbordados'] is not None else 'n/d'} | {fpct(d['csat']['satisfeitos_pct'])} (n={d['csat']['n']}) |")
        L.append("")
    L.append("## Atendentes\n")
    L.append("| Atendente | Tipo | Contatos | FRT p50 | FRT p90 | TMR p50 | CSAT (n) | Reabertura | Repetidos | Motivos top 3 |\n|---|---|---|---|---|---|---|---|---|---|")
    for k, a in m["atendentes"].items():
        L.append(f"| {k} | {a['tipo']} | {a['contatos']} | {f1(a['frt_p50_min'], ' min')} | {f1(a['frt_p90_min'], ' min')} | {f1(a['tmr_p50_h'], ' h')} | {fpct(a['csat']['satisfeitos_pct'])} ({a['csat']['n']}) | {fpct(a['reabertura_pct'])} | {fpct(a['repetidos_pct'])} | {', '.join(a['motivos_top3'])} |")
    L.append(f"\n## Amostra de QA: {len(chosen)} conversas em qa-amostra.csv\n")
    L.append("| Atendente | Dirigidas | Aleatórias |\n|---|---|---|")
    cnt = defaultdict(lambda: [0, 0])
    for x in chosen:
        key = "IA" if x["handled_by"] == "ia" else (x["agent"] or "(sem atendente)")
        cnt[key][0 if why[x["ticket_id"]] != "aleatório" else 1] += 1
    for k, (d, r) in cnt.items():
        L.append(f"| {k} | {d} | {r} |")
    L.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--out", required=True)
    ap.add_argument("--map", help="JSON {canônico: coluna na exportação}")
    ap.add_argument("--hours", default="9-18", help="horário comercial, ex. 9-18")
    ap.add_argument("--days", default="1-6", help="dias úteis 1=seg … 7=dom, ex. 1-6 ou 1,2,3,4,5")
    ap.add_argument("--tz", type=int, default=-3, help="fuso para datas com Z ou offset (padrão -3)")
    ap.add_argument("--orders", type=int, help="pedidos aprovados do período (taxa de contato)")
    ap.add_argument("--cost-per-contact", type=float, help="custo por contato humano em R$ (padrão: premissa 12)")
    ap.add_argument("--sample-per-agent", type=int, default=8)
    ap.add_argument("--mask-agents", action="store_true", help="troca nomes de atendentes por A1, A2…")
    args = ap.parse_args(argv)
    h0, h1 = (int(x) for x in args.hours.split("-"))
    args.hours = (h0, h1)
    if "-" in args.days:
        a, b = (int(x) for x in args.days.split("-"))
        args.days = set(range(a - 1, b))
    else:
        args.days = set(int(x) - 1 for x in args.days.split(","))
    args.cost_informed = args.cost_per_contact is not None
    if args.cost_per_contact is None:
        args.cost_per_contact = 12.0
    mapping = json.load(open(args.map, encoding="utf-8")) if args.map else {}

    headers, rows = read_rows(args.input)
    cols = resolve_columns(headers, mapping)
    if "opened_at" not in cols:
        print("ERRO: coluna de abertura (opened_at) não encontrada. Cabeçalho lido: " + ", ".join(headers) + ". Use --map.", file=sys.stderr)
        return 2
    t = normalize(rows, cols, args)
    if args.mask_agents:
        names = {}
        for x in t:
            if x["handled_by"] != "ia" and x["agent"]:
                names.setdefault(x["agent"], f"A{len(names) + 1}")
                x["agent"] = names[x["agent"]]
    m, base, noise = compute(t, args, cols)
    chosen, why = sample(base, m, args.sample_per_agent)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2, default=str)
    write_md(os.path.join(args.out, "metrics.md"), m, chosen, why, args)
    fields = ["ticket_id", "channel", "opened_at", "first_response_at", "resolved_at", "handled_by", "agent", "reason_code", "reason", "group", "pre_pos", "avoidable", "avoid_how", "classified_by", "subject", "first_message", "csat", "reopened", "escalated", "messages_count", "customer", "frt_min", "frt_business_min", "tmr_h", "in_hours", "repeat"]
    with open(os.path.join(args.out, "normalized.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for x in t:
            w.writerow({k: (x.get(k).isoformat() if isinstance(x.get(k), datetime) else x.get(k)) for k in fields})
    with open(os.path.join(args.out, "qa-amostra.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticket_id", "atendente", "tipo", "canal", "motivo_codigo", "motivo", "por_que_na_amostra", "abertura", "csat", "reaberto", "transbordado", "mensagens", "primeira_mensagem_mascarada"])
        for x in chosen:
            w.writerow([x["ticket_id"], "IA" if x["handled_by"] == "ia" else x["agent"], x["handled_by"], x["channel"], x["reason_code"], x["reason"], why[x["ticket_id"]], x["opened_at"].isoformat() if x["opened_at"] else "", x["csat"], x["reopened"], x["escalated"], x["messages_count"], x["first_message"][:200]])
    print(f"contatos {m['contatos']} (ruído {m['ruido']}) · motivos top: " + ", ".join(f"{p['codigo']} {fpct(p['pct'])}" for p in m["motivos"][:5]) + f" · evitáveis {fpct(m['evitaveis_pct'])} · FRT p50 {f1(m['velocidade_geral']['frt_p50_min'], ' min')} · amostra {len(chosen)} → {args.out}")
    if m["nao_disponivel"]:
        print("não disponível: " + "; ".join(m["nao_disponivel"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
