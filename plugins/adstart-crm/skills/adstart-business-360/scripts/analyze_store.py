#!/usr/bin/env python3
"""Análise 360 de uma loja a partir das exportações do MCP da Adstart.

Lê os CSVs e JSONs da pasta de dados (todos opcionais; o que faltar vira
"não disponível" no resultado) e produz `analysis.json` + `analysis.md` com:

- KPIs da operação (pedidos, receita, ticket, recompra, pagamento, origem, UF)
- RFM e os cinco segmentos de shared/rfm-e-segmentos.md (Campeão, Fiel, Novo,
  Em risco, Hibernando) com ciclo de recompra próprio da loja
- coortes de recompra (tempo até a 2ª compra, % por coorte mensal)
- receita por categoria (categories.csv > marca > heurística do nome)
- afinidade de produtos (pares comprados juntos: suporte, confiança, lift)
- sazonalidade própria (índice por mês, dia da semana e hora)
- estoque: SKUs em ruptura com demanda, parados e com saldo desconhecido
- funil de navegação e métricas de campanha
- voz do cliente (temas das bases de conhecimento e promessas da loja)
- oportunidades ranqueadas por receita potencial, com premissas explícitas

Arquivos aceitos na pasta de dados:
    ecommerce_orders.csv, ecommerce_order_products.csv, customers.csv,
    product_feed_items.csv, inventory.json, navigation_summary.csv,
    navigation_event_type.csv, navigation_url.csv, message_campaign_metrics.csv,
    campaigns.json, knowledge_bases.json, categories.csv (opcional)

Uso:
    python3 analyze_store.py <pasta_de_dados> [--as-of AAAA-MM-DD] [--window-days 90]
        [--out analysis.json] [--md analysis.md] [--order-tz-offset -3]
        [--min-pair-count 3] [--approved PAYMENT_APPROVED,INVOICED,DELIVERED]

Só biblioteca padrão (sem pandas), para rodar em qualquer máquina.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

VERSION = "1.0.0"
DEFAULT_APPROVED = ("PAYMENT_APPROVED", "INVOICED", "DELIVERED", "PARTIALLY_RETURNED")
DEFAULT_CYCLE_DAYS = 60          # sem ciclo observado nem declarado (ver shared/tipos-de-operacao.md)
DEFAULT_CYCLE_SOURCE = "default"  # vira "declared" com --default-cycle-days
MIN_REPEATERS_FOR_CYCLE = 30
WEEKDAYS_PT = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
MONTHS_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

# Premissas das estimativas de oportunidade. Ficam aqui, num só lugar, e vão
# para o JSON e para o markdown ao lado de cada número.
ASSUMPTIONS = {
    "second_purchase_conversion": 0.08,   # % de Novos que fazem a 2ª compra com jornada dedicada
    "at_risk_conversion": 0.05,           # % de Em risco que voltam com 2-3 toques
    "high_value_at_risk_conversion": 0.15,  # % quando há contato pessoal
    "hibernating_conversion": 0.02,       # % de Hibernando que voltam com oferta única
    "lead_conversion": 0.03,              # % de Leads (cadastro sem compra) que compram
    "cross_sell_capture": 0.25,           # fração da confiança natural A→B capturada por campanha
    "cart_recovery_rate": 0.10,           # % das sessões com carrinho sem compra recuperadas
    "champion_uplift": 0.10,              # aumento do gasto anual de Campeões com programa VIP
    "loyal_replenishment_conversion": 0.10,  # % de Fiéis que respondem à reposição no ciclo
    "seasonal_crm_uplift": 0.05,          # receita extra que o CRM agrega num mês de pico
    "stockout_lookahead_days": 30,        # dias de venda perdida estimados por SKU em ruptura
}

THEMES = {
    # escolha do produto certo: tamanho em moda, compatibilidade em peças e eletrônicos, medida em casa
    "escolha_produto": ["tamanho", "medida", "caimento", "veste", "numeração", "numeracao", "serve", "tabela de medidas",
                        "compatível", "compativel", "voltagem", "bivolt", "dimens", "capacidade", "qual modelo"],
    "troca_devolucao": ["troca", "devolu", "arrependimento"],
    "frete_prazo": ["frete", "prazo de entrega", "entrega", "envio", "correios", "transportadora"],
    "pagamento": ["pagamento", "pix", "boleto", "cartão", "cartao", "parcel", "juros"],
    "rastreio_atraso": ["rastreio", "rastrear", "atras", "não chegou", "nao chegou", "extravi", "onde está", "onde esta"],
    "cancelamento_reembolso": ["cancel", "reembolso", "estorno"],
    "qualidade_defeito": ["defeito", "encolh", "qualidade", "rasgou", "quebrou", "manch", "avaria", "não funciona", "nao funciona",
                          "parou de funcionar", "não liga", "nao liga", "vencid", "garantia", "assistência", "assistencia"],
    "confianca": ["confiável", "confiavel", "segur", "golpe", "cnpj", "site é", "site e confi"],
    "promocao_cupom": ["cupom", "desconto", "promoção", "promocao", "oferta", "cashback", "liquida"],
    "atendimento_institucional": ["horário", "horario", "contato", "whatsapp", "loja física", "loja fisica", "endereço", "endereco", "institucional", "saudaç", "saudac", "atendimento"],
    "produto_info": ["composição", "composicao", "material", "cor", "disponib", "estoque", "coleção", "colecao", "modelo"],
}
THEME_LABELS = {
    "escolha_produto": "Escolha do produto (tamanho, medida, compatibilidade)",
    "troca_devolucao": "Troca e devolução",
    "frete_prazo": "Frete e prazo",
    "pagamento": "Pagamento",
    "rastreio_atraso": "Rastreio e atraso",
    "cancelamento_reembolso": "Cancelamento e reembolso",
    "qualidade_defeito": "Qualidade, defeito e garantia",
    "confianca": "Confiança no site",
    "promocao_cupom": "Promoção e cupom",
    "atendimento_institucional": "Atendimento e institucional",
    "produto_info": "Informação de produto",
    "outros": "Outros",
}


# --------------------------------------------------------------------------- utils

def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def null(v):
    if v is None:
        return None
    s = str(v).strip()
    if s in ("", "\\N", "NULL", "null", "None"):
        return None
    return s


def to_float(v, default=None):
    s = null(v)
    if s is None:
        return default
    try:
        return float(s.replace(",", ".")) if s.count(",") == 1 and "." not in s else float(s)
    except ValueError:
        return default


def to_int(v, default=None):
    f = to_float(v, None)
    return int(f) if f is not None else default


def parse_dt(v):
    s = null(v)
    if s is None:
        return None
    s = s.replace("T", " ").replace("Z", "")
    s = re.sub(r"[+-]\d{2}:\d{2}$", "", s)
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def read_csv(path):
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [dict(r) for r in csv.DictReader(fh)]
    return rows


def read_json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def customer_key(email, phone):
    e = null(email)
    if e:
        return "email:" + e.strip().lower()
    p = null(phone)
    if p:
        digits = re.sub(r"\D", "", p)
        if digits:
            return "phone:" + digits
    return None


def percentile(values, p):
    if not values:
        return None
    vs = sorted(values)
    k = (len(vs) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return vs[int(k)]
    return vs[f] + (vs[c] - vs[f]) * (k - f)


def quintile_scores(values_by_key, higher_is_better=True):
    """Score 1..5 por percentil do valor (empates recebem o mesmo score)."""
    keys = list(values_by_key)
    vals = [values_by_key[k] for k in keys]
    n = len(vals)
    if n == 0:
        return {}
    sorted_vals = sorted(vals)
    out = {}
    for k in keys:
        v = values_by_key[k]
        if higher_is_better:
            below = bisect_left(sorted_vals, v)
            pct = below / n
        else:
            above = n - bisect_right(sorted_vals, v)
            pct = above / n
        out[k] = min(5, int(pct * 5) + 1)
    return out


def bisect_left(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def bisect_right(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if x < a[mid]:
            hi = mid
        else:
            lo = mid + 1
    return lo


def safe_div(a, b):
    return (a / b) if b else None


def r2(x):
    return None if x is None else round(x, 2)


def r4(x):
    return None if x is None else round(x, 4)


# --------------------------------------------------------------------------- loading

def load_orders(rows, approved, tz_offset_hours):
    """Dedupe por order_id, filtra aprovados e normaliza campos."""
    if rows is None:
        return None, {"total_rows": 0}
    by_id = {}
    status_counter = Counter()
    for r in rows:
        oid = null(r.get("order_id")) or null(r.get("id"))
        if not oid:
            continue
        upd = parse_dt(r.get("updated_at")) or datetime.min
        prev = by_id.get(oid)
        if prev is None or upd >= prev["_upd"]:
            by_id[oid] = {"_upd": upd, "row": r}
    orders = []
    for oid, rec in by_id.items():
        r = rec["row"]
        status = (null(r.get("status")) or "").upper()
        status_counter[status] += 1
        t = parse_dt(r.get("order_time")) or parse_dt(r.get("created_at"))
        if t is None:
            continue
        local_t = t + timedelta(hours=tz_offset_hours)
        orders.append({
            "order_id": oid,
            "time": t,
            "local_time": local_t,
            "status": status,
            "approved": status in approved,
            "origin": null(r.get("order_origin")),
            "marketplace": null(r.get("marketplace_name")),
            "payment": null(r.get("payment_method_name")) or null(r.get("payment_method")),
            "installments": to_int(r.get("installments"), 1) or 1,
            "shipping": to_float(r.get("order_shipping_value"), 0.0) or 0.0,
            "total": to_float(r.get("order_total_value"), 0.0) or 0.0,
            "customer": customer_key(r.get("user_email"), r.get("user_phone")),
            "state": (null(r.get("address_state")) or "").upper() or None,
            "city": null(r.get("city")),
        })
    orders.sort(key=lambda o: o["time"])
    meta = {
        "total_rows": len(rows),
        "unique_orders": len(by_id),
        "status_counts": dict(status_counter),
        "approved_orders": sum(1 for o in orders if o["approved"]),
    }
    return orders, meta


def load_items(rows):
    if rows is None:
        return None
    items = []
    for r in rows:
        oid = null(r.get("order_id")) or null(r.get("ecommerce_order_id"))
        if not oid:
            continue
        pid = null(r.get("ecommerce_product_id"))
        name = null(r.get("product_name")) or pid or "?"
        items.append({
            "order_id": oid,
            "time": parse_dt(r.get("order_time")) or parse_dt(r.get("order_date")),
            "status": (null(r.get("order_status")) or "").upper(),
            "product_id": pid or ("name:" + name),
            "sku_id": null(r.get("ecommerce_product_sku_id")),
            "brand_id": null(r.get("ecommerce_brand_id")),
            "name": name,
            "quantity": to_float(r.get("quantity"), 1.0) or 1.0,
            "unit_price": to_float(r.get("unit_price"), 0.0) or 0.0,
            "discount": to_float(r.get("discount_value"), 0.0) or 0.0,
            "paid": to_float(r.get("paid_price"), None),
        })
    for it in items:
        if it["paid"] is None:
            it["paid"] = max(it["unit_price"] * it["quantity"] - it["discount"], 0.0)
    return items


def load_customers(rows):
    if rows is None:
        return None
    out = []
    for r in rows:
        out.append({
            "id": null(r.get("id")),
            "key": customer_key(r.get("email"), r.get("phone")),
            "has_email": bool(null(r.get("email"))),
            "has_phone": bool(null(r.get("phone"))),
            "orders_amount": to_int(r.get("orders_amount"), 0) or 0,
            "ltv": to_float(r.get("ltv"), 0.0) or 0.0,
            "created_at": parse_dt(r.get("created_at")),
        })
    return out


def load_feed(rows):
    if rows is None:
        return None
    out = []
    for r in rows:
        out.append({
            "item_id": null(r.get("item_id")),
            "title": null(r.get("title")),
            "availability": (null(r.get("availability")) or "").upper() or None,
            "price": to_float(r.get("price_amount"), None),
            "brand": null(r.get("brand")),
            "status": (null(r.get("item_status")) or "").upper() or None,
            "validation_errors": null(r.get("validation_errors")),
            "feed_name": null(r.get("feed_name")),
        })
    return out


def load_categories(path):
    rows = read_csv(path)
    if not rows:
        return {}
    out = {}
    for r in rows:
        pid = null(r.get("product_id")) or null(r.get("ecommerce_product_id"))
        cat = null(r.get("category")) or null(r.get("categoria"))
        if pid and cat:
            out[pid] = cat
    return out


# --------------------------------------------------------------------------- analyses

def kpis(orders, items, as_of, window_days):
    appr = [o for o in orders if o["approved"]]
    if not appr:
        return {"available": False, "reason": "nenhum pedido aprovado no período"}
    rev = sum(o["total"] for o in appr)
    n = len(appr)
    cust = defaultdict(list)
    for o in appr:
        if o["customer"]:
            cust[o["customer"]].append(o)
    repeaters = {k: v for k, v in cust.items() if len(v) >= 2}
    repeat_rev = sum(o["total"] for k in repeaters for o in cust[k][1:])
    items_per_order = None
    if items:
        appr_ids = {o["order_id"] for o in appr}
        q = defaultdict(float)
        for it in items:
            if it["order_id"] in appr_ids:
                q[it["order_id"]] += it["quantity"]
        if q:
            items_per_order = sum(q.values()) / len(q)
    pay = Counter(o["payment"] or "desconhecido" for o in appr)
    origin = Counter((o["marketplace"] or o["origin"] or "desconhecido") for o in appr)
    states = Counter(o["state"] or "?" for o in appr)
    inst = [o["installments"] for o in appr]

    def window(start, end):
        sub = [o for o in appr if start <= o["time"] < end]
        c = {o["customer"] for o in sub if o["customer"]}
        return {"orders": len(sub), "revenue": r2(sum(o["total"] for o in sub)), "customers": len(c),
                "aov": r2(safe_div(sum(o["total"] for o in sub), len(sub)))}

    w_end = as_of + timedelta(days=1)
    w_start = w_end - timedelta(days=window_days)
    p_start = w_start - timedelta(days=window_days)
    return {
        "available": True,
        "period_start": appr[0]["time"].date().isoformat(),
        "period_end": appr[-1]["time"].date().isoformat(),
        "orders": n,
        "revenue": r2(rev),
        "aov": r2(rev / n),
        "items_per_order": r2(items_per_order),
        "avg_shipping": r2(sum(o["shipping"] for o in appr) / n),
        "shipping_share_of_revenue": r4(safe_div(sum(o["shipping"] for o in appr), rev)),
        "buyers": len(cust),
        "orders_per_buyer": r2(safe_div(n, len(cust))),
        "repeat_buyers": len(repeaters),
        "repeat_buyer_rate": r4(safe_div(len(repeaters), len(cust))),
        "repeat_revenue_share": r4(safe_div(repeat_rev, rev)),
        "avg_installments": r2(statistics.mean(inst)) if inst else None,
        "installments_gt1_share": r4(safe_div(sum(1 for i in inst if i > 1), n)),
        "payment_mix": [{"method": k, "orders": v, "share": r4(v / n)} for k, v in pay.most_common(8)],
        "origin_mix": [{"origin": k, "orders": v, "share": r4(v / n)} for k, v in origin.most_common(8)],
        "top_states": [{"state": k, "orders": v, "share": r4(v / n)} for k, v in states.most_common(5)],
        "orders_without_customer_key": sum(1 for o in appr if not o["customer"]),
        "status_counts_all": dict(Counter(o["status"] for o in orders)),
        "last_window": window(w_start, w_end),
        "previous_window": window(p_start, w_start),
        "window_days": window_days,
    }


DEFAULT_SEGMENT_RULES = {
    # Cortes do plugin (shared/rfm-e-segmentos.md). Um segment-rules.json (skill adstart-crm-import) sobrescreve o que trouxer.
    "recency_unit": "cycles",        # "cycles" = múltiplos do ciclo C; "days" = dias absolutos
    "at_risk_after": 1.5,            # Em risco a partir de 1,5 × C (ou n dias)
    "hibernating_after": 3,          # Hibernando a partir de 3 × C (ou n dias)
    "loyal_min_orders": 2,
    "champion_min_orders": 3,
    "champion_top_share": 0.2,       # Campeão: gasto no top 20% da base...
    "champion_min_monetary": None,   # ...ou gasto mínimo absoluto, quando o usuário definir (vale o absoluto)
    "labels": {},                    # nome do usuário por segmento do plugin, ex.: {"Campeão": "VIP"}
    "source": "padrão do plugin",
}


def load_segment_rules(path):
    """Lê segment-rules.json e devolve as regras efetivas (padrão + o que o arquivo trouxer)."""
    rules = dict(DEFAULT_SEGMENT_RULES)
    rules["labels"] = {}
    if not path:
        return rules
    with open(path, encoding="utf-8") as fh:
        user = json.load(fh)
    for k in ("recency_unit", "at_risk_after", "hibernating_after", "loyal_min_orders", "champion_min_orders",
              "champion_top_share", "champion_min_monetary", "source"):
        if user.get(k) is not None:
            rules[k] = user[k]
    if isinstance(user.get("labels"), dict):
        rules["labels"] = {k: str(v) for k, v in user["labels"].items() if v}
    if rules["recency_unit"] not in ("cycles", "days"):
        raise ValueError("recency_unit deve ser 'cycles' ou 'days'")
    if float(rules["at_risk_after"]) >= float(rules["hibernating_after"]):
        raise ValueError("at_risk_after deve ser menor que hibernating_after")
    if "source" not in user:
        rules["source"] = os.path.basename(path)
    return rules


def rfm(orders, customers, as_of, rules=None):
    rules = rules or load_segment_rules(None)
    appr = [o for o in orders if o["approved"] and o["customer"]]
    per = defaultdict(list)
    for o in appr:
        per[o["customer"]].append(o)
    if not per:
        return {"available": False, "reason": "nenhum pedido aprovado com email ou telefone"}
    # ciclo de recompra
    gaps = []
    for k, os_ in per.items():
        ts = sorted(o["time"] for o in os_)
        for a, b in zip(ts, ts[1:]):
            gaps.append((b - a).total_seconds() / 86400)
    repeaters = sum(1 for os_ in per.values() if len(os_) >= 2)
    if repeaters >= MIN_REPEATERS_FOR_CYCLE and gaps:
        cycle = max(7.0, statistics.median(gaps))
        cycle_source = "observed"
    else:
        cycle = float(DEFAULT_CYCLE_DAYS)
        cycle_source = DEFAULT_CYCLE_SOURCE
    rec, freq, mon = {}, {}, {}
    for k, os_ in per.items():
        last = max(o["time"] for o in os_)
        rec[k] = (as_of - last).total_seconds() / 86400
        freq[k] = len(os_)
        mon[k] = sum(o["total"] for o in os_)
    r_score = quintile_scores(rec, higher_is_better=False)
    m_score = quintile_scores(mon, higher_is_better=True)

    def f_score(f):
        return 1 if f <= 1 else 2 if f == 2 else 3 if f == 3 else 4 if f <= 5 else 5

    top_share = float(rules["champion_top_share"])
    m_top20 = percentile(list(mon.values()), 1 - top_share) if len(mon) >= 5 else max(mon.values())
    champ_min_m = rules.get("champion_min_monetary")
    champ_f = int(rules["champion_min_orders"])
    loyal_f = int(rules["loyal_min_orders"])
    unit = cycle if rules["recency_unit"] == "cycles" else 1.0
    at_risk_cut = float(rules["at_risk_after"]) * unit
    hib_cut = float(rules["hibernating_after"]) * unit
    seg_of = {}
    flags = {}
    for k in per:
        R, F, M = rec[k], freq[k], mon[k]
        rich = (M >= float(champ_min_m)) if champ_min_m is not None else (M >= m_top20)
        hv = (F >= champ_f) or rich
        if R > hib_cut:
            seg = "Hibernando"
            flags[k] = {"high_value": hv}
        elif R > at_risk_cut:
            seg = "Em risco"
            flags[k] = {"high_value_at_risk": hv}
        elif F >= champ_f and rich:
            seg = "Campeão"
            flags[k] = {}
        elif F >= loyal_f:
            seg = "Fiel"
            flags[k] = {}
        else:
            seg = "Novo"
            flags[k] = {}
        seg_of[k] = seg
    total_rev = sum(mon.values())
    n = len(per)
    segments = []
    for seg in ["Campeão", "Fiel", "Novo", "Em risco", "Hibernando"]:
        ks = [k for k in per if seg_of[k] == seg]
        if not ks:
            segments.append({"segment": seg, "label": rules["labels"].get(seg, seg), "customers": 0, "share_customers": 0.0, "revenue": 0.0, "share_revenue": 0.0,
                             "aov": None, "avg_recency_days": None, "avg_frequency": None, "avg_monetary": None,
                             "avg_r_score": None, "avg_f_score": None, "avg_m_score": None, "high_value": 0})
            continue
        seg_rev = sum(mon[k] for k in ks)
        seg_orders = sum(freq[k] for k in ks)
        segments.append({
            "segment": seg,
            "label": rules["labels"].get(seg, seg),
            "customers": len(ks),
            "share_customers": r4(len(ks) / n),
            "revenue": r2(seg_rev),
            "share_revenue": r4(safe_div(seg_rev, total_rev)),
            "aov": r2(safe_div(seg_rev, seg_orders)),
            "avg_recency_days": r2(statistics.mean(rec[k] for k in ks)),
            "avg_frequency": r2(statistics.mean(freq[k] for k in ks)),
            "avg_monetary": r2(statistics.mean(mon[k] for k in ks)),
            "avg_r_score": r2(statistics.mean(r_score[k] for k in ks)),
            "avg_f_score": r2(statistics.mean(f_score(freq[k]) for k in ks)),
            "avg_m_score": r2(statistics.mean(m_score[k] for k in ks)),
            "high_value": sum(1 for k in ks if flags[k].get("high_value") or flags[k].get("high_value_at_risk")),
        })
    hv_at_risk = [k for k in per if flags[k].get("high_value_at_risk")]
    leads = None
    if customers is not None:
        buyer_keys = set(per)
        leads = sum(1 for c in customers if c["key"] and c["key"] not in buyer_keys)
        leads_without_key = sum(1 for c in customers if not c["key"])
    out = {
        "available": True,
        "customers_scored": n,
        "repurchase_cycle_days": r2(cycle),
        "repurchase_cycle_source": cycle_source,
        "repeaters_for_cycle": repeaters,
        "monetary_top20_threshold": r2(m_top20),
        "segment_rules": {**rules, "at_risk_cut_days": r2(at_risk_cut), "hibernating_cut_days": r2(hib_cut)},
        "segments": segments,
        "high_value_at_risk": {"customers": len(hv_at_risk), "revenue": r2(sum(mon[k] for k in hv_at_risk)),
                               "aov": r2(safe_div(sum(mon[k] for k in hv_at_risk), sum(freq[k] for k in hv_at_risk)))},
        "leads_without_purchase": leads,
        "customers_without_contact_key": (leads_without_key if customers is not None else None),
        "per_customer": {k: {"segment": seg_of[k], "recency_days": r2(rec[k]), "frequency": freq[k], "monetary": r2(mon[k]),
                             "r": r_score[k], "f": f_score(freq[k]), "m": m_score[k], **flags[k]} for k in per},
    }
    return out


def cohorts(orders, as_of):
    appr = [o for o in orders if o["approved"] and o["customer"]]
    per = defaultdict(list)
    for o in appr:
        per[o["customer"]].append(o["time"])
    if not per:
        return {"available": False, "reason": "sem pedidos aprovados com identificação do cliente"}
    deltas = []
    coh = defaultdict(lambda: {"customers": 0, "second": [], "deltas": []})
    for k, ts in per.items():
        ts = sorted(ts)
        first = ts[0]
        key = first.strftime("%Y-%m")
        c = coh[key]
        c["customers"] += 1
        if len(ts) >= 2:
            d = (ts[1] - first).total_seconds() / 86400
            deltas.append(d)
            c["deltas"].append(d)
    windows = [30, 60, 90, 180]
    table = []
    for key in sorted(coh):
        c = coh[key]
        start = datetime.strptime(key + "-01", "%Y-%m-%d")
        age = (as_of - start).total_seconds() / 86400
        row = {"cohort": key, "customers": c["customers"]}
        for w in windows:
            if age < w + 31:  # coorte ainda não maturou para essa janela
                row[f"repurchase_{w}d"] = None
            else:
                row[f"repurchase_{w}d"] = r4(sum(1 for d in c["deltas"] if d <= w) / c["customers"])
        table.append(row)
    mature = [r for r in table if r["repurchase_90d"] is not None]
    recent = mature[-3:] if len(mature) >= 6 else mature
    older = mature[:-3] if len(mature) >= 6 else []

    def avg(rows, col):
        vals = [r[col] for r in rows if r[col] is not None]
        return r4(statistics.mean(vals)) if vals else None

    return {
        "available": True,
        "customers": len(per),
        "customers_with_second_order": len(deltas),
        "days_to_second_order": {"p25": r2(percentile(deltas, 0.25)), "p50": r2(percentile(deltas, 0.5)), "p75": r2(percentile(deltas, 0.75))} if deltas else None,
        "overall_repurchase": {f"{w}d": r4(sum(1 for d in deltas if d <= w) / len(per)) for w in windows},
        "cohorts": table,
        "trend": {"recent_90d": avg(recent, "repurchase_90d"), "older_90d": avg(older, "repurchase_90d")} if older else None,
        "recommended_second_purchase_windows": ({"touch_1_days": r2(percentile(deltas, 0.25)), "touch_2_days": r2(percentile(deltas, 0.5)),
                                                 "last_call_days": r2(percentile(deltas, 0.75))} if deltas else None),
    }


def categories_and_products(items, orders, cat_map):
    if items is None:
        return {"available": False, "reason": "itens de pedido não exportados"}
    appr_ids = {o["order_id"] for o in orders if o["approved"]} if orders else None
    rows = [it for it in items if appr_ids is None or it["order_id"] in appr_ids]
    if not rows:
        return {"available": False, "reason": "nenhum item em pedido aprovado"}
    # método de categorização
    if cat_map:
        method = "categories.csv"
        cat_of = lambda it: cat_map.get(it["product_id"]) or "Sem categoria"  # noqa: E731
    elif sum(1 for it in rows if it["brand_id"]) >= 0.5 * len(rows):
        method = "marca (ecommerce_brand_id)"
        cat_of = lambda it: it["brand_id"] or "Sem marca"  # noqa: E731
    else:
        method = "heurística: primeira palavra do nome do produto"

        def cat_of(it):
            w = strip_accents((it["name"] or "").strip()).split()
            return w[0].capitalize() if w else "Sem nome"
    total = sum(it["paid"] for it in rows)
    by_cat = defaultdict(lambda: {"revenue": 0.0, "orders": set(), "units": 0.0})
    for it in rows:
        c = by_cat[cat_of(it)]
        c["revenue"] += it["paid"]
        c["orders"].add(it["order_id"])
        c["units"] += it["quantity"]
    cats = sorted(({"category": k, "revenue": r2(v["revenue"]), "share": r4(safe_div(v["revenue"], total)),
                    "orders": len(v["orders"]), "units": r2(v["units"])} for k, v in by_cat.items()),
                  key=lambda x: -x["revenue"])
    by_prod = defaultdict(lambda: {"name": None, "revenue": 0.0, "orders": set(), "units": 0.0, "price": []})
    for it in rows:
        p = by_prod[it["product_id"]]
        p["name"] = p["name"] or it["name"]
        p["revenue"] += it["paid"]
        p["orders"].add(it["order_id"])
        p["units"] += it["quantity"]
        if it["unit_price"]:
            p["price"].append(it["unit_price"])
    prods = [{"product_id": k, "name": v["name"], "revenue": r2(v["revenue"]), "orders": len(v["orders"]), "units": r2(v["units"]),
              "avg_price": r2(statistics.mean(v["price"])) if v["price"] else None} for k, v in by_prod.items()]
    top_rev = sorted(prods, key=lambda x: -x["revenue"])[:10]
    top_ord = sorted(prods, key=lambda x: -x["orders"])[:10]
    # entrada vs recompra
    entry, repurchase = Counter(), Counter()
    if orders:
        first_order = {}
        for o in sorted((o for o in orders if o["approved"] and o["customer"]), key=lambda o: o["time"]):
            first_order.setdefault(o["customer"], o["order_id"])
        first_ids = set(first_order.values())
        cust_of_order = {o["order_id"]: o["customer"] for o in orders if o["customer"]}
        for it in rows:
            if it["order_id"] in first_ids:
                entry[it["product_id"]] += 1
            elif cust_of_order.get(it["order_id"]):
                repurchase[it["product_id"]] += 1
    name_of = {k: v["name"] for k, v in by_prod.items()}
    return {
        "available": True,
        "category_method": method,
        "categories": cats[:15],
        "categories_count": len(cats),
        "products_count": len(prods),
        "top_products_by_revenue": top_rev,
        "top_products_by_orders": top_ord,
        "entry_products": [{"product_id": k, "name": name_of.get(k), "first_orders": v} for k, v in entry.most_common(5)],
        "repurchase_products": [{"product_id": k, "name": name_of.get(k), "repeat_orders": v} for k, v in repurchase.most_common(5)],
        "_price_of": {k: (statistics.mean(v["price"]) if v["price"] else None) for k, v in by_prod.items()},
        "_name_of": name_of,
    }


def affinity(items, orders, min_pair_count):
    if items is None:
        return {"available": False, "reason": "itens de pedido não exportados"}
    appr_ids = {o["order_id"] for o in orders if o["approved"]} if orders else None
    basket = defaultdict(set)
    name_of = {}
    for it in items:
        if appr_ids is not None and it["order_id"] not in appr_ids:
            continue
        basket[it["order_id"]].add(it["product_id"])
        name_of.setdefault(it["product_id"], it["name"])
    n = len(basket)
    if n == 0:
        return {"available": False, "reason": "nenhum item em pedido aprovado"}
    single = Counter()
    pair = Counter()
    multi = 0
    for prods in basket.values():
        ps = sorted(prods)
        for p in ps:
            single[p] += 1
        if len(ps) >= 2:
            multi += 1
            for i in range(len(ps)):
                for j in range(i + 1, len(ps)):
                    pair[(ps[i], ps[j])] += 1
    pairs = []
    for (a, b), c in pair.items():
        if c < min_pair_count:
            continue
        conf_ab = c / single[a]
        conf_ba = c / single[b]
        lift = c * n / (single[a] * single[b])
        pairs.append({"a": a, "a_name": name_of.get(a), "b": b, "b_name": name_of.get(b), "orders_together": c,
                      "support": r4(c / n), "confidence_a_to_b": r4(conf_ab), "confidence_b_to_a": r4(conf_ba), "lift": r2(lift)})
    pairs.sort(key=lambda p: (-p["orders_together"] * p["lift"], -p["orders_together"]))
    return {
        "available": True,
        "orders_analyzed": n,
        "multi_item_orders": multi,
        "multi_item_share": r4(multi / n),
        "min_pair_count": min_pair_count,
        "pairs": pairs[:20],
        "pairs_found": len(pairs),
        "_single": dict(single),
    }


def seasonality(orders, as_of):
    appr = [o for o in orders if o["approved"]]
    if len(appr) < 10:
        return {"available": False, "reason": "menos de 10 pedidos aprovados"}
    first = appr[0]["time"]
    # meses completos: do primeiro mês cheio até o mês anterior ao as_of
    ym = defaultdict(lambda: {"orders": 0, "revenue": 0.0})
    for o in appr:
        k = o["time"].strftime("%Y-%m")
        ym[k]["orders"] += 1
        ym[k]["revenue"] += o["total"]
    first_full = (first.replace(day=1) + timedelta(days=32)).replace(day=1) if first.day > 1 else first.replace(day=1)
    last_full_end = as_of.replace(day=1)
    full_months = [k for k in ym if first_full.strftime("%Y-%m") <= k < last_full_end.strftime("%Y-%m")]
    month_index = None
    monthly = None
    if full_months:
        monthly = [{"month": k, "orders": ym[k]["orders"], "revenue": r2(ym[k]["revenue"])} for k in sorted(full_months)]
        avg_rev = statistics.mean(ym[k]["revenue"] for k in full_months)
        by_cal = defaultdict(list)
        for k in full_months:
            by_cal[int(k[5:7])].append(ym[k]["revenue"])
        month_index = [{"month": m, "label": MONTHS_PT[m - 1], "years": len(v), "avg_revenue": r2(statistics.mean(v)),
                        "index": r2(statistics.mean(v) / avg_rev) if avg_rev else None} for m, v in sorted(by_cal.items())]
    wd = Counter(o["local_time"].weekday() for o in appr)
    wd_rev = defaultdict(float)
    for o in appr:
        wd_rev[o["local_time"].weekday()] += o["total"]
    wd_avg = len(appr) / 7
    weekday_index = [{"weekday": WEEKDAYS_PT[d], "orders": wd.get(d, 0), "revenue": r2(wd_rev.get(d, 0.0)), "index": r2(wd.get(d, 0) / wd_avg)} for d in range(7)]
    hr = Counter(o["local_time"].hour for o in appr)
    hr_avg = len(appr) / 24
    hour_index = [{"hour": h, "orders": hr.get(h, 0), "index": r2(hr.get(h, 0) / hr_avg)} for h in range(24)]
    peak_hours = sorted(hour_index, key=lambda x: -x["orders"])[:3]
    # yoy
    years = defaultdict(float)
    for o in appr:
        years[o["time"].year] += o["total"]
    return {
        "available": True,
        "months_with_data": len(ym),
        "full_months": len(full_months),
        "monthly": monthly,
        "month_index": month_index,
        "peak_months": [m for m in (month_index or []) if m["index"] and m["index"] >= 1.2],
        "weak_months": [m for m in (month_index or []) if m["index"] is not None and m["index"] <= 0.8],
        "weekday_index": weekday_index,
        "peak_weekdays": [w for w in weekday_index if w["index"] >= 1.2],
        "hour_index": hour_index,
        "peak_hours": peak_hours,
        "revenue_by_year": {str(k): r2(v) for k, v in sorted(years.items())},
        "note": "hora local = order_time + fuso informado (--order-tz-offset); confira se order_time está em UTC",
    }


def inventory_analysis(inventory, items, feed, orders, as_of, window_days):
    if inventory is None:
        inv_items = None
        inv_total = None
    else:
        inv_items = inventory.get("items") if isinstance(inventory, dict) else inventory
        inv_total = inventory.get("total") if isinstance(inventory, dict) else len(inv_items or [])
    feed_part = None
    if feed is not None:
        avail = Counter(f["availability"] or "?" for f in feed)
        status = Counter(f["status"] or "?" for f in feed)
        invalid = [f for f in feed if f["validation_errors"] or (f["status"] and f["status"] != "ACTIVE")]
        test_like = [f for f in feed if re.search(r"e2e|teste|test|placehold|example\.com", (f["title"] or "") + " " + (f["brand"] or ""), re.I)]
        feed_part = {"items": len(feed), "availability": dict(avail), "status": dict(status), "invalid_or_inactive": len(invalid),
                     "test_like_items": len(test_like), "usable": len(feed) - len(invalid) - len(test_like) >= 3,
                     "out_of_stock": [f["title"] for f in feed if (f["availability"] or "").startswith("OUT")][:20]}
    if not inv_items:
        return {"available": False, "reason": ("estoque não consultado" if inventory is None else "list_product_inventory devolveu 0 SKUs"),
                "inventory_total": inv_total, "feed": feed_part}
    cutoff = as_of - timedelta(days=window_days)
    appr_ids = {o["order_id"] for o in orders if o["approved"]} if orders else None
    sales_sku = defaultdict(lambda: {"units": 0.0, "revenue": 0.0, "last": None, "price": None})
    sales_prod = defaultdict(lambda: {"units": 0.0, "revenue": 0.0, "last": None, "price": None})
    for it in items or []:
        if appr_ids is not None and it["order_id"] not in appr_ids:
            continue
        if it["time"] is None:
            continue
        for key, store in ((it["sku_id"], sales_sku), (it["product_id"], sales_prod)):
            if not key:
                continue
            s = store[key]
            if it["time"] >= cutoff:
                s["units"] += it["quantity"]
                s["revenue"] += it["paid"]
            if s["last"] is None or it["time"] > s["last"]:
                s["last"] = it["time"]
                s["price"] = it["unit_price"] or s["price"]
    feed_price = {f["item_id"]: f["price"] for f in (feed or []) if f["item_id"] and f["price"]}
    ruptura, parados, unknown, ok = [], [], [], 0
    for inv in inv_items:
        sku = inv.get("sku") or inv.get("platformSkuId")
        prod = inv.get("product") or inv.get("platformProductId")
        qty = inv.get("qty") if "qty" in inv else inv.get("availableQuantity")
        name = inv.get("name") or inv.get("productName")
        variant = inv.get("variant") or inv.get("skuName")
        s = sales_sku.get(sku) or sales_prod.get(prod) or {"units": 0.0, "revenue": 0.0, "last": None, "price": None}
        price = feed_price.get(sku) or feed_price.get(prod) or s["price"]
        rec = {"sku": sku, "product": prod, "name": name, "variant": variant, "qty": qty,
               "units_window": r2(s["units"]), "revenue_window": r2(s["revenue"]),
               "last_sale": s["last"].date().isoformat() if s["last"] else None, "price": r2(price)}
        if qty is None:
            unknown.append(rec)
        elif qty <= 0 and s["units"] > 0:
            daily = s["units"] / window_days
            rec["lost_revenue_30d"] = r2(daily * ASSUMPTIONS["stockout_lookahead_days"] * (price or 0))
            ruptura.append(rec)
        elif qty > 0 and s["units"] == 0:
            rec["stock_value"] = r2(qty * price) if price else None
            parados.append(rec)
        else:
            ok += 1
    ruptura.sort(key=lambda r: -(r.get("lost_revenue_30d") or 0))
    parados.sort(key=lambda r: -(r.get("stock_value") or 0))
    return {
        "available": True,
        "inventory_total": inv_total,
        "skus_analyzed": len(inv_items),
        "window_days": window_days,
        "skus_ok": ok,
        "stockout_with_demand": ruptura[:30],
        "stockout_count": len(ruptura),
        "stockout_lost_revenue_30d": r2(sum(r.get("lost_revenue_30d") or 0 for r in ruptura)),
        "idle_stock": parados[:30],
        "idle_count": len(parados),
        "idle_stock_value": r2(sum(r.get("stock_value") or 0 for r in parados)),
        "idle_value_coverage": r4(safe_div(sum(1 for r in parados if r.get("stock_value") is not None), len(parados))) if parados else None,
        "unknown_quantity": len(unknown),
        "feed": feed_part,
        "note": "cruzamento por platformSkuId = ecommerce_product_sku_id e platformProductId = ecommerce_product_id; não garantido pelo MCP",
    }


def funnel(nav_summary, nav_events, nav_urls, camp_metrics, campaigns):
    out = {"available": False}
    row = None
    if nav_summary:
        row = next((r for r in nav_summary if (null(r.get("dimension_value")) or "all") == "all"), nav_summary[0])
    if row:
        s = to_int(row.get("sessions_count"), 0) or 0
        pv = to_int(row.get("product_views_count"), 0) or 0
        atc = to_int(row.get("add_to_cart_count"), 0) or 0
        co = to_int(row.get("checkout_count"), 0) or 0
        pu = to_int(row.get("purchase_count"), 0) or 0
        steps = [("sessões", s), ("visualizações de produto", pv), ("adições ao carrinho", atc), ("checkouts", co), ("compras", pu)]
        rates = []
        for (na, va), (nb, vb) in zip(steps, steps[1:]):
            rates.append({"from": na, "to": nb, "from_count": va, "to_count": vb, "rate": r4(safe_div(vb, va))})
        valid = [r for r in rates if r["rate"] is not None]
        worst = min(valid, key=lambda r: r["rate"]) if valid else None
        out.update({"available": True, "sessions": s, "devices": to_int(row.get("devices_count"), 0), "pageviews": to_int(row.get("pageviews_count"), 0),
                    "product_views": pv, "add_to_cart": atc, "checkout": co, "purchase": pu, "steps": rates, "biggest_drop": worst,
                    "first_event_at": null(row.get("first_event_at")), "last_event_at": null(row.get("last_event_at")),
                    "tracking_captures_cart": atc > 0 or co > 0 or pu > 0})
    if nav_events:
        out["event_types"] = sorted(({"event": null(r.get("dimension_value")), "events": to_int(r.get("events_count"), 0), "sessions": to_int(r.get("sessions_count"), 0)} for r in nav_events), key=lambda x: -(x["events"] or 0))[:15]
    if nav_urls:
        urls = []
        for r in nav_urls:
            u = null(r.get("dimension_value")) or ""
            urls.append({"url": u.split("?")[0][:120], "full": u[:200], "sessions": to_int(r.get("sessions_count"), 0), "pageviews": to_int(r.get("pageviews_count"), 0), "product_views": to_int(r.get("product_views_count"), 0)})
        out["top_urls"] = sorted(urls, key=lambda x: -(x["sessions"] or 0))[:10]
    if camp_metrics is not None:
        names = {c.get("id"): c for c in (campaigns or [])}
        rows = []
        for r in camp_metrics:
            cid = null(r.get("message_campaign_id"))
            sent = to_int(r.get("sent_messages"), 0) or 0
            rows.append({"campaign_id": cid, "name": (names.get(cid) or {}).get("name"), "status": (names.get(cid) or {}).get("status"),
                         "sent": sent, "delivered": to_int(r.get("delivered_messages"), 0), "opened": to_int(r.get("opened_messages"), 0),
                         "clicked": to_int(r.get("clicked_messages"), 0), "bounced": to_int(r.get("bounced_messages"), 0),
                         "complained": to_int(r.get("complained_messages"), 0), "unsubscribed": to_int(r.get("unsubscribed_messages"), 0),
                         "delivery_rate": r4(to_float(r.get("delivery_rate"))), "open_rate": r4(to_float(r.get("open_rate"))),
                         "click_rate": r4(to_float(r.get("click_rate"))), "bounce_rate": r4(to_float(r.get("bounce_rate"))),
                         "complaint_rate": r4(to_float(r.get("complaint_rate"))), "unsubscribe_rate": r4(to_float(r.get("unsubscribe_rate")))})
        rows.sort(key=lambda x: -x["sent"])
        tot_sent = sum(r["sent"] for r in rows)
        alerts = []
        for r in rows:
            if r["sent"] >= 50 and (r["bounce_rate"] or 0) > 0.02:
                alerts.append(f"bounce {r['bounce_rate']:.1%} na campanha {r['name'] or r['campaign_id']}")
            if r["sent"] >= 50 and (r["complaint_rate"] or 0) > 0.001:
                alerts.append(f"reclamações {r['complaint_rate']:.2%} na campanha {r['name'] or r['campaign_id']}")
        out["campaigns"] = {"available": True, "count": len(rows), "total_sent": tot_sent,
                            "weighted_open_rate": r4(safe_div(sum((r["opened"] or 0) for r in rows), sum((r["delivered"] or 0) for r in rows))),
                            "weighted_click_rate": r4(safe_div(sum((r["clicked"] or 0) for r in rows), sum((r["delivered"] or 0) for r in rows))),
                            "rows": rows[:20], "alerts": alerts}
    if campaigns is not None:
        by = Counter(f"{c.get('status')}|{c.get('trigger')}" for c in campaigns)
        out["campaign_inventory"] = {"total": len(campaigns), "by_status_trigger": dict(by),
                                     "active": [{"id": c.get("id"), "name": c.get("name"), "trigger": c.get("trigger")} for c in campaigns if c.get("status") == "active"][:20]}
    if not out["available"]:
        out["reason"] = "navegação não exportada"
    return out


def voice_of_customer(kbs):
    if kbs is None:
        return {"available": False, "reason": "bases de conhecimento não consultadas"}
    if not kbs:
        return {"available": False, "reason": "nenhuma base de conhecimento cadastrada"}
    themes = defaultdict(lambda: {"count": 0, "scores": [], "names": []})
    promises = []
    for kb in kbs:
        text = " ".join(str(kb.get(k) or "") for k in ("name", "purpose", "keywords", "content", "mainRules")).lower()
        text_na = strip_accents(text)
        best, best_hits = "outros", 0
        for theme, kws in THEMES.items():
            hits = sum(text_na.count(strip_accents(k)) for k in kws)
            # o nome pesa mais
            hits += 3 * sum(1 for k in kws if strip_accents(k) in strip_accents(str(kb.get("name") or "").lower()))
            if hits > best_hits:
                best, best_hits = theme, hits
        t = themes[best]
        t["count"] += 1
        if kb.get("score") is not None:
            t["scores"].append(float(kb["score"]))
        t["names"].append(kb.get("name"))
        for m in re.finditer(r"frete\s+gr[áa]tis[^.\n]{0,60}?r\$\s?(\d+[.,]?\d*)", text):
            promises.append({"type": "frete grátis acima de", "value": f"R$ {m.group(1)}", "source": kb.get("name")})
        for m in re.finditer(r"(\d{1,2})\s?x\s+sem\s+juros", text):
            promises.append({"type": "parcelamento sem juros", "value": f"{m.group(1)}x", "source": kb.get("name")})
        for m in re.finditer(r"(\d{1,3})\s+dias\s+(?:corridos\s+)?(?:para|de)\s+(?:troca|devolu)", text):
            promises.append({"type": "prazo de troca", "value": f"{m.group(1)} dias", "source": kb.get("name")})
    rows = []
    for theme, t in themes.items():
        rows.append({"theme": theme, "label": THEME_LABELS.get(theme, theme), "bases": t["count"],
                     "avg_quality": r2(statistics.mean(t["scores"])) if t["scores"] else None, "examples": t["names"][:4]})
    rows.sort(key=lambda r: -r["bases"])
    scored = [float(k["score"]) for k in kbs if k.get("score") is not None]
    weak = sorted((k for k in kbs if k.get("score") is not None), key=lambda k: float(k["score"]))[:5]
    seen = set()
    uniq_promises = []
    for p in promises:
        key = (p["type"], p["value"])
        if key not in seen:
            seen.add(key)
            uniq_promises.append(p)
    return {
        "available": True,
        "bases": len(kbs),
        "avg_quality": r2(statistics.mean(scored)) if scored else None,
        "themes": rows,
        "weakest_bases": [{"name": k.get("name"), "score": k.get("score")} for k in weak],
        "promises": uniq_promises[:15],
        "note": "o MCP não expõe conversas; temas inferidos do que a loja precisou documentar para o atendimento",
    }


def opportunities(res, orders, items):
    ops = []
    k = res.get("kpis") or {}
    aov = k.get("aov") if k.get("available") else None
    rf = res.get("rfm") or {}
    seg = {s["segment"]: s for s in rf.get("segments", [])} if rf.get("available") else {}
    A = ASSUMPTIONS

    def add(name, target, size, size_unit, potential, premises, effort, skill, how):
        ops.append({"opportunity": name, "target": target, "size": size, "size_unit": size_unit,
                    "potential_revenue": r2(potential) if potential is not None else None, "premises": premises,
                    "effort": effort, "skill": skill, "first_step": how})

    if seg:
        n = seg["Novo"]["customers"]
        if n:
            add("Jornada de 2ª compra para Novos", "Novo", n, "clientes", n * A["second_purchase_conversion"] * (seg["Novo"]["aov"] or aov or 0),
                {"conversão da jornada": A["second_purchase_conversion"], "ticket": seg["Novo"]["aov"] or aov, "janela": "até 1,5 × ciclo de recompra"},
                "médio", "adstart-journey-builder + adstart-email-template", "pós-compra útil em D+3, complemento em D+14, incentivo pequeno com prazo no p50 do tempo até a 2ª compra")
        n = seg["Em risco"]["customers"]
        hv = rf.get("high_value_at_risk", {})
        n_hv = hv.get("customers", 0)
        if n - n_hv > 0:
            add("Reativar Em risco", "Em risco", n - n_hv, "clientes", (n - n_hv) * A["at_risk_conversion"] * (seg["Em risco"]["aov"] or aov or 0),
                {"conversão": A["at_risk_conversion"], "ticket": seg["Em risco"]["aov"] or aov, "toques": "2 a 3 em 30 dias"},
                "baixo", "adstart-audience-builder + adstart-email-template", "'o que mudou desde sua última compra' + prova social; benefício médio com prazo de 7 dias")
        if n_hv:
            add("Resgate pessoal de clientes de alto valor Em risco", "Em risco (high_value_at_risk)", n_hv, "clientes", n_hv * A["high_value_at_risk_conversion"] * (hv.get("aov") or aov or 0),
                {"conversão com contato pessoal": A["high_value_at_risk_conversion"], "ticket": hv.get("aov") or aov},
                "baixo", "adstart-whatsapp-template + adstart-journey-builder", "lista nominal para o time; WhatsApp pessoal, sem cupom, perguntando o que faltou")
        n = seg["Hibernando"]["customers"]
        if n:
            add("Reativação única + sunset de Hibernando", "Hibernando", n, "clientes", n * A["hibernating_conversion"] * (seg["Hibernando"]["aov"] or aov or 0),
                {"conversão": A["hibernating_conversion"], "ticket": seg["Hibernando"]["aov"] or aov, "depois": "sunset para proteger a entregabilidade"},
                "baixo", "adstart-audience-builder + adstart-email-template", "uma oferta forte com prazo curto; quem não abrir sai da base promocional")
        n = seg["Campeão"]["customers"]
        if n:
            add("Programa VIP para Campeões (acesso antecipado, indicação)", "Campeão", n, "clientes", n * (seg["Campeão"]["avg_monetary"] or 0) * A["champion_uplift"],
                {"uplift no gasto": A["champion_uplift"], "gasto médio histórico": seg["Campeão"]["avg_monetary"]},
                "médio", "adstart-crm-strategy", "acesso antecipado nas datas ★★★, pedido de avaliação e indicação; nada de cupom")
        n = seg["Fiel"]["customers"]
        if n:
            add("Reposição no ciclo e cross-sell para Fiéis", "Fiel", n, "clientes", n * A["loyal_replenishment_conversion"] * (seg["Fiel"]["aov"] or aov or 0),
                {"conversão": A["loyal_replenishment_conversion"], "ticket": seg["Fiel"]["aov"] or aov, "gatilho": "ciclo de recompra C"},
                "médio", "adstart-journey-builder", "lembrete em C − 7 dias com o produto recorrente e o complemento de maior lift")
        leads = rf.get("leads_without_purchase")
        if leads:
            add("Boas-vindas e 1ª compra para Leads", "Lead (cadastro sem compra)", leads, "contatos", leads * A["lead_conversion"] * (aov or 0),
                {"conversão": A["lead_conversion"], "ticket": aov}, "baixo", "adstart-journey-builder + adstart-email-template",
                "série de 3 emails em 7 dias: promessa da marca, best-sellers, prova social")
    af = res.get("affinity") or {}
    cp = res.get("categories") or {}
    if af.get("available") and af.get("pairs") and orders and items:
        price_of = cp.get("_price_of", {})
        bought = defaultdict(set)
        cust_of = {o["order_id"]: o["customer"] for o in orders if o["approved"] and o["customer"]}
        for it in items:
            c = cust_of.get(it["order_id"])
            if c:
                bought[c].add(it["product_id"])
        total, detail = 0.0, []
        for p in af["pairs"][:5]:
            for a, b, conf in ((p["a"], p["b"], p["confidence_a_to_b"]), (p["b"], p["a"], p["confidence_b_to_a"])):
                n_ab = sum(1 for s in bought.values() if a in s and b not in s)
                pb = price_of.get(b) or 0
                val = n_ab * (conf or 0) * A["cross_sell_capture"] * pb
                total += val
                detail.append({"bought": cp.get("_name_of", {}).get(a, a), "offer": cp.get("_name_of", {}).get(b, b), "customers": n_ab, "confidence": conf, "price": r2(pb), "potential": r2(val)})
        detail.sort(key=lambda d: -(d["potential"] or 0))
        if total > 0:
            add("Cross-sell pelos pares de maior afinidade", "quem comprou A e não B", sum(d["customers"] for d in detail[:5]), "clientes", total,
                {"captura da confiança natural": A["cross_sell_capture"], "pares": detail[:5]}, "baixo", "adstart-email-template",
                "email pós-compra e de recompra com o complemento certo (Products com o par)")
    fu = res.get("funnel") or {}
    if fu.get("available") and fu.get("tracking_captures_cart") and (fu.get("add_to_cart") or 0) > (fu.get("purchase") or 0):
        lost = fu["add_to_cart"] - (fu.get("purchase") or 0)
        add("Recuperação de carrinho abandonado", "sessões com carrinho sem compra", lost, "sessões no período", lost * A["cart_recovery_rate"] * (aov or 0),
            {"recuperação": A["cart_recovery_rate"], "ticket": aov, "período": "o da exportação de navegação"}, "baixo", "adstart-journey-builder",
            "fluxo trigger cart: 1h e 24h, sem cupom no 1º toque")
    inv = res.get("inventory") or {}
    if inv.get("available") and inv.get("stockout_count"):
        add("Repor SKUs em ruptura com demanda", "estoque", inv["stockout_count"], "SKUs", inv.get("stockout_lost_revenue_30d"),
            {"venda perdida": f"velocidade dos últimos {inv.get('window_days')} dias × {A['stockout_lookahead_days']} dias × preço"}, "alto (compras)", "adstart-catalog-intel",
            "lista para compras; enquanto isso, 'avise-me quando chegar' e substitutos nas peças")
    if inv.get("available") and inv.get("idle_count"):
        add("Desovar SKUs parados (caixa, não receita incremental)", "estoque", inv["idle_count"], "SKUs", inv.get("idle_stock_value"),
            {"valor": "saldo × preço do feed; não é receita nova", "cobertura de preço": inv.get("idle_value_coverage")}, "médio", "adstart-campaign-calendar",
            "liquidação para Hibernando e Em risco (quem não vê a coleção atual não percebe que é saldão)")
    se = res.get("seasonality") or {}
    if se.get("available") and se.get("peak_months") and k.get("available"):
        for m in se["peak_months"][:2]:
            add(f"Planejar o pico de {m['label']} (índice {m['index']})", "toda a base", m["avg_revenue"], "R$ receita média do mês", (m["avg_revenue"] or 0) * A["seasonal_crm_uplift"],
                {"uplift do CRM no pico": A["seasonal_crm_uplift"], "receita média do mês": m["avg_revenue"]}, "médio", "adstart-campaign-calendar",
                "T-45 antes do mês: audiências, ofertas e produtos-herói conferidos com estoque")
    vo = res.get("voice") or {}
    if vo.get("available") and vo.get("themes"):
        top = vo["themes"][0]
        add(f"Responder a objeção mais frequente ({top['label']}) nas peças e no site", "toda a base", top["bases"], "bases de conhecimento", None,
            {"sem estimativa": "efeito indireto: menos troca, menos abandono"}, "baixo", "adstart-email-template + adstart-knowledge-base-curator",
            "bloco de objeções no email (ex.: guia de escolha do produto) e base de conhecimento revisada")
    ops.sort(key=lambda o: -(o["potential_revenue"] or -1))
    for i, o in enumerate(ops, 1):
        o["rank"] = i
    return ops


# --------------------------------------------------------------------------- orchestration

def sources_table(data_dir, present, meta):
    rows = []

    def st(name, cap, key, extra=""):
        p = present.get(key)
        if p is None:
            status = "não consultado"
        elif p == 0:
            status = "vazio"
        else:
            status = "ok"
        rows.append({"source": name, "capability": cap, "status": status, "rows": p, "note": extra})

    st("Pedidos", "ecommerce_orders", "orders", f"{meta.get('approved_orders', 0)} aprovados" if present.get("orders") else "")
    st("Itens de pedido", "ecommerce_order_products", "items")
    st("Clientes", "customers", "customers")
    st("Feed de produtos", "product_feed_items", "feed")
    st("Estoque", "list_product_inventory", "inventory")
    st("Navegação (resumo)", "navigation_event_metrics groupBy=summary", "nav_summary")
    st("Navegação (eventos)", "navigation_event_metrics groupBy=event_type", "nav_events")
    st("Navegação (URLs)", "navigation_event_metrics groupBy=url", "nav_urls")
    st("GA4", "ga4_data", "ga4")
    st("Campanhas (inventário)", "list_message_campaigns", "campaigns")
    st("Campanhas (métricas)", "message_campaign_metrics", "campaign_metrics")
    st("Bases de conhecimento", "list_knowledge_bases + get_knowledge_base_quality", "knowledge_bases")
    rows.append({"source": "Conversas de atendimento", "capability": "(não existe no MCP)", "status": "indisponível", "rows": None, "note": "só bases de conhecimento"})
    return rows


def analyze(data_dir, as_of, window_days, tz_offset, min_pair_count, approved, categories_path=None, segment_rules=None):
    p = lambda n: os.path.join(data_dir, n)  # noqa: E731
    raw_orders = read_csv(p("ecommerce_orders.csv"))
    raw_items = read_csv(p("ecommerce_order_products.csv"))
    raw_customers = read_csv(p("customers.csv"))
    raw_feed = read_csv(p("product_feed_items.csv"))
    inventory = read_json(p("inventory.json"))
    nav_summary = read_csv(p("navigation_summary.csv"))
    nav_events = read_csv(p("navigation_event_type.csv"))
    nav_urls = read_csv(p("navigation_url.csv"))
    camp_metrics = read_csv(p("message_campaign_metrics.csv"))
    campaigns = read_json(p("campaigns.json"))
    kbs = read_json(p("knowledge_bases.json"))
    ga4 = read_csv(p("ga4.csv"))
    cat_map = load_categories(categories_path or p("categories.csv"))

    orders, meta = load_orders(raw_orders, approved, tz_offset)
    orders = orders or []
    items = load_items(raw_items)
    customers = load_customers(raw_customers)
    feed = load_feed(raw_feed)

    present = {
        "orders": None if raw_orders is None else len(raw_orders),
        "items": None if raw_items is None else len(raw_items),
        "customers": None if raw_customers is None else len(raw_customers),
        "feed": None if raw_feed is None else len(raw_feed),
        "inventory": None if inventory is None else len((inventory.get("items") if isinstance(inventory, dict) else inventory) or []),
        "nav_summary": None if nav_summary is None else len(nav_summary),
        "nav_events": None if nav_events is None else len(nav_events),
        "nav_urls": None if nav_urls is None else len(nav_urls),
        "ga4": None if ga4 is None else len(ga4),
        "campaigns": None if campaigns is None else len(campaigns),
        "campaign_metrics": None if camp_metrics is None else len(camp_metrics),
        "knowledge_bases": None if kbs is None else len(kbs),
    }
    res = {
        "version": VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "as_of": as_of.date().isoformat(),
        "data_dir": os.path.abspath(data_dir),
        "window_days": window_days,
        "approved_statuses": list(approved),
        "order_tz_offset_hours": tz_offset,
        "assumptions": ASSUMPTIONS,
        "sources": sources_table(data_dir, present, meta),
        "orders_meta": meta,
        "customers_file": ({"rows": len(customers), "with_email": sum(1 for c in customers if c["has_email"]), "with_phone": sum(1 for c in customers if c["has_phone"]),
                            "with_orders_amount_gt0": sum(1 for c in customers if c["orders_amount"] > 0), "ltv_sum": r2(sum(c["ltv"] for c in customers))} if customers is not None else None),
    }
    res["kpis"] = kpis(orders, items, as_of, window_days) if orders else {"available": False, "reason": "pedidos não exportados ou vazios"}
    res["rfm"] = rfm(orders, customers, as_of, segment_rules) if orders else {"available": False, "reason": "pedidos não exportados ou vazios"}
    res["cohorts"] = cohorts(orders, as_of) if orders else {"available": False, "reason": "pedidos não exportados ou vazios"}
    res["categories"] = categories_and_products(items, orders, cat_map)
    res["affinity"] = affinity(items, orders, min_pair_count)
    res["seasonality"] = seasonality(orders, as_of) if orders else {"available": False, "reason": "pedidos não exportados ou vazios"}
    res["inventory"] = inventory_analysis(inventory, items, feed, orders, as_of, window_days)
    res["funnel"] = funnel(nav_summary, nav_events, nav_urls, camp_metrics, campaigns)
    res["voice"] = voice_of_customer(kbs)
    res["opportunities"] = opportunities(res, orders, items)
    # limpa chaves internas
    for key in ("_price_of", "_name_of"):
        res["categories"].pop(key, None)
    res["affinity"].pop("_single", None)
    per_customer = res["rfm"].pop("per_customer", None) if res["rfm"].get("available") else None
    res["rfm"]["per_customer_file"] = None
    return res, per_customer


# --------------------------------------------------------------------------- markdown

def brl(x):
    if x is None:
        return "n/d"
    s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def pct(x, digits=1):
    if x is None:
        return "n/d"
    return f"{x * 100:.{digits}f}%".replace(".", ",")


def num(x):
    if x is None:
        return "n/d"
    if isinstance(x, float) and not x.is_integer():
        return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{int(x):,}".replace(",", ".")


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join("" if c is None else str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def seg_name(s):
    """Nome do segmento para relatório: o do usuário com o do plugin entre parênteses, quando houver label."""
    lab = s.get("label") or s["segment"]
    return lab if lab == s["segment"] else f"{lab} ({s['segment']})"


def render_md(res):
    L = []
    L.append(f"# Análise 360 (saída do script v{res['version']})\n")
    L.append(f"Data de referência: {res['as_of']} · janela: {res['window_days']} dias · pasta: `{res['data_dir']}`\n")
    L.append("## Fontes\n")
    L.append(table(["Fonte", "Capability", "Status", "Linhas", "Obs."], [[s["source"], s["capability"], s["status"], num(s["rows"]) if s["rows"] is not None else "", s["note"]] for s in res["sources"]]))
    cf = res.get("customers_file")
    if cf:
        L.append(f"\nArquivo de clientes: {num(cf['rows'])} registros · {num(cf['with_email'])} com email · {num(cf['with_phone'])} com telefone · {num(cf['with_orders_amount_gt0'])} com orders_amount > 0 · LTV somado {brl(cf['ltv_sum'])}.")
    k = res["kpis"]
    L.append("\n## Operação em números\n")
    if not k.get("available"):
        L.append(f"Não disponível: {k.get('reason')}")
    else:
        L.append(table(["Indicador", "Valor"], [
            ["Período com pedidos aprovados", f"{k['period_start']} a {k['period_end']}"],
            ["Pedidos aprovados", num(k["orders"])], ["Receita", brl(k["revenue"])], ["Ticket médio", brl(k["aov"])],
            ["Itens por pedido", num(k["items_per_order"])], ["Frete médio", brl(k["avg_shipping"])],
            ["Clientes compradores", num(k["buyers"])], ["Pedidos por cliente", num(k["orders_per_buyer"])],
            ["Clientes com 2+ pedidos", f"{num(k['repeat_buyers'])} ({pct(k['repeat_buyer_rate'])})"],
            ["Receita vinda de recompra", pct(k["repeat_revenue_share"])],
            ["Parcelamento médio", num(k["avg_installments"])], ["Pedidos parcelados", pct(k["installments_gt1_share"])],
            ["Pedidos sem email/telefone", num(k["orders_without_customer_key"])],
            [f"Últimos {k['window_days']} dias", f"{num(k['last_window']['orders'])} pedidos · {brl(k['last_window']['revenue'])} · {num(k['last_window']['customers'])} clientes"],
            [f"{k['window_days']} dias anteriores", f"{num(k['previous_window']['orders'])} pedidos · {brl(k['previous_window']['revenue'])} · {num(k['previous_window']['customers'])} clientes"],
        ]))
        L.append("\nPagamento: " + ", ".join(f"{m['method']} {pct(m['share'])}" for m in k["payment_mix"]))
        L.append("\nOrigem: " + ", ".join(f"{m['origin']} {pct(m['share'])}" for m in k["origin_mix"]))
        L.append("\nUF: " + ", ".join(f"{m['state']} {pct(m['share'])}" for m in k["top_states"]))
        L.append("\nStatus (todos os pedidos): " + ", ".join(f"{s} {n}" for s, n in sorted(k["status_counts_all"].items())))
    rf = res["rfm"]
    L.append("\n## RFM e segmentos\n")
    if not rf.get("available"):
        L.append(f"Não disponível: {rf.get('reason')}")
    else:
        sr = rf.get("segment_rules") or {}
        if sr and sr.get("source") != "padrão do plugin":
            L.append(f"Segmentos com os cortes do usuário ({sr.get('source')}): Em risco a partir de {num(sr.get('at_risk_cut_days'))} dias, Hibernando a partir de {num(sr.get('hibernating_cut_days'))} dias, Fiel com {sr.get('loyal_min_orders')}+ pedidos, Campeão com {sr.get('champion_min_orders')}+ pedidos e " + (f"gasto ≥ {brl(sr.get('champion_min_monetary'))}" if sr.get('champion_min_monetary') is not None else f"gasto no top {pct(sr.get('champion_top_share'))}") + ". Nomes do usuário entre parênteses com o segmento do plugin.\n")
        L.append(f"Ciclo de recompra C = {num(rf['repurchase_cycle_days'])} dias ({'observado' if rf['repurchase_cycle_source'] == 'observed' else 'declarado ou padrão do tipo de operação; premissa a confirmar' if rf['repurchase_cycle_source'] == 'declared' else 'padrão, menos de 30 clientes recorrentes'}; {num(rf['repeaters_for_cycle'])} clientes com 2+ pedidos). Top 20% de gasto a partir de {brl(rf['monetary_top20_threshold'])}.\n")
        L.append(table(["Segmento", "Clientes", "% base", "Receita", "% receita", "Ticket", "Recência média (d)", "Freq. média", "Alto valor"],
                       [[seg_name(s), num(s["customers"]), pct(s["share_customers"]), brl(s["revenue"]), pct(s["share_revenue"]), brl(s["aov"]), num(s["avg_recency_days"]), num(s["avg_frequency"]), num(s["high_value"])] for s in rf["segments"]]))
        hv = rf["high_value_at_risk"]
        L.append(f"\nClientes de alto valor Em risco: {num(hv['customers'])} (receita histórica {brl(hv['revenue'])}). Leads sem compra no CSV de clientes: {num(rf['leads_without_purchase'])}. Clientes sem email nem telefone: {num(rf['customers_without_contact_key'])}.")
    co = res["cohorts"]
    L.append("\n## Recompra e coortes\n")
    if not co.get("available"):
        L.append(f"Não disponível: {co.get('reason')}")
    else:
        d = co["days_to_second_order"]
        if d:
            L.append(f"Tempo até a 2ª compra: p25 {num(d['p25'])} d · p50 {num(d['p50'])} d · p75 {num(d['p75'])} d ({num(co['customers_with_second_order'])} de {num(co['customers'])} clientes voltaram). Recompra geral: " + ", ".join(f"{w} {pct(v)}" for w, v in co["overall_repurchase"].items()) + ".\n")
        else:
            L.append("Nenhum cliente com 2ª compra ainda.\n")
        L.append(table(["Coorte (1ª compra)", "Clientes", "30d", "60d", "90d", "180d"], [[r["cohort"], num(r["customers"]), pct(r["repurchase_30d"]), pct(r["repurchase_60d"]), pct(r["repurchase_90d"]), pct(r["repurchase_180d"])] for r in co["cohorts"][-18:]]))
        if co.get("trend"):
            L.append(f"\nTendência (recompra em 90 d): coortes recentes {pct(co['trend']['recent_90d'])} vs antigas {pct(co['trend']['older_90d'])}.")
    cp = res["categories"]
    L.append("\n## Produtos e categorias\n")
    if not cp.get("available"):
        L.append(f"Não disponível: {cp.get('reason')}")
    else:
        L.append(f"Categoria obtida por: **{cp['category_method']}** ({num(cp['categories_count'])} categorias, {num(cp['products_count'])} produtos).\n")
        L.append(table(["Categoria", "Receita", "% receita", "Pedidos", "Unidades"], [[c["category"], brl(c["revenue"]), pct(c["share"]), num(c["orders"]), num(c["units"])] for c in cp["categories"]]))
        L.append("\nTop produtos por receita:\n")
        L.append(table(["Produto", "Receita", "Pedidos", "Unid.", "Preço médio"], [[p["name"], brl(p["revenue"]), num(p["orders"]), num(p["units"]), brl(p["avg_price"])] for p in cp["top_products_by_revenue"]]))
        if cp["entry_products"]:
            L.append("\nProdutos de entrada (1ª compra): " + "; ".join(f"{p['name']} ({num(p['first_orders'])})" for p in cp["entry_products"]))
        if cp["repurchase_products"]:
            L.append("\nProdutos de recompra: " + "; ".join(f"{p['name']} ({num(p['repeat_orders'])})" for p in cp["repurchase_products"]))
    af = res["affinity"]
    L.append("\n## Afinidade (comprados juntos)\n")
    if not af.get("available"):
        L.append(f"Não disponível: {af.get('reason')}")
    else:
        L.append(f"{num(af['orders_analyzed'])} pedidos, {pct(af['multi_item_share'])} com 2+ produtos; {num(af['pairs_found'])} pares com pelo menos {af['min_pair_count']} ocorrências.\n")
        L.append(table(["A", "B", "Juntos", "Suporte", "Conf. A→B", "Conf. B→A", "Lift"], [[p["a_name"], p["b_name"], num(p["orders_together"]), pct(p["support"]), pct(p["confidence_a_to_b"]), pct(p["confidence_b_to_a"]), num(p["lift"])] for p in af["pairs"][:10]]))
    se = res["seasonality"]
    L.append("\n## Sazonalidade própria\n")
    if not se.get("available"):
        L.append(f"Não disponível: {se.get('reason')}")
    else:
        if se["month_index"]:
            L.append(table(["Mês", "Anos", "Receita média", "Índice"], [[m["label"], num(m["years"]), brl(m["avg_revenue"]), num(m["index"])] for m in se["month_index"]]))
        else:
            L.append("Sem mês completo de histórico para índice mensal.")
        L.append("\n" + table(["Dia", "Pedidos", "Receita", "Índice"], [[w["weekday"], num(w["orders"]), brl(w["revenue"]), num(w["index"])] for w in se["weekday_index"]]))
        L.append("\nHoras de pico (hora local): " + ", ".join(f"{h['hour']}h ({num(h['orders'])})" for h in se["peak_hours"]) + f". {se['note']}.")
        L.append("\nReceita por ano: " + ", ".join(f"{y} {brl(v)}" for y, v in se["revenue_by_year"].items()))
    inv = res["inventory"]
    L.append("\n## Estoque\n")
    if not inv.get("available"):
        L.append(f"Não disponível: {inv.get('reason')}")
    else:
        L.append(f"{num(inv['skus_analyzed'])} SKUs: {num(inv['skus_ok'])} ok · {num(inv['stockout_count'])} em ruptura com demanda (venda perdida estimada em 30 d: {brl(inv['stockout_lost_revenue_30d'])}) · {num(inv['idle_count'])} parados (valor a preço de feed: {brl(inv['idle_stock_value'])}, cobertura de preço {pct(inv['idle_value_coverage'])}) · {num(inv['unknown_quantity'])} com saldo desconhecido.\n")
        if inv["stockout_with_demand"]:
            L.append(table(["SKU em ruptura", "Produto", f"Unid. {inv['window_days']}d", "Última venda", "Venda perdida 30d"], [[r["sku"], f"{r['name']} {r['variant'] or ''}".strip(), num(r["units_window"]), r["last_sale"], brl(r.get("lost_revenue_30d"))] for r in inv["stockout_with_demand"][:10]]))
        if inv["idle_stock"]:
            L.append("\n" + table(["SKU parado", "Produto", "Saldo", "Última venda", "Valor"], [[r["sku"], f"{r['name']} {r['variant'] or ''}".strip(), num(r["qty"]), r["last_sale"] or "nunca", brl(r.get("stock_value"))] for r in inv["idle_stock"][:10]]))
    if inv.get("feed"):
        f = inv["feed"]
        L.append(f"\nFeed: {num(f['items'])} itens · disponibilidade {f['availability']} · inválidos/inativos {num(f['invalid_or_inactive'])} · itens de teste {num(f['test_like_items'])} · utilizável para vitrines: {'sim' if f['usable'] else 'não'}.")
    fu = res["funnel"]
    L.append("\n## Funil e navegação\n")
    if not fu.get("available"):
        L.append(f"Não disponível: {fu.get('reason')}")
    else:
        L.append(f"Período {fu.get('first_event_at')} a {fu.get('last_event_at')}: {num(fu['sessions'])} sessões, {num(fu['devices'])} dispositivos, {num(fu['pageviews'])} pageviews.\n")
        L.append(table(["De", "Para", "De (n)", "Para (n)", "Taxa"], [[s["from"], s["to"], num(s["from_count"]), num(s["to_count"]), pct(s["rate"])] for s in fu["steps"]]))
        if fu.get("biggest_drop"):
            L.append(f"\nMaior salto: {fu['biggest_drop']['from']} → {fu['biggest_drop']['to']} ({pct(fu['biggest_drop']['rate'])}).")
        if not fu.get("tracking_captures_cart"):
            L.append("\nO rastreamento não registra carrinho/checkout/compra neste período: funil de compra indisponível (verifique o SDK na loja).")
        if fu.get("event_types"):
            L.append("\nEventos: " + ", ".join(f"{e['event']} {num(e['events'])}" for e in fu["event_types"][:10]))
        if fu.get("top_urls"):
            L.append("\n" + table(["URL (top)", "Sessões", "Pageviews"], [[u["url"], num(u["sessions"]), num(u["pageviews"])] for u in fu["top_urls"]]))
    if fu.get("campaigns"):
        c = fu["campaigns"]
        L.append(f"\nCampanhas de mensagem no período: {num(c['count'])} com envio, {num(c['total_sent'])} mensagens; abertura ponderada {pct(c['weighted_open_rate'])}, clique {pct(c['weighted_click_rate'])}.\n")
        L.append(table(["Campanha", "Status", "Enviadas", "Entrega", "Abertura", "Clique", "Bounce", "Reclamação"], [[(r["name"] or r["campaign_id"]), r["status"] or "", num(r["sent"]), pct(r["delivery_rate"]), pct(r["open_rate"]), pct(r["click_rate"]), pct(r["bounce_rate"]), pct(r["complaint_rate"], 2)] for r in c["rows"][:10]]))
        if c["alerts"]:
            L.append("\nAlertas: " + "; ".join(c["alerts"]))
    if fu.get("campaign_inventory"):
        ci = fu["campaign_inventory"]
        L.append(f"\nInventário de campanhas: {num(ci['total'])} ({', '.join(f'{k} {v}' for k, v in ci['by_status_trigger'].items())}); ativas: " + (", ".join(a["name"] for a in ci["active"]) or "nenhuma"))
    vo = res["voice"]
    L.append("\n## Voz do cliente (bases de conhecimento)\n")
    if not vo.get("available"):
        L.append(f"Não disponível: {vo.get('reason')}")
    else:
        L.append(f"{num(vo['bases'])} bases, qualidade média {num(vo['avg_quality'])}/10. {vo['note']}.\n")
        L.append(table(["Tema", "Bases", "Qualidade média", "Exemplos"], [[t["label"], num(t["bases"]), num(t["avg_quality"]), "; ".join(x for x in t["examples"] if x)] for t in vo["themes"]]))
        if vo["promises"]:
            L.append("\nPromessas da loja encontradas: " + "; ".join(f"{p['type']} {p['value']} ({p['source']})" for p in vo["promises"]))
        if vo["weakest_bases"]:
            L.append("\nBases mais fracas: " + "; ".join(f"{b['name']} ({b['score']})" for b in vo["weakest_bases"]))
    L.append("\n## Oportunidades ranqueadas\n")
    if not res["opportunities"]:
        L.append("Nenhuma oportunidade calculável com os dados disponíveis.")
    else:
        L.append(table(["#", "Oportunidade", "Alvo", "Tamanho", "Receita potencial", "Esforço", "Skill"], [[o["rank"], o["opportunity"], o["target"], f"{num(o['size'])} {o['size_unit']}", brl(o["potential_revenue"]) if o["potential_revenue"] is not None else "sem estimativa", o["effort"], o["skill"]] for o in res["opportunities"]]))
        L.append("\nPremissas por oportunidade:\n")
        for o in res["opportunities"]:
            prem = "; ".join(f"{k} = {v if not isinstance(v, list) else f'{len(v)} itens (ver JSON)'}" for k, v in o["premises"].items())
            L.append(f"- **{o['rank']}. {o['opportunity']}**: {prem}. Primeiro passo: {o['first_step']}.")
    L.append("\n## Premissas globais\n")
    L.append("- Status aprovados: " + ", ".join(res["approved_statuses"]))
    L.append(f"- Fuso aplicado a order_time para hora/dia local: {res['order_tz_offset_hours']:+d} h")
    L.append("- " + "; ".join(f"{k} = {v}" for k, v in res["assumptions"].items()))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data_dir")
    ap.add_argument("--as-of", default=None, help="data de referência AAAA-MM-DD (padrão: hoje)")
    ap.add_argument("--window-days", type=int, default=90)
    ap.add_argument("--order-tz-offset", type=int, default=-3, help="horas a somar a order_time para obter hora local (padrão -3: order_time em UTC, loja em Brasília)")
    ap.add_argument("--min-pair-count", type=int, default=3)
    ap.add_argument("--approved", default=",".join(DEFAULT_APPROVED))
    ap.add_argument("--categories", default=None, help="CSV product_id,category (opcional)")
    ap.add_argument("--default-cycle-days", type=int, default=None, help="ciclo de recompra, em dias, quando não dá para observar: o que o usuário declarou ou o padrão do tipo de operação (shared/tipos-de-operacao.md); sem isso, 60")
    ap.add_argument("--segment-rules", default=None, help="segment-rules.json com os cortes e nomes de segmento do usuário (opcional; ver shared/rfm-e-segmentos.md)")
    ap.add_argument("--out", default=None, help="caminho do analysis.json (padrão: <data_dir>/../analysis.json)")
    ap.add_argument("--md", default=None, help="caminho do analysis.md (padrão: ao lado do JSON)")
    ap.add_argument("--per-customer", default=None, help="salva RFM por cliente em JSON (padrão: ao lado do JSON)")
    args = ap.parse_args(argv)
    if args.default_cycle_days:
        global DEFAULT_CYCLE_DAYS, DEFAULT_CYCLE_SOURCE
        DEFAULT_CYCLE_DAYS, DEFAULT_CYCLE_SOURCE = max(1, args.default_cycle_days), "declared"
    as_of = datetime.strptime(args.as_of, "%Y-%m-%d") if args.as_of else datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    as_of = as_of.replace(hour=23, minute=59, second=59)
    approved = tuple(s.strip().upper() for s in args.approved.split(",") if s.strip())
    segment_rules = load_segment_rules(args.segment_rules)
    res, per_customer = analyze(args.data_dir, as_of, args.window_days, args.order_tz_offset, args.min_pair_count, approved, args.categories, segment_rules)
    out = args.out or os.path.join(os.path.dirname(os.path.abspath(args.data_dir)), "analysis.json")
    md = args.md or os.path.splitext(out)[0] + ".md"
    pc = args.per_customer or os.path.join(os.path.dirname(out), "rfm_per_customer.json")
    if per_customer:
        with open(pc, "w", encoding="utf-8") as fh:
            json.dump(per_customer, fh, ensure_ascii=False, indent=1)
        res["rfm"]["per_customer_file"] = pc
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=2, default=str)
    with open(md, "w", encoding="utf-8") as fh:
        fh.write(render_md(res))
    avail = [k for k in ("kpis", "rfm", "cohorts", "categories", "affinity", "seasonality", "inventory", "funnel", "voice") if res[k].get("available")]
    print(f"analysis.json: {out}\nanalysis.md: {md}\nseções com dado: {', '.join(avail) or 'nenhuma'}\noportunidades: {len(res['opportunities'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
