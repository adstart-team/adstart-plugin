#!/usr/bin/env python3
"""Análise de performance de uma loja (período A vs comparação B, opcional YoY).

Lê a pasta `data/` com os arquivos do contrato em `references/extracao-mcp.md`
(todos opcionais) e grava `performance.json` e `performance.md` na pasta acima.

Uso:
    python3 analyze_performance.py <pasta data> --period AAAA-MM-DD AAAA-MM-DD \
        --compare AAAA-MM-DD AAAA-MM-DD [--yoy AAAA-MM-DD AAAA-MM-DD] \
        [--margin 0.40] [--tz-offset -3] [--sector informatica] [--out <pasta>]

Sem --period/--compare, lê `manifest.json` (`periods`). Só biblioteca padrão.
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

VERSION = "1.0.0"

APPROVED = {"PAYMENT_APPROVED", "INVOICED", "DELIVERED"}
RETURNED = {"RETURNED", "PARTIALLY_RETURNED"}
CANCELED = {"CANCELED", "CANCELLED"}
PENDING = {"PAYMENT_PENDING"}
CRM_SOURCES = {"email", "adstart", "whatsapp", "sms", "push", "crm", "newsletter"}
PAID_CHANNELS = {"Paid Social", "Paid Search", "Paid Shopping", "Display", "Paid Video", "Cross-network", "Paid Other"}
META_PURCHASE_TYPES = ["omni_purchase", "purchase", "offsite_conversion.fb_pixel_purchase"]
BASIC_JOURNEYS = {
    "boas-vindas": ["boas-vindas", "boas vindas", "welcome", "bem-vind"],
    "carrinho": ["carrinho", "cart"],
    "pos-compra": ["pós-compra", "pos-compra", "pós compra", "rastreio", "orderstatus", "pedido"],
    "status-pedido": ["status", "aguardando pagamento", "pagamento pendente", "aprovado", "despach", "entreg", "cancelad", "rastreio"],
    "recompra": ["recompra", "reposi", "2ª compra", "segunda compra", "replenish"],
    "reativacao": ["reativa", "winback", "win-back", "saudade", "hibern"],
}

ASSUMPTIONS = {
    "margem_bruta_padrao": 0.40,
    "familia_aprovado": "PAYMENT_APPROVED, INVOICED, DELIVERED (RETURNED e PARTIALLY_RETURNED contam como pagos e são reportados à parte)",
    "aprovacao": "pedidos pagos ÷ pedidos decididos (todos menos PAYMENT_PENDING)",
    "dias_imaturos": 2,
    "fuso": "order_time em UTC convertido para Brasília (UTC-3) por padrão",
    "paid_price": "paid_price tratado como valor pago da linha (já com quantidade e desconto), igual ao dossiê; sem ele, unit_price × quantity − discount_value",
    "cliente_novo": "sem pedido pago antes do período dentro do histórico exportado",
    "receita_recuperavel": "receita de A × (melhor patamar ÷ valor em A − 1), mantendo o resto igual; melhor patamar = melhor entre B, YoY e p50 do benchmark",
    "ruptura": "venda média diária em B × dias sem saldo em A (todo o período, ou desde inventoryUpdatedAt quando cai em A) × preço médio pago",
    "compras_meta": "um só action_type: omni_purchase > purchase > offsite_conversion.fb_pixel_purchase",
    "roas_marginal": "Δreceita ÷ Δgasto entre semanas consecutivas com variação de gasto ≥ 10% (aproximação)",
    "receita_crm": "canal Email do GA4; sem GA4, sessões do SDK com utm_source em {email, adstart, whatsapp, sms, push}",
}


# ---------------------------------------------------------------- utilidades

def null(v):
    if v is None:
        return None
    s = str(v).strip()
    return None if s in ("", "\\N", "NULL", "null", "None", "(not set)") else s


def to_float(v, default=None):
    s = null(v)
    if s is None:
        return default
    try:
        return float(str(s).replace(",", "."))
    except ValueError:
        return default


def to_int(v, default=None):
    f = to_float(v, None)
    return default if f is None else int(round(f))


def parse_dt(v):
    s = null(v)
    if s is None:
        return None
    s = s.replace("Z", "+00:00")
    for fmt in ("%Y-%m-%d %H:%M:%S.%f%z", "%Y-%m-%d %H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z",
                "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            d = datetime.strptime(s, fmt)
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return d
        except ValueError:
            continue
    return None


def parse_ymd(s):
    s = null(s)
    if s is None:
        return None
    s = s[:10]
    for fmt in ("%Y-%m-%d", "%Y%m%d"):
        try:
            return datetime.strptime(s[:8] if fmt == "%Y%m%d" else s, fmt).date()
        except ValueError:
            continue
    return None


def read_csv(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def read_json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def safe_div(a, b):
    return (a / b) if (a is not None and b not in (None, 0)) else None


def r2(x):
    return None if x is None else round(x, 2)


def r4(x):
    return None if x is None else round(x, 4)


def pct_change(a, b):
    if a is None or b in (None, 0):
        return None
    return (a - b) / abs(b)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def stdev(xs):
    xs = [x for x in xs if x is not None]
    if len(xs) < 2:
        return None
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def count_noise(a, b):
    """Diferença entre contagens dentro do ruído de Poisson: |a-b| < 2*sqrt(a+b)."""
    if a is None or b is None:
        return None
    return abs(a - b) < 2 * math.sqrt(max(a + b, 1))


def ztest_two_proportions(x1, n1, x2, n2):
    """p-valor bicaudal do teste z de duas proporções; None sem amostra."""
    if not n1 or not n2:
        return None
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) if 0 < p < 1 else 0
    if se == 0:
        return 1.0 if p1 == p2 else 0.0
    z = (p1 - p2) / se
    return math.erfc(abs(z) / math.sqrt(2))


def rate_noise(x1, n1, x2, n2):
    p = ztest_two_proportions(x1, n1, x2, n2)
    if p is None:
        return None
    return p >= 0.05 or min(n1, n2) < 100


def log_mean(a, b):
    if a == b:
        return a
    if a <= 0 or b <= 0:
        return None
    return (a - b) / (math.log(a) - math.log(b))


def customer_key(email, phone):
    e = null(email)
    if e:
        return "e:" + e.lower()
    p = null(phone)
    if p:
        digits = "".join(ch for ch in p if ch.isdigit())
        if len(digits) >= 8:
            return "p:" + digits[-11:]
    return None


# ---------------------------------------------------------------- períodos e calendário

class Period:
    def __init__(self, label, start, end):
        self.label = label
        self.start = start
        self.end = end

    @property
    def days(self):
        return (self.end - self.start).days + 1

    def contains(self, d):
        return d is not None and self.start <= d <= self.end

    def weekend_days(self):
        return sum(1 for i in range(self.days) if (self.start + timedelta(days=i)).weekday() >= 5)

    def dates(self):
        return [self.start + timedelta(days=i) for i in range(self.days)]

    def as_dict(self):
        return {"label": self.label, "start": self.start.isoformat(), "end": self.end.isoformat(), "days": self.days,
                "weekend_days": self.weekend_days()}


def easter(year):
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def nth_weekday(year, month, weekday, n):
    d = date(year, month, 1)
    while d.weekday() != weekday:
        d += timedelta(days=1)
    return d + timedelta(days=7 * (n - 1))


def retail_dates(year):
    """Datas do calendário varejista brasileiro que distorcem comparações."""
    e = easter(year)
    thanksgiving = nth_weekday(year, 11, 3, 4)
    bf = thanksgiving + timedelta(days=1)
    out = {
        date(year, 1, 1): "Ano Novo",
        e - timedelta(days=47): "Carnaval",
        date(year, 3, 15): "Dia do Consumidor",
        e: "Páscoa",
        date(year, 4, 28): "Dia do Frete Grátis",
        nth_weekday(year, 5, 6, 2): "Dia das Mães",
        date(year, 6, 12): "Dia dos Namorados",
        nth_weekday(year, 8, 6, 2): "Dia dos Pais",
        date(year, 9, 7): "Independência (feriado)",
        date(year, 9, 15): "Dia do Cliente",
        date(year, 10, 12): "Dia das Crianças (feriado)",
        date(year, 11, 2): "Finados (feriado)",
        date(year, 11, 15): "Proclamação da República (feriado)",
        bf: "Black Friday",
        bf + timedelta(days=3): "Cyber Monday",
        date(year, 12, 25): "Natal",
    }
    for i in range(6):
        out.setdefault(date(year, 3, 9) + timedelta(days=i), "Semana do Consumidor")
    for i in range(1, 7):
        out.setdefault(bf - timedelta(days=i), "Semana da Black Friday")
    for i in range(3, 14):
        out.setdefault(date(year, 9, i), "Semana do Brasil")
    return out


def calendar_flags(period):
    flags = []
    years = {period.start.year, period.end.year}
    table = {}
    for y in years:
        table.update(retail_dates(y))
    for d in period.dates():
        if d in table:
            flags.append({"date": d.isoformat(), "name": table[d]})
    return flags


# ---------------------------------------------------------------- pedidos

def normalize_method(name, raw):
    s = (null(name) or null(raw) or "").lower()
    if not s:
        return "desconhecido"
    if "pix" in s:
        return "pix"
    if "boleto" in s or "bank_slip" in s or "bankslip" in s or "billet" in s:
        return "boleto"
    if "deb" in s:
        return "cartao_debito"
    if "cart" in s or "credit" in s or "crédito" in s or "credito" in s or "card" in s:
        return "cartao"
    return "outro"


def load_orders(rows, tz_offset):
    orders = []
    for r in rows:
        dt = parse_dt(r.get("order_time")) or parse_dt(r.get("created_at"))
        if dt is None:
            continue
        local = dt.astimezone(timezone(timedelta(hours=tz_offset)))
        status = (null(r.get("status")) or "").upper()
        if status in APPROVED:
            fam = "approved"
        elif status in RETURNED:
            fam = "returned"
        elif status in CANCELED:
            fam = "canceled"
        elif status in PENDING:
            fam = "pending"
        else:
            fam = "other"
        orders.append({
            "order_id": null(r.get("order_id")) or null(r.get("id")),
            "date": local.date(),
            "status": status,
            "family": fam,
            "paid": fam in ("approved", "returned"),
            "value": to_float(r.get("order_total_value"), 0.0) or 0.0,
            "shipping": to_float(r.get("order_shipping_value"), 0.0) or 0.0,
            "method": normalize_method(r.get("payment_method_name"), r.get("payment_method")),
            "method_name": null(r.get("payment_method_name")) or null(r.get("payment_method")) or "desconhecido",
            "installments": to_int(r.get("installments"), None),
            "origin": (null(r.get("order_origin")) or "desconhecida").lower(),
            "marketplace": null(r.get("marketplace_name")),
            "state": (null(r.get("address_state")) or "??").upper()[:2],
            "customer": customer_key(r.get("user_email"), r.get("user_phone")),
        })
    orders.sort(key=lambda o: o["date"])
    return orders


def first_paid_dates(orders):
    first = {}
    for o in orders:
        if o["paid"] and o["customer"]:
            d = first.get(o["customer"])
            if d is None or o["date"] < d:
                first[o["customer"]] = o["date"]
    return first


def order_kpis(orders, period, first_paid, as_of):
    sl = [o for o in orders if period.contains(o["date"])]
    paid = [o for o in sl if o["paid"]]
    approved = [o for o in sl if o["family"] == "approved"]
    returned = [o for o in sl if o["family"] == "returned"]
    canceled = [o for o in sl if o["family"] == "canceled"]
    pending = [o for o in sl if o["family"] == "pending"]
    decided = [o for o in sl if o["family"] != "pending"]
    immature_cut = period.end - timedelta(days=ASSUMPTIONS["dias_imaturos"] - 1)
    pending_recent = [o for o in pending if o["date"] >= immature_cut]
    revenue = sum(o["value"] for o in approved)
    revenue_paid = sum(o["value"] for o in paid)
    # cliente novo: primeiro pedido pago cai dentro do período
    new_orders = [o for o in approved if o["customer"] and period.contains(first_paid.get(o["customer"]))]
    new_customers = {o["customer"] for o in new_orders}
    buyers = {o["customer"] for o in paid if o["customer"]}
    new_rev = sum(o["value"] for o in new_orders)
    origin = Counter()
    origin_rev = Counter()
    for o in approved:
        key = o["marketplace"] or ("marketplace" if "market" in o["origin"] else "site")
        origin[key] += 1
        origin_rev[key] += o["value"]
    states = Counter(o["state"] for o in approved)
    states_rev = Counter()
    for o in approved:
        states_rev[o["state"]] += o["value"]
    card = [o for o in approved if o["method"] in ("cartao",) and o["installments"]]
    free_ship = [o for o in approved if o["shipping"] <= 0]
    per_day = defaultdict(lambda: {"revenue": 0.0, "paid": 0, "placed": 0, "decided": 0, "pending": 0})
    for o in sl:
        d = per_day[o["date"].isoformat()]
        d["placed"] += 1
        if o["family"] != "pending":
            d["decided"] += 1
        else:
            d["pending"] += 1
        if o["paid"]:
            d["paid"] += 1
        if o["family"] == "approved":
            d["revenue"] += o["value"]
    return {
        "orders_placed": len(sl),
        "orders_approved": len(approved),
        "orders_paid": len(paid),
        "orders_returned": len(returned),
        "orders_canceled": len(canceled),
        "orders_pending": len(pending),
        "orders_pending_recent": len(pending_recent),
        "revenue": r2(revenue),
        "revenue_paid_incl_returned": r2(revenue_paid),
        "revenue_returned": r2(sum(o["value"] for o in returned)),
        "revenue_per_day": r2(revenue / period.days) if period.days else None,
        "aov": r2(safe_div(revenue, len(approved))),
        "approval_rate": r4(safe_div(len(paid), len(decided))),
        "decided": len(decided),
        "cancel_rate": r4(safe_div(len(canceled), len(decided))),
        "return_rate": r4(safe_div(len(returned), len(paid))),
        "shipping_total": r2(sum(o["shipping"] for o in approved)),
        "shipping_share_of_revenue": r4(safe_div(sum(o["shipping"] for o in approved), revenue)),
        "free_shipping_share": r4(safe_div(len(free_ship), len(approved))),
        "avg_installments_card": r2(mean([o["installments"] for o in card])),
        "buyers": len(buyers),
        "new_customers": len(new_customers),
        "new_customer_orders": len(new_orders),
        "new_revenue": r2(new_rev),
        "returning_revenue": r2(revenue - new_rev),
        "new_revenue_share": r4(safe_div(new_rev, revenue)),
        "origin_orders": dict(origin.most_common()),
        "origin_revenue": {k: r2(v) for k, v in origin_rev.most_common()},
        "states_top": [{"state": s, "orders": n, "revenue": r2(states_rev[s])} for s, n in states.most_common(5)],
        "per_day": dict(sorted(per_day.items())),
    }


def payments_by_method(orders, period):
    sl = [o for o in orders if period.contains(o["date"])]
    out = {}
    total_decided = sum(1 for o in sl if o["family"] != "pending")
    for m in sorted({o["method"] for o in sl}):
        ms = [o for o in sl if o["method"] == m]
        decided = [o for o in ms if o["family"] != "pending"]
        paid = [o for o in ms if o["paid"]]
        pend = [o for o in ms if o["family"] == "pending"]
        canc = [o for o in ms if o["family"] == "canceled"]
        names = Counter(o["method_name"] for o in ms)
        out[m] = {
            "label": names.most_common(1)[0][0] if names else m,
            "placed": len(ms), "decided": len(decided), "paid": len(paid), "pending": len(pend), "canceled": len(canc),
            "approval_rate": r4(safe_div(len(paid), len(decided))),
            "share_of_decided": r4(safe_div(len(decided), total_decided)),
            "revenue": r2(sum(o["value"] for o in ms if o["family"] == "approved")),
            "lost_revenue_canceled": r2(sum(o["value"] for o in canc)),
            "avg_installments": r2(mean([o["installments"] for o in paid if o["installments"]])),
        }
    return out


# ---------------------------------------------------------------- itens

def load_items(rows, tz_offset):
    items = []
    for r in rows:
        dt = parse_dt(r.get("order_time"))
        d = dt.astimezone(timezone(timedelta(hours=tz_offset))).date() if dt else None
        status = (null(r.get("order_status")) or "").upper()
        qty = to_float(r.get("quantity"), 1.0) or 1.0
        unit = to_float(r.get("unit_price"), None)
        discount = to_float(r.get("discount_value"), 0.0) or 0.0
        line_paid = to_float(r.get("paid_price"), None)
        if line_paid is None:
            line_paid = max((unit or 0.0) * qty - discount, 0.0)
        items.append({
            "order_id": null(r.get("order_id")),
            "date": d,
            "paid_order": status in APPROVED or status in RETURNED,
            "product_id": null(r.get("ecommerce_product_id")),
            "sku": null(r.get("ecommerce_product_sku_id")),
            "name": null(r.get("product_name")) or "(sem nome)",
            "qty": qty,
            "unit_price": unit,
            "discount": discount,
            "paid_price": line_paid,
            "revenue": line_paid,
        })
    return items


def items_kpis(items, period, orders_by_id):
    sl = [i for i in items if period.contains(i["date"]) and (i["paid_order"] or (orders_by_id.get(i["order_id"], {}).get("paid")))]
    if not sl:
        return None
    order_ids = {i["order_id"] for i in sl}
    qty = sum(i["qty"] for i in sl)
    gross = sum((i["unit_price"] or i["paid_price"] or 0) * i["qty"] for i in sl)
    disc = sum(i["discount"] for i in sl)
    rev = sum(i["revenue"] for i in sl)
    by_product = defaultdict(lambda: {"revenue": 0.0, "qty": 0.0, "orders": set(), "sku": None, "product_id": None})
    for i in sl:
        p = by_product[i["name"]]
        p["revenue"] += i["revenue"]
        p["qty"] += i["qty"]
        p["orders"].add(i["order_id"])
        p["sku"] = p["sku"] or i["sku"]
        p["product_id"] = p["product_id"] or i["product_id"]
    products = {k: {"revenue": r2(v["revenue"]), "qty": v["qty"], "orders": len(v["orders"]), "sku": v["sku"], "product_id": v["product_id"],
                    "daily_qty": r4(v["qty"] / period.days), "avg_price": r2(safe_div(v["revenue"], v["qty"]))}
                for k, v in by_product.items()}
    ranked = sorted(products.items(), key=lambda kv: -kv[1]["revenue"])
    top10 = sum(v["revenue"] for _, v in ranked[:10])
    return {
        "items": qty,
        "items_per_order": r2(safe_div(qty, len(order_ids))),
        "avg_unit_price": r2(safe_div(rev, qty)),
        "discount_total": r2(disc),
        "discount_share": r4(safe_div(disc, gross)) if gross else None,
        "revenue_items": r2(rev),
        "products": products,
        "top10_share": r4(safe_div(top10, rev)),
        "distinct_products": len(products),
    }


def product_movers(items_a, items_b, n=5):
    if not items_a or not items_b:
        return None
    names = set(items_a["products"]) | set(items_b["products"])
    rows = []
    for name in names:
        a = items_a["products"].get(name, {}).get("revenue", 0.0) or 0.0
        b = items_b["products"].get(name, {}).get("revenue", 0.0) or 0.0
        rows.append({"product": name, "revenue_a": r2(a), "revenue_b": r2(b), "delta": r2(a - b),
                     "sku": (items_a["products"].get(name) or items_b["products"].get(name) or {}).get("sku")})
    rows.sort(key=lambda r: r["delta"])
    return {"down": rows[:n], "up": list(reversed(rows[-n:]))}


# ---------------------------------------------------------------- GA4

def parse_ga4(path, names):
    rows = read_csv(path)
    if rows is None:
        return None
    out = []
    unknown = 0
    for r in rows:
        raw = r.get("row_json") or r.get("rowJson") or r.get("row")
        if not raw:
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            unknown += 1
            continue
        rec = {}
        if isinstance(obj, dict) and "dimensionValues" in obj and names:
            dims = [d.get("value") if isinstance(d, dict) else d for d in obj.get("dimensionValues", [])]
            mets = [m.get("value") if isinstance(m, dict) else m for m in obj.get("metricValues", [])]
            for k, v in zip(names.get("dimensions", []), dims):
                rec[k] = v
            for k, v in zip(names.get("metrics", []), mets):
                rec[k] = to_float(v, 0.0)
        elif isinstance(obj, dict) and "dimensionValues" not in obj:
            for k, v in obj.items():
                rec[k] = v
            for k in list(rec):
                if k not in ("date", "sessionDefaultChannelGroup", "deviceCategory", "landingPagePlusQueryString", "landingPage"):
                    f = to_float(rec[k], None)
                    if f is not None:
                        rec[k] = f
        else:
            unknown += 1
            continue
        if "date" in rec:
            rec["_date"] = parse_ymd(rec["date"])
        out.append(rec)
    return {"rows": out, "unknown": unknown, "sample": (rows[0].get("row_json") if rows else None)}


def ga4_sum(rows, period, key=None, metrics=("sessions", "newUsers", "transactions", "totalRevenue")):
    agg = defaultdict(lambda: {m: 0.0 for m in metrics})
    for r in rows:
        if period is not None and not period.contains(r.get("_date")):
            continue
        k = r.get(key, "all") if key else "all"
        for m in metrics:
            agg[k][m] += r.get(m, 0.0) or 0.0
    return agg


def ga4_channels_block(rows, period):
    agg = ga4_sum(rows, period, "sessionDefaultChannelGroup")
    total = {m: sum(v[m] for v in agg.values()) for m in ("sessions", "newUsers", "transactions", "totalRevenue")}
    chans = {}
    for k, v in sorted(agg.items(), key=lambda kv: -kv[1]["sessions"]):
        chans[k] = {"sessions": v["sessions"], "new_users": v["newUsers"], "transactions": v["transactions"], "revenue": r2(v["totalRevenue"]),
                    "conversion": r4(safe_div(v["transactions"], v["sessions"])), "session_share": r4(safe_div(v["sessions"], total["sessions"])),
                    "revenue_share": r4(safe_div(v["totalRevenue"], total["totalRevenue"]))}
    paid = {m: sum(agg[k][m] for k in agg if k in PAID_CHANNELS) for m in total}
    organic = agg.get("Organic Search", {m: 0.0 for m in total})
    email = agg.get("Email", {m: 0.0 for m in total})
    return {
        "total": {"sessions": total["sessions"], "new_users": total["newUsers"], "transactions": total["transactions"], "revenue": r2(total["totalRevenue"]),
                  "conversion": r4(safe_div(total["transactions"], total["sessions"]))},
        "paid": {"sessions": paid["sessions"], "transactions": paid["transactions"], "revenue": r2(paid["totalRevenue"]), "conversion": r4(safe_div(paid["transactions"], paid["sessions"]))},
        "organic": {"sessions": organic["sessions"], "transactions": organic["transactions"], "revenue": r2(organic["totalRevenue"]), "conversion": r4(safe_div(organic["transactions"], organic["sessions"])),
                    "session_share": r4(safe_div(organic["sessions"], total["sessions"]))},
        "email": {"sessions": email["sessions"], "transactions": email["transactions"], "revenue": r2(email["totalRevenue"]), "conversion": r4(safe_div(email["transactions"], email["sessions"]))},
        "channels": chans,
    }


def ga4_funnel_block(rows, period):
    mets = ("sessions", "itemViewEvents", "addToCarts", "checkouts", "ecommercePurchases", "totalRevenue")
    agg = ga4_sum(rows, period, None, mets)["all"]
    s, v, c, k, p = (agg[m] for m in mets[:5])
    return {
        "sessions": s, "item_views": v, "add_to_carts": c, "checkouts": k, "purchases": p, "revenue": r2(agg["totalRevenue"]),
        "rates": {
            "session_to_view": r4(safe_div(v, s)),
            "view_to_cart": r4(safe_div(c, v)),
            "cart_to_checkout": r4(safe_div(k, c)),
            "checkout_to_purchase": r4(safe_div(p, k)),
            "session_to_purchase": r4(safe_div(p, s)),
        },
    }


def ga4_daily(rows_channels, rows_funnel):
    days = defaultdict(lambda: {"sessions": 0.0, "paid_sessions": 0.0, "transactions": 0.0, "checkouts": 0.0, "purchases": 0.0, "add_to_carts": 0.0})
    for r in rows_channels or []:
        d = r.get("_date")
        if not d:
            continue
        days[d.isoformat()]["sessions"] += r.get("sessions", 0.0) or 0.0
        days[d.isoformat()]["transactions"] += r.get("transactions", 0.0) or 0.0
        if r.get("sessionDefaultChannelGroup") in PAID_CHANNELS:
            days[d.isoformat()]["paid_sessions"] += r.get("sessions", 0.0) or 0.0
    for r in rows_funnel or []:
        d = r.get("_date")
        if not d:
            continue
        days[d.isoformat()]["checkouts"] += r.get("checkouts", 0.0) or 0.0
        days[d.isoformat()]["purchases"] += r.get("ecommercePurchases", 0.0) or 0.0
        days[d.isoformat()]["add_to_carts"] += r.get("addToCarts", 0.0) or 0.0
        if not rows_channels:
            days[d.isoformat()]["sessions"] += r.get("sessions", 0.0) or 0.0
    return dict(sorted(days.items()))


def ga4_devices_block(rows, period):
    agg = ga4_sum(rows, period, "deviceCategory", ("sessions", "transactions", "totalRevenue"))
    total_s = sum(v["sessions"] for v in agg.values())
    return {k: {"sessions": v["sessions"], "transactions": v["transactions"], "revenue": r2(v["totalRevenue"]),
                "conversion": r4(safe_div(v["transactions"], v["sessions"])), "session_share": r4(safe_div(v["sessions"], total_s))}
            for k, v in sorted(agg.items(), key=lambda kv: -kv[1]["sessions"])}


def landing_movers(rows_a, rows_b, n=8):
    key = "landingPagePlusQueryString"
    def agg(rows):
        out = defaultdict(lambda: {"sessions": 0.0, "transactions": 0.0, "totalRevenue": 0.0})
        for r in rows or []:
            k = r.get(key) or r.get("landingPage") or "(not set)"
            for m in out[k]:
                out[k][m] += r.get(m, 0.0) or 0.0
        return out
    a, b = agg(rows_a), agg(rows_b)
    rows = []
    for k in set(a) | set(b):
        rows.append({"page": k, "sessions_a": a[k]["sessions"] if k in a else 0.0, "sessions_b": b[k]["sessions"] if k in b else 0.0,
                     "revenue_a": r2(a[k]["totalRevenue"] if k in a else 0.0), "revenue_b": r2(b[k]["totalRevenue"] if k in b else 0.0)})
    for r in rows:
        r["delta_sessions"] = r["sessions_a"] - r["sessions_b"]
    rows.sort(key=lambda r: r["delta_sessions"])
    return {"down": rows[:n], "up": list(reversed(rows[-n:])), "top_a": sorted(rows, key=lambda r: -r["sessions_a"])[:n]}


# ---------------------------------------------------------------- navegação (SDK)

def nav_block(data_dir, tag):
    summary = read_csv(os.path.join(data_dir, f"nav_summary_{tag}.csv"))
    if not summary:
        return None
    s = summary[0]
    sessions = to_float(s.get("sessions_count"), 0.0) or 0.0
    pv = to_float(s.get("product_views_count"), 0.0) or 0.0
    atc = to_float(s.get("add_to_cart_count"), 0.0) or 0.0
    chk = to_float(s.get("checkout_count"), 0.0) or 0.0
    pur = to_float(s.get("purchase_count"), 0.0) or 0.0
    out = {
        "sessions": sessions, "devices": to_float(s.get("devices_count"), 0.0), "pageviews": to_float(s.get("pageviews_count"), 0.0),
        "product_views": pv, "add_to_carts": atc, "checkouts": chk, "purchases": pur,
        "tracks_cart": (atc + chk + pur) > 0,
        "rates": {"session_to_view": r4(safe_div(pv, sessions)), "view_to_cart": r4(safe_div(atc, pv)), "cart_to_checkout": r4(safe_div(chk, atc)),
                  "checkout_to_purchase": r4(safe_div(pur, chk)), "session_to_purchase": r4(safe_div(pur, sessions))},
    }
    src = read_csv(os.path.join(data_dir, f"nav_utm_source_{tag}.csv")) or []
    out["utm_sources"] = [{"source": null(r.get("dimension_value")) or "(not set)", "sessions": to_float(r.get("sessions_count"), 0.0), "purchases": to_float(r.get("purchase_count"), 0.0)}
                          for r in sorted(src, key=lambda r: -(to_float(r.get("sessions_count"), 0.0) or 0.0))[:15]]
    out["crm_sessions"] = sum(x["sessions"] or 0.0 for x in out["utm_sources"] if (x["source"] or "").lower() in CRM_SOURCES)
    urls = read_csv(os.path.join(data_dir, f"nav_url_{tag}.csv")) or []
    urls_rows = []
    for r in urls:
        u = null(r.get("dimension_value")) or ""
        if any(x in u.lower() for x in ("/admin", "/app.", "localhost", "/wp-admin")):
            continue
        urls_rows.append({"url": u, "sessions": to_float(r.get("sessions_count"), 0.0), "product_views": to_float(r.get("product_views_count"), 0.0),
                          "add_to_carts": to_float(r.get("add_to_cart_count"), 0.0), "purchases": to_float(r.get("purchase_count"), 0.0)})
    urls_rows.sort(key=lambda r: -(r["sessions"] or 0))
    out["top_urls"] = urls_rows[:15]
    out["viewed_no_cart"] = [u for u in urls_rows if (u["product_views"] or 0) >= 20 and (u["add_to_carts"] or 0) == 0][:10]
    return out


# ---------------------------------------------------------------- mídia

def _first_action(lst, types):
    if not isinstance(lst, list):
        return None
    by_type = {}
    for a in lst:
        if isinstance(a, dict) and a.get("action_type") is not None:
            by_type[a["action_type"]] = to_float(a.get("value"), 0.0) or 0.0
    for t in types:
        if t in by_type:
            return by_type[t]
    return None


def parse_meta(path):
    rows = read_csv(path)
    if rows is None:
        return None
    out, unknown = [], 0
    for r in rows:
        raw = r.get("result_json") or r.get("row_json")
        if not raw:
            continue
        try:
            o = json.loads(raw)
        except json.JSONDecodeError:
            unknown += 1
            continue
        if isinstance(o, dict) and "data" in o and isinstance(o["data"], list):
            objs = o["data"]
        elif isinstance(o, list):
            objs = o
        else:
            objs = [o]
        for ob in objs:
            if not isinstance(ob, dict) or "spend" not in ob:
                unknown += 1
                continue
            out.append({
                "platform": "meta",
                "campaign_id": null(ob.get("campaign_id")) or null(ob.get("adset_id")) or null(ob.get("account_id")) or "conta",
                "campaign": null(ob.get("campaign_name")) or null(ob.get("adset_name")) or "(conta)",
                "date": parse_ymd(ob.get("date_start")),
                "spend": to_float(ob.get("spend"), 0.0) or 0.0,
                "impressions": to_float(ob.get("impressions"), 0.0) or 0.0,
                "clicks": to_float(ob.get("inline_link_clicks"), None) if ob.get("inline_link_clicks") is not None else (to_float(ob.get("clicks"), 0.0) or 0.0),
                "purchases": _first_action(ob.get("actions"), META_PURCHASE_TYPES) or 0.0,
                "purchase_value": _first_action(ob.get("action_values"), META_PURCHASE_TYPES) or 0.0,
                "add_to_carts": _first_action(ob.get("actions"), ["omni_add_to_cart", "add_to_cart", "offsite_conversion.fb_pixel_add_to_cart"]) or 0.0,
                "checkouts": _first_action(ob.get("actions"), ["omni_initiated_checkout", "initiate_checkout", "offsite_conversion.fb_pixel_initiate_checkout"]) or 0.0,
            })
    return {"rows": out, "unknown": unknown, "sample": rows[0].get("result_json") if rows else None}


def _get(d, *keys, default=None):
    for k in keys:
        if isinstance(d, dict) and k in d:
            return d[k]
    return default


def parse_google(path):
    rows = read_csv(path)
    if rows is None:
        return None
    out, unknown = [], 0
    for r in rows:
        raw = r.get("result_json") or r.get("row_json")
        if not raw:
            continue
        try:
            o = json.loads(raw)
        except json.JSONDecodeError:
            unknown += 1
            continue
        objs = o.get("results") if isinstance(o, dict) and isinstance(o.get("results"), list) else (o if isinstance(o, list) else [o])
        for ob in objs:
            if not isinstance(ob, dict):
                unknown += 1
                continue
            camp = ob.get("campaign", {}) if isinstance(ob.get("campaign"), dict) else {}
            met = ob.get("metrics", {}) if isinstance(ob.get("metrics"), dict) else {}
            seg = ob.get("segments", {}) if isinstance(ob.get("segments"), dict) else {}
            if not met and "metrics.cost_micros" not in ob and "metrics.costMicros" not in ob:
                unknown += 1
                continue
            cost_micros = to_float(_get(met, "costMicros", "cost_micros", default=_get(ob, "metrics.cost_micros", "metrics.costMicros", default=0)), 0.0) or 0.0
            out.append({
                "platform": "google",
                "campaign_id": str(_get(camp, "id", default=_get(ob, "campaign.id", default="conta"))),
                "campaign": str(_get(camp, "name", default=_get(ob, "campaign.name", default="(conta)"))),
                "channel_type": _get(camp, "advertisingChannelType", "advertising_channel_type", default=_get(ob, "campaign.advertising_channel_type", default=None)),
                "date": parse_ymd(_get(seg, "date", default=_get(ob, "segments.date", default=None))),
                "spend": cost_micros / 1_000_000.0,
                "impressions": to_float(_get(met, "impressions", default=_get(ob, "metrics.impressions", default=0)), 0.0) or 0.0,
                "clicks": to_float(_get(met, "clicks", default=_get(ob, "metrics.clicks", default=0)), 0.0) or 0.0,
                "purchases": to_float(_get(met, "conversions", default=_get(ob, "metrics.conversions", default=0)), 0.0) or 0.0,
                "purchase_value": to_float(_get(met, "conversionsValue", "conversions_value", default=_get(ob, "metrics.conversions_value", "metrics.conversionsValue", default=0)), 0.0) or 0.0,
                "add_to_carts": 0.0, "checkouts": 0.0,
            })
    return {"rows": out, "unknown": unknown, "sample": rows[0].get("result_json") if rows else None}


def media_totals(rows, period):
    sl = [r for r in rows if period is None or period.contains(r["date"])]
    spend = sum(r["spend"] for r in sl)
    imp = sum(r["impressions"] for r in sl)
    clk = sum(r["clicks"] or 0 for r in sl)
    pur = sum(r["purchases"] for r in sl)
    val = sum(r["purchase_value"] for r in sl)
    atc = sum(r["add_to_carts"] for r in sl)
    chk = sum(r["checkouts"] for r in sl)
    return {"spend": r2(spend), "impressions": imp, "clicks": clk, "purchases": r2(pur), "purchase_value": r2(val),
            "ctr": r4(safe_div(clk, imp)), "cpc": r2(safe_div(spend, clk)), "cpm": r2(safe_div(spend * 1000, imp)),
            "roas": r2(safe_div(val, spend)), "cpa_purchase": r2(safe_div(spend, pur)),
            "cpa_add_to_cart": r2(safe_div(spend, atc)) if atc else None, "cpa_checkout": r2(safe_div(spend, chk)) if chk else None,
            "days_with_spend": len({r["date"] for r in sl if r["spend"] > 0})}


def media_by_campaign(rows, period, breakeven, n=8):
    sl = [r for r in rows if period.contains(r["date"])]
    agg = defaultdict(lambda: {"spend": 0.0, "impressions": 0.0, "clicks": 0.0, "purchases": 0.0, "purchase_value": 0.0, "platform": None})
    for r in sl:
        a = agg[(r["platform"], r["campaign"])]
        a["platform"] = r["platform"]
        for m in ("spend", "impressions", "clicks", "purchases", "purchase_value"):
            a[m] += r[m] or 0.0
    total_spend = sum(a["spend"] for a in agg.values())
    out = []
    for (plat, name), a in agg.items():
        roas = safe_div(a["purchase_value"], a["spend"])
        share = safe_div(a["spend"], total_spend)
        out.append({"platform": plat, "campaign": name, "spend": r2(a["spend"]), "spend_share": r4(share), "impressions": a["impressions"], "clicks": a["clicks"],
                    "ctr": r4(safe_div(a["clicks"], a["impressions"])), "cpc": r2(safe_div(a["spend"], a["clicks"])), "purchases": r2(a["purchases"]),
                    "purchase_value": r2(a["purchase_value"]), "roas": r2(roas), "cpa": r2(safe_div(a["spend"], a["purchases"])),
                    "below_breakeven": (roas is not None and breakeven is not None and roas < breakeven and (share or 0) >= 0.05)})
    out.sort(key=lambda c: -(c["spend"] or 0))
    return {"top": out[:n], "below_breakeven": [c for c in out if c["below_breakeven"]], "total_spend": r2(total_spend),
            "top_campaign_share": out[0]["spend_share"] if out else None, "campaigns": len(out)}


def marginal_roas(media_rows, orders, pa, pb):
    """ROAS marginal = Δreceita ÷ Δgasto: entre A e B por dia (quando o gasto variou ≥ 10%) e entre pares de semanas de B∪A com gasto ≥ 10% diferente (mediana). Aproximação: outras coisas mudam junto."""
    start, end = min(pa.start, pb.start), max(pa.end, pb.end)
    weeks = defaultdict(lambda: {"spend": 0.0, "revenue": 0.0})
    spend_p, rev_p = {"A": 0.0, "B": 0.0}, {"A": 0.0, "B": 0.0}
    for r in media_rows:
        if r["date"] and start <= r["date"] <= end:
            weeks[(r["date"] - start).days // 7]["spend"] += r["spend"]
            for tag, p in (("A", pa), ("B", pb)):
                if p.contains(r["date"]):
                    spend_p[tag] += r["spend"]
    for o in orders:
        if o["family"] == "approved" and start <= o["date"] <= end:
            weeks[(o["date"] - start).days // 7]["revenue"] += o["value"]
            for tag, p in (("A", pa), ("B", pb)):
                if p.contains(o["date"]):
                    rev_p[tag] += o["value"]
    keys = sorted(k for k in weeks if (start + timedelta(days=7 * k + 6)) <= end)
    pairs = []
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            w0, w1 = weeks[keys[i]], weeks[keys[j]]
            if w0["spend"] > 0 and abs(w1["spend"] - w0["spend"]) / w0["spend"] >= 0.10:
                ds = w1["spend"] - w0["spend"]
                pairs.append({"week_from": keys[i], "week_to": keys[j], "spend_from": r2(w0["spend"]), "spend_to": r2(w1["spend"]),
                              "revenue_from": r2(w0["revenue"]), "revenue_to": r2(w1["revenue"]), "marginal_roas": r2((w1["revenue"] - w0["revenue"]) / ds)})
    vals = sorted(p["marginal_roas"] for p in pairs)
    med = vals[len(vals) // 2] if vals else None
    sa, sb = spend_p["A"] / pa.days, spend_p["B"] / pb.days
    ra_, rb_ = rev_p["A"] / pa.days, rev_p["B"] / pb.days
    period = None
    if sb > 0 and abs(sa - sb) / sb >= 0.10:
        period = {"spend_per_day_a": r2(sa), "spend_per_day_b": r2(sb), "revenue_per_day_a": r2(ra_), "revenue_per_day_b": r2(rb_),
                  "spend_change_pct": r4((sa - sb) / sb), "marginal_roas": r2((ra_ - rb_) / (sa - sb))}
    return {"pairs": pairs[:12], "median_marginal_roas": med, "period": period,
            "weeks": [{"week": k, "start": (start + timedelta(days=7 * k)).isoformat(), "spend": r2(weeks[k]["spend"]), "revenue": r2(weeks[k]["revenue"]),
                       "mer": r2(safe_div(weeks[k]["revenue"], weeks[k]["spend"]))} for k in keys]}


# ---------------------------------------------------------------- fallback de mídia pelo GA4 (origem/mídia)

PAID_MEDIUMS = {"cpc", "ppc", "paid", "paidsearch", "paid-search", "paid_search", "paidsocial", "paid-social", "paid_social", "social-paid", "social_paid",
                "ads", "display", "cpm", "paid-video", "paid_video", "retargeting", "remarketing", "paid-shopping", "shopping"}
PLATFORM_LABELS = {"google": "Google Ads", "meta": "Meta Ads", "tiktok": "TikTok Ads", "pinterest": "Pinterest Ads", "outras": "Outras mídias pagas"}


def classify_source_medium(sm):
    """'google / cpc' -> 'google'; 'facebook / paid' -> 'meta'; None quando não é mídia paga."""
    txt = (sm or "").lower()
    source, medium = (txt.split(" / ", 1) + [""])[:2] if " / " in txt else (txt, "")
    source, medium = source.strip(), medium.strip()
    paid = medium in PAID_MEDIUMS or medium.startswith("paid") or medium.startswith("cpc")
    if not paid:
        return None
    if "google" in source or source in ("googleads", "adwords"):
        return "google"
    if any(k in source for k in ("facebook", "instagram", "meta")) or source in ("fb", "ig"):
        return "meta"
    if "tiktok" in source:
        return "tiktok"
    if "pinterest" in source:
        return "pinterest"
    return "outras"


def ga4_sources_fallback(rows, pa, pb):
    """Agrega o GA4 por plataforma de mídia paga (A e B) e devolve também linhas no formato de mídia para o restante da análise."""
    per = {}
    pseudo_rows = []
    for r in rows:
        plat = classify_source_medium(r.get("sessionSourceMedium"))
        d = r.get("_date")
        if plat is None or d is None:
            continue
        tag = "A" if pa.contains(d) else ("B" if pb.contains(d) else None)
        cost = r.get("advertiserAdCost", 0.0) or 0.0
        clicks = r.get("advertiserAdClicks", 0.0) or 0.0
        camp = null(r.get("sessionCampaignName")) or "(não informada)"
        if tag:
            p = per.setdefault(plat, {"A": defaultdict(float), "B": defaultdict(float), "campaigns": defaultdict(lambda: {"sessions": 0.0, "transactions": 0.0, "revenue": 0.0, "cost": 0.0})})
            for m, k in (("sessions", "sessions"), ("transactions", "transactions"), ("totalRevenue", "revenue")):
                p[tag][k] += r.get(m, 0.0) or 0.0
            p[tag]["cost"] += cost
            p[tag]["clicks"] += clicks
            if tag == "A":
                c = p["campaigns"][camp]
                c["sessions"] += r.get("sessions", 0.0) or 0.0
                c["transactions"] += r.get("transactions", 0.0) or 0.0
                c["revenue"] += r.get("totalRevenue", 0.0) or 0.0
                c["cost"] += cost
        pseudo_rows.append({"platform": plat, "campaign_id": camp, "campaign": camp, "date": d, "spend": cost, "impressions": 0.0, "clicks": clicks or None,
                            "purchases": r.get("transactions", 0.0) or 0.0, "purchase_value": r.get("totalRevenue", 0.0) or 0.0, "add_to_carts": 0.0, "checkouts": 0.0,
                            "sessions": r.get("sessions", 0.0) or 0.0, "fallback": True})
    out = {}
    for plat, p in per.items():
        blk = {"source": "GA4 (fallback)", "has_cost": (p["A"]["cost"] + p["B"]["cost"]) > 0}
        for tag in ("A", "B"):
            a = p[tag]
            blk[tag] = {"sessions": a["sessions"], "transactions": a["transactions"], "revenue": r2(a["revenue"]), "cost": r2(a["cost"]) if blk["has_cost"] else None,
                        "clicks": a["clicks"] or None, "conversion": r4(safe_div(a["transactions"], a["sessions"])),
                        "roas_ga4": r2(safe_div(a["revenue"], a["cost"])) if a["cost"] else None, "cpa_ga4": r2(safe_div(a["cost"], a["transactions"])) if a["cost"] else None}
        blk["campaigns_a"] = [{"campaign": k, "sessions": v["sessions"], "transactions": v["transactions"], "revenue": r2(v["revenue"]), "cost": r2(v["cost"]) if blk["has_cost"] else None}
                              for k, v in sorted(p["campaigns"].items(), key=lambda kv: -kv[1]["sessions"])[:8]]
        out[plat] = blk
    return out, pseudo_rows


# ---------------------------------------------------------------- CRM

def crm_block(data_dir, periods, campaigns):
    rows = read_csv(os.path.join(data_dir, "campaign_metrics_day.csv"))
    out = {"available": rows is not None, "campaigns_listed": len(campaigns or [])}
    if campaigns:
        active = [c for c in campaigns if (c.get("status") or "").lower() == "active"]
        out["active"] = len(active)
        out["by_trigger"] = dict(Counter((c.get("trigger") or "?") for c in active))
        present = {}
        for j, keys in BASIC_JOURNEYS.items():
            present[j] = any(any(k in ((c.get("name") or "").lower()) for k in keys) or
                             (j == "carrinho" and (c.get("trigger") == "cart")) or
                             (j == "pos-compra" and (c.get("trigger") == "orderStatusChanged")) for c in active)  # orderStatusChanged não existe no MCP (10 nov 2026); fica só por compatibilidade com nomes antigos
        out["basic_journeys"] = present
        out["missing_journeys"] = [j for j, ok in present.items() if not ok]
    if not rows:
        return out
    names = {c.get("id"): c.get("name") for c in (campaigns or [])}
    def row_date(r):
        y, m, d = null(r.get("account_timezone_year")), null(r.get("account_timezone_month")), null(r.get("account_timezone_day"))
        if y and m and d:
            try:
                return date(int(float(y)), int(float(m)), int(float(d)))
            except ValueError:
                return None
        for k in r:
            if "day" in k.lower() or "date" in k.lower():
                dd = parse_ymd(r[k])
                if dd:
                    return dd
        return None
    mets = ("sent_messages", "delivered_messages", "opened_messages", "clicked_messages", "bounced_messages", "complained_messages", "unsubscribed_messages")
    for tag, p in periods.items():
        if p is None:
            continue
        agg = {m: 0.0 for m in mets}
        per_campaign = defaultdict(lambda: {m: 0.0 for m in mets})
        for r in rows:
            d = row_date(r)
            if not p.contains(d):
                continue
            for m in mets:
                v = to_float(r.get(m), 0.0) or 0.0
                agg[m] += v
                per_campaign[null(r.get("message_campaign_id")) or "?"][m] += v
        sent, deliv = agg["sent_messages"], agg["delivered_messages"]
        alerts = []
        for cid, a in per_campaign.items():
            if a["sent_messages"] < 100:
                continue
            br = safe_div(a["bounced_messages"], a["sent_messages"]) or 0
            cr = safe_div(a["complained_messages"], a["delivered_messages"]) or 0
            if br > 0.02 or cr > 0.001:
                alerts.append({"campaign_id": cid, "campaign": names.get(cid) or cid, "bounce_rate": r4(br), "complaint_rate": r4(cr)})
        out[tag] = {"sent": sent, "delivered": deliv, "opened": agg["opened_messages"], "clicked": agg["clicked_messages"],
                    "delivery_rate": r4(safe_div(deliv, sent)), "open_rate": r4(safe_div(agg["opened_messages"], deliv)),
                    "click_rate": r4(safe_div(agg["clicked_messages"], deliv)), "bounce_rate": r4(safe_div(agg["bounced_messages"], sent)),
                    "complaint_rate": r4(safe_div(agg["complained_messages"], deliv)), "unsubscribe_rate": r4(safe_div(agg["unsubscribed_messages"], deliv)),
                    "campaigns_sending": len(per_campaign), "alerts": alerts}
    return out


# ---------------------------------------------------------------- estoque e feed

def inventory_block(inventory, items_a, items_b, period_a, items_raw=None):
    if not inventory or not inventory.get("items"):
        return {"available": False, "total": (inventory or {}).get("total", 0)}
    items = inventory["items"]
    last_sale = {}
    for it in items_raw or []:
        if it.get("paid_order") and it.get("date") and it["date"] <= period_a.end:
            if it["name"] not in last_sale or it["date"] > last_sale[it["name"]]:
                last_sale[it["name"]] = it["date"]
    by_sku, by_product = {}, defaultdict(list)
    for it in items:
        if it.get("sku"):
            by_sku[str(it["sku"])] = it
        if it.get("product"):
            by_product[str(it["product"])].append(it)
    unknown = sum(1 for it in items if it.get("qty") is None)
    out_of_stock = [it for it in items if it.get("qty") is not None and it["qty"] <= 0 and (it.get("status") or "ACTIVE") != "INACTIVE"]
    stockouts = []
    top_b = sorted(((n, p) for n, p in (items_b or {}).get("products", {}).items()), key=lambda kv: -(kv[1]["revenue"] or 0))
    top20_names = {n for n, _ in top_b[:20]}
    for name, p in (items_b or {}).get("products", {}).items():
        inv = by_sku.get(str(p.get("sku"))) if p.get("sku") else None
        if inv is None and p.get("product_id") and by_product.get(str(p["product_id"])):
            cands = by_product[str(p["product_id"])]
            if all(c.get("qty") is not None and c["qty"] <= 0 for c in cands):
                inv = cands[0]
            else:
                inv = None
        if inv is None or inv.get("qty") is None or inv["qty"] > 0:
            continue
        days_out = period_a.days
        upd = parse_dt(inv.get("updatedAt"))
        if upd and period_a.contains(upd.date()):
            days_out = (period_a.end - upd.date()).days + 1
        ls = last_sale.get(name)
        if ls and period_a.contains(ls) and (period_a.end - ls).days + 1 < days_out:
            days_out = (period_a.end - ls).days
        daily = p["daily_qty"] or 0
        price = p["avg_price"] or 0
        lost = daily * days_out * price
        rev_a = ((items_a or {}).get("products", {}).get(name) or {}).get("revenue", 0.0) or 0.0
        stockouts.append({"product": name, "sku": p.get("sku"), "daily_qty_b": daily, "days_out": days_out, "avg_price": price,
                          "lost_revenue_estimate": r2(lost), "revenue_b": p["revenue"], "revenue_a": r2(rev_a), "top20_in_b": name in top20_names,
                          "last_sale_date": ls.isoformat() if ls else None, "inventory_updated_at": inv.get("updatedAt")})
    stockouts.sort(key=lambda s: -(s["lost_revenue_estimate"] or 0))
    low_cov = []
    for name, p in (items_a or {}).get("products", {}).items():
        inv = by_sku.get(str(p.get("sku"))) if p.get("sku") else None
        if inv is None or inv.get("qty") is None or inv["qty"] <= 0:
            continue
        pb_ = ((items_b or {}).get("products", {}) or {}).get(name) or {}
        rate = max(p.get("daily_qty") or 0, pb_.get("daily_qty") or 0)  # cobertura no ritmo mais forte entre A e B (uma queda em A pode ser a própria ruptura)
        if not rate:
            continue
        cov = inv["qty"] / rate
        if cov < 14:
            low_cov.append({"product": name, "sku": p.get("sku"), "qty": inv["qty"], "daily_qty_a": p.get("daily_qty"), "daily_qty_b": pb_.get("daily_qty"), "coverage_days": r2(cov), "revenue_a": p["revenue"]})
    low_cov.sort(key=lambda x: x["coverage_days"])
    sold_skus = {p.get("sku") for src in (items_a, items_b) if src for p in src["products"].values() if p.get("sku")}
    idle = [it for it in items if it.get("qty") and it["qty"] > 0 and it.get("sku") and str(it["sku"]) not in {str(s) for s in sold_skus}]
    return {"available": True, "total": inventory.get("total", len(items)), "skus": len(items), "unknown_qty": unknown, "out_of_stock": len(out_of_stock),
            "stockouts_with_demand": stockouts[:15], "lost_revenue_total": r2(sum(s["lost_revenue_estimate"] or 0 for s in stockouts)),
            "top20_stockouts": [s for s in stockouts if s["top20_in_b"]], "idle_skus_with_stock": len(idle), "low_coverage": low_cov[:10]}


def feed_block(rows):
    if rows is None:
        return {"available": False}
    n = len(rows)
    if n == 0:
        return {"available": True, "items": 0}
    avail = Counter((null(r.get("availability")) or "?").upper() for r in rows)
    status = Counter((null(r.get("item_status")) or "?").lower() for r in rows)
    return {"available": True, "items": n, "availability": dict(avail), "status": dict(status),
            "out_of_stock_share": r4(safe_div(avail.get("OUT_OF_STOCK", 0), n)), "invalid_share": r4(safe_div(status.get("invalid", 0), n))}


# ---------------------------------------------------------------- benchmark

def benchmark_block(rows, sector, store_values):
    if rows is None:
        return {"available": False}
    if not rows:
        return {"available": True, "rows": 0}
    sectors = sorted({r["dimension_value"] for r in rows})
    sec = sector if sector in sectors else (sectors[0] if len(sectors) == 1 else sector)
    out = {"available": True, "sector": sec, "sectors_seen": sectors, "metrics": []}
    for r in rows:
        if sec and r["dimension_value"] != sec:
            continue
        key = r["metric_key"]
        p50, p75, p90 = (to_float(r.get(k)) for k in ("p50_value_mean", "p75_value_mean", "p90_value_mean"))
        if p50 is None:
            continue
        higher_better = (p90 or p50) >= p50
        sv = store_values.get(key)
        # CTR e taxas: alinhar unidade (fração vs percentual)
        if sv is not None and key.endswith(("_CTR", "_CONVERSION_RATE", "_PERCENTAGE")):
            if p50 > 1.0 and sv <= 1.0:
                sv = sv * 100
            elif p50 <= 1.0 and sv > 1.0:
                sv = sv / 100
        pos = None
        if sv is not None:
            if higher_better:
                pos = "acima do p90" if (p90 is not None and sv >= p90) else "entre p75 e p90" if (p75 is not None and sv >= p75) else "entre p50 e p75" if sv >= p50 else "abaixo do p50"
            else:
                pos = "acima do p90 (melhor)" if (p90 is not None and sv <= p90) else "entre p75 e p90" if (p75 is not None and sv <= p75) else "entre p50 e p75" if sv <= p50 else "abaixo do p50 (pior que metade)"
        out["metrics"].append({"metric_key": key, "store": r4(sv), "p50": r4(p50), "p75": r4(p75), "p90": r4(p90), "higher_is_better": higher_better,
                               "position": pos, "range": f"{(r.get('range_start_date') or '')[:10]} a {(r.get('range_end_date') or '')[:10]}"})
    out["metrics"].sort(key=lambda m: m["metric_key"])
    return out


# ---------------------------------------------------------------- ponte e restrições

def bridge(ka, kb, traffic_a, traffic_b, model_label):
    ra, rb = ka["revenue"] or 0.0, kb["revenue"] or 0.0
    delta = ra - rb
    factors = []
    if traffic_a and traffic_b and traffic_a > 0 and traffic_b > 0 and ka["orders_approved"] and kb["orders_approved"]:
        fa = [("Sessões", traffic_a), ("Conversão (pedidos ÷ sessões)", ka["orders_approved"] / traffic_a), ("Ticket médio", ra / ka["orders_approved"])]
        fb = [("Sessões", traffic_b), ("Conversão (pedidos ÷ sessões)", kb["orders_approved"] / traffic_b), ("Ticket médio", rb / kb["orders_approved"])]
        model = f"Receita = Sessões × Conversão × Ticket ({model_label})"
    elif ka["orders_approved"] and kb["orders_approved"]:
        fa = [("Pedidos aprovados", ka["orders_approved"]), ("Ticket médio", ra / ka["orders_approved"])]
        fb = [("Pedidos aprovados", kb["orders_approved"]), ("Ticket médio", rb / kb["orders_approved"])]
        model = "Receita = Pedidos × Ticket (sem dado de sessões)"
    else:
        return {"model": "indisponível (sem pedidos em um dos períodos)", "delta": r2(delta), "factors": []}
    lm = log_mean(ra, rb)
    if lm is None:
        return {"model": model, "delta": r2(delta), "factors": [], "note": "receita zero em um dos períodos"}
    for (name, a), (_, b) in zip(fa, fb):
        contrib = lm * math.log(a / b) if a > 0 and b > 0 else None
        factors.append({"factor": name, "a": r4(a) if "Conversão" in name else r2(a), "b": r4(b) if "Conversão" in name else r2(b),
                        "change_pct": r4(pct_change(a, b)), "contribution": r2(contrib)})
    # novos vs recorrentes (aditivo)
    additive = [{"factor": "Clientes novos", "a": ka["new_revenue"], "b": kb["new_revenue"], "contribution": r2((ka["new_revenue"] or 0) - (kb["new_revenue"] or 0))},
                {"factor": "Clientes recorrentes", "a": ka["returning_revenue"], "b": kb["returning_revenue"], "contribution": r2((ka["returning_revenue"] or 0) - (kb["returning_revenue"] or 0))}]
    return {"model": model, "delta": r2(delta), "factors": factors, "new_vs_returning": additive}


def constraints(res, pa, pb, margin):
    ka, kb = res["kpis"]["A"], res["kpis"]["B"]
    kyoy = res["kpis"].get("YoY")
    rev_a = ka["revenue"] or 0.0
    out = []

    def best_of(*vals):
        vals = [v for v in vals if v is not None]
        return max(vals) if vals else None

    def add(lever, area, va, vb, best, source, recoverable, confidence, evidence, kind="value"):
        if recoverable is None or recoverable <= 0:
            return
        out.append({"lever": lever, "area": area, "kind": kind, "value_a": r4(va), "value_b": r4(vb), "best": r4(best), "best_source": source,
                    "recoverable_revenue": r2(recoverable), "confidence": confidence, "evidence": evidence})

    bench = {m["metric_key"]: m for m in res.get("benchmark", {}).get("metrics", [])}

    # Funil (GA4 ou SDK)
    fun = res.get("funnel")
    if fun and fun.get("A") and fun.get("B"):
        labels = {"session_to_view": ("Sessão → viu produto", "CRO"), "view_to_cart": ("Viu produto → carrinho", "CRO"),
                  "cart_to_checkout": ("Carrinho → checkout", "CRO / frete"), "checkout_to_purchase": ("Checkout → compra", "Pagamento / checkout")}
        for k, (label, area) in labels.items():
            ra_, rb_ = fun["A"]["rates"].get(k), fun["B"]["rates"].get(k)
            if ra_ is None or rb_ is None or ra_ <= 0:
                continue
            best = best_of(rb_, (fun.get("YoY") or {}).get("rates", {}).get(k))
            if best and best > ra_:
                na, nb = fun["A"].get("sessions", 0), fun["B"].get("sessions", 0)
                noise = rate_noise(ra_ * na, na, rb_ * nb, nb) if na and nb else None
                add(label, area, ra_, rb_, best, "B" if best == rb_ else "YoY", rev_a * (best / ra_ - 1), "baixa" if noise else "alta",
                    f"taxa caiu de {pct(rb_)} para {pct(ra_)}" + (" (dentro do ruído)" if noise else ""), kind="rate")
        conv_a = fun["A"]["rates"].get("session_to_purchase")
        b50 = bench.get("GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE", {}).get("p50")
        if conv_a and b50:
            b50f = b50 / 100 if b50 > 1 else b50
            if b50f > conv_a:
                add("Conversão geral vs setor (p50)", "CRO (visão geral)", conv_a, None, b50f, "benchmark p50", rev_a * (b50f / conv_a - 1), "média",
                    f"conversão de sessão {pct(conv_a, 2)} vs p50 do setor {pct(b50f, 2)}", kind="rate")

    # Tráfego por canal (GA4)
    ch = res.get("channels")
    if ch and ch.get("A") and ch.get("B"):
        for key, label, area in (("paid", "Sessões de mídia paga", "Mídia"), ("organic", "Sessões orgânicas (SEO)", "SEO"), ("email", "Sessões de email/CRM", "CRM")):
            a, b = ch["A"][key], ch["B"][key]
            yoy = (ch.get("YoY") or {}).get(key, {})
            best_s = best_of(b["sessions"], yoy.get("sessions"))
            if best_s and best_s > a["sessions"] and a["sessions"] >= 0:
                conv = a["conversion"] if a["conversion"] else (ch["A"]["total"]["conversion"] or 0)
                rec = (best_s - a["sessions"]) * conv * (ka["aov"] or 0)
                noise = count_noise(a["sessions"], best_s)
                add(label, area, a["sessions"], b["sessions"], best_s, "B" if best_s == b["sessions"] else "YoY", rec, "baixa" if noise else "alta",
                    f"sessões de {num(b['sessions'])} para {num(a['sessions'])}" + (" (dentro do ruído)" if noise else ""), kind="count")
    elif res.get("nav") and res["nav"].get("A") and res["nav"].get("B"):
        a, b = res["nav"]["A"]["sessions"], res["nav"]["B"]["sessions"]
        if b > a and a > 0:
            conv = ka["orders_approved"] / a if a else 0
            add("Sessões (SDK Adstart, cobertura parcial)", "Tráfego", a, b, b, "B", (b - a) * conv * (ka["aov"] or 0), "baixa", f"sessões do SDK de {num(b)} para {num(a)}", kind="count")

    # Pagamento
    ap_a, ap_b = ka["approval_rate"], kb["approval_rate"]
    ap_best = best_of(ap_b, kyoy["approval_rate"] if kyoy else None)
    if ap_a and ap_best and ap_best > ap_a:
        noise = rate_noise(ka["orders_paid"], ka["decided"], kb["orders_paid"], kb["decided"])
        add("Aprovação de pagamento", "Pagamento / checkout", ap_a, ap_b, ap_best, "B" if ap_best == ap_b else "YoY", rev_a * (ap_best / ap_a - 1), "baixa" if noise else "alta",
            f"aprovação de {pct(ap_b)} para {pct(ap_a)}" + (" (dentro do ruído)" if noise else ""), kind="rate")
    pm = res.get("payments", {})
    for m, a in (pm.get("A") or {}).items():
        b = (pm.get("B") or {}).get(m)
        if not b or not a.get("approval_rate") or not b.get("approval_rate") or b["approval_rate"] <= a["approval_rate"] or a["decided"] < 30:
            continue
        rec = (a["revenue"] or 0) * (b["approval_rate"] / a["approval_rate"] - 1)
        noise = rate_noise(a["paid"], a["decided"], b["paid"], b["decided"])
        add(f"Aprovação: {a['label']}", "Pagamento / checkout", a["approval_rate"], b["approval_rate"], b["approval_rate"], "B", rec, "baixa" if noise else "média",
            f"{a['label']}: aprovação de {pct(b['approval_rate'])} para {pct(a['approval_rate'])}, {a['canceled']} cancelados" + (" (dentro do ruído)" if noise else ""), kind="rate")

    # Ticket
    t_best = best_of(kb["aov"], kyoy["aov"] if kyoy else None, bench.get("ADSTART_ECOM_AOV", {}).get("p50"))
    if ka["aov"] and t_best and t_best > ka["aov"]:
        src = "B" if t_best == kb["aov"] else ("YoY" if kyoy and t_best == kyoy["aov"] else "benchmark p50")
        add("Ticket médio", "Ticket e mix", ka["aov"], kb["aov"], t_best, src, (t_best - ka["aov"]) * ka["orders_approved"], "média" if src != "benchmark p50" else "baixa",
            f"ticket de {brl(kb['aov'])} para {brl(ka['aov'])}", kind="money")

    # Devoluções (cancelamento não entra: é o espelho da aprovação, já contada)
    a_, b_ = ka.get("return_rate"), kb.get("return_rate")
    if a_ and b_ is not None and a_ > b_:
        add("Devoluções", "Operação / produto", a_, b_, b_, "B", (a_ - b_) * ka["orders_paid"] * (ka["aov"] or 0), "média", f"devoluções de {pct(b_)} para {pct(a_)}", kind="rate")

    # Estoque
    inv = res.get("inventory") or {}
    if inv.get("lost_revenue_total"):
        add("Ruptura de produtos com demanda", "Estoque", inv["out_of_stock"], None, None, "estimativa", inv["lost_revenue_total"], "baixa",
            f"{len(inv.get('stockouts_with_demand', []))} produtos vendidos em B sem saldo; {len(inv.get('top20_stockouts', []))} do top 20", kind="count")

    # Mídia: custo do clique pago (o MER é resultado da receita inteira, não uma alavanca; fica no placar)
    media = res.get("media") or {}
    bl = media.get("blended") or {}
    a_m, b_m = bl.get("A") or {}, bl.get("B") or {}
    if a_m.get("cpc") and b_m.get("cpc") and a_m["cpc"] > b_m["cpc"] * 1.05 and a_m.get("spend"):
        extra_clicks = a_m["spend"] / b_m["cpc"] - a_m["spend"] / a_m["cpc"]
        if ch and ch.get("A") and ch["A"]["paid"].get("conversion"):
            conv, conf = ch["A"]["paid"]["conversion"], "média"
        else:
            conv, conf = (safe_div(a_m.get("purchases"), a_m.get("clicks")) or 0), "baixa"
        rec = extra_clicks * conv * (ka["aov"] or 0)
        paid_sessions_rec = next((c["recoverable_revenue"] for c in out if c["lever"] == "Sessões de mídia paga"), None)
        if paid_sessions_rec:
            rec = min(rec, paid_sessions_rec)
        add("Custo do clique pago (CPC)", "Mídia", a_m["cpc"], b_m["cpc"], b_m["cpc"], "B", rec, conf,
            f"CPC de R$ {num(b_m['cpc'], 2)} para R$ {num(a_m['cpc'], 2)}: o mesmo gasto comprou {num(extra_clicks)} cliques a menos", kind="money")

    out.sort(key=lambda c: -(c["recoverable_revenue"] or 0))
    return out


def constraints_by_area(cons):
    """A maior alavanca de cada área. Alavancas da mesma área olham a mesma receita por ângulos diferentes e não se somam."""
    best = {}
    for c in cons:
        if c["area"] not in best:
            best[c["area"]] = {"area": c["area"], "lever": c["lever"], "recoverable_revenue": c["recoverable_revenue"], "levers": 1}
        else:
            best[c["area"]]["levers"] += 1
    return sorted(best.values(), key=lambda x: -(x["recoverable_revenue"] or 0))


# ---------------------------------------------------------------- série diária e ponto de quebra

def daily_series(res, pa, pb, orders, media_rows, ga4_days):
    start, end = min(pa.start, pb.start), max(pa.end, pb.end)
    series = []
    kp = {}
    for tag, k in res["kpis"].items():
        if tag in ("A", "B"):
            kp.update(k["per_day"])
    spend_by_day = defaultdict(float)
    for r in media_rows or []:
        if r["date"]:
            spend_by_day[r["date"].isoformat()] += r["spend"]
    d = start
    while d <= end:
        key = d.isoformat()
        o = kp.get(key, {"revenue": 0.0, "paid": 0, "placed": 0, "decided": 0, "pending": 0})
        g = (ga4_days or {}).get(key, {})
        series.append({"date": key, "period": "A" if pa.contains(d) else ("B" if pb.contains(d) else "-"), "weekday": d.weekday(),
                       "revenue": r2(o["revenue"]), "orders_paid": o["paid"], "orders_placed": o["placed"],
                       "approval_rate": r4(safe_div(o["paid"], o["decided"])), "spend": r2(spend_by_day.get(key, 0.0)),
                       "sessions": g.get("sessions"), "paid_sessions": g.get("paid_sessions"),
                       "checkout_to_purchase": r4(safe_div(g.get("purchases"), g.get("checkouts"))) if g else None,
                       "session_to_purchase": r4(safe_div(g.get("purchases"), g.get("sessions"))) if g else None})
        d += timedelta(days=1)
    return series


def change_points(series, keys=("revenue", "orders_paid", "approval_rate", "checkout_to_purchase", "sessions", "paid_sessions")):
    """Dois detectores por métrica: (1) primeiro dia de A com 3 dias seguidos abaixo de (média de B − max(1 desvio, 5% da média)) do mesmo
    tipo de dia (semana vs fim de semana); (2) primeiro dia de A em que a média móvel de 7 dias fica 15% ou mais abaixo da média diária de B."""
    out = {}
    for k in keys:
        b_rows = [s for s in series if s["period"] == "B" and s[k] is not None]
        a_rows = [s for s in series if s["period"] == "A" and s[k] is not None]
        if len(b_rows) < 7 or len(a_rows) < 7:
            continue
        cls = lambda s: "fds" if s["weekday"] >= 5 else "util"  # noqa: E731
        thr = {}
        for c in ("util", "fds"):
            vals = [s[k] for s in b_rows if cls(s) == c]
            m, sd = mean(vals), stdev(vals)
            if m is not None:
                thr[c] = m - max(sd if sd is not None else 0, 0.05 * abs(m))
        found = None
        for i in range(len(a_rows) - 2):
            if all(a_rows[i + j][k] < thr.get(cls(a_rows[i + j]), float("-inf")) for j in range(3)):
                found = a_rows[i]["date"]
                break
        mb = mean([s[k] for s in b_rows])
        rolling_break = None
        if mb:
            for i in range(6, len(a_rows)):
                window = [a_rows[j][k] for j in range(i - 6, i + 1)]
                if mean(window) is not None and mean(window) < mb * 0.85:
                    rolling_break = a_rows[i - 6]["date"]
                    break
        out[k] = {"mean_b": r4(mb), "threshold_weekday": r4(thr.get("util")), "threshold_weekend": r4(thr.get("fds")), "first_break_day": found,
                  "rolling_7d_break_day": rolling_break, "days_below_in_a": sum(1 for s in a_rows if s[k] < thr.get(cls(s), float("-inf"))), "days_in_a": len(a_rows)}
    return out


# ---------------------------------------------------------------- orquestração

def scoreboard(res):
    ka, kb, ky = res["kpis"]["A"], res["kpis"]["B"], res["kpis"].get("YoY")
    ch = res.get("channels") or {}
    bl = (res.get("media") or {}).get("blended") or {}
    rows = []

    da, db = res["meta"]["periods"]["A"]["days"], res["meta"]["periods"]["B"]["days"]

    def row(name, a, b, y=None, kind="value", noise=None, better="up", per_day=False):
        d_pct = pct_change(a, b)
        rows.append({"metric": name, "a": a, "b": b, "yoy": y, "delta_abs": r2(a - b) if (a is not None and b is not None) else None,
                     "delta_pct": r4(d_pct), "delta_per_day_pct": r4(pct_change(a / da, b / db)) if (per_day and a is not None and b is not None and da and db) else None,
                     "yoy_pct": r4(pct_change(a, y)) if y is not None else None, "kind": kind, "noise": noise, "better": better,
                     "small": (d_pct is not None and abs(d_pct) < 0.03 and kind != "rate")})

    on = count_noise(ka["orders_approved"], kb["orders_approved"])
    row("Receita aprovada, sem devolvidos (R$)", ka["revenue"], kb["revenue"], ky["revenue"] if ky else None, noise=on, per_day=True)
    row("Receita paga incl. devolvidos (R$)", ka["revenue_paid_incl_returned"], kb["revenue_paid_incl_returned"], ky["revenue_paid_incl_returned"] if ky else None, noise=on, per_day=True)
    row("Pedidos aprovados", ka["orders_approved"], kb["orders_approved"], ky["orders_approved"] if ky else None, kind="count", noise=on, per_day=True)
    row("Ticket médio (R$)", ka["aov"], kb["aov"], ky["aov"] if ky else None, noise=on)
    row("Receita por dia (R$)", ka["revenue_per_day"], kb["revenue_per_day"], ky["revenue_per_day"] if ky else None, noise=on)
    if ch.get("A") and ch.get("B"):
        row("Sessões (GA4)", ch["A"]["total"]["sessions"], ch["B"]["total"]["sessions"], (ch.get("YoY") or {}).get("total", {}).get("sessions"), kind="count",
            noise=count_noise(ch["A"]["total"]["sessions"], ch["B"]["total"]["sessions"]), per_day=True)
        ca = safe_div(ka["orders_approved"], ch["A"]["total"]["sessions"])
        cb = safe_div(kb["orders_approved"], ch["B"]["total"]["sessions"])
        row("Conversão (pedidos ÷ sessões)", r4(ca), r4(cb), None, kind="rate",
            noise=rate_noise(ka["orders_approved"], ch["A"]["total"]["sessions"], kb["orders_approved"], ch["B"]["total"]["sessions"]))
    elif (res.get("nav") or {}).get("A") and (res.get("nav") or {}).get("B"):
        row("Sessões (SDK Adstart, parcial)", res["nav"]["A"]["sessions"], res["nav"]["B"]["sessions"], None, kind="count",
            noise=count_noise(res["nav"]["A"]["sessions"], res["nav"]["B"]["sessions"]))
    row("Aprovação de pagamento", ka["approval_rate"], kb["approval_rate"], ky["approval_rate"] if ky else None, kind="rate",
        noise=rate_noise(ka["orders_paid"], ka["decided"], kb["orders_paid"], kb["decided"]))
    if bl.get("A"):
        row("Gasto de mídia (R$)", bl["A"]["spend"], (bl.get("B") or {}).get("spend"), None, better="down", per_day=True)
        row("MER (receita ÷ gasto)", bl["A"]["mer"], (bl.get("B") or {}).get("mer"), None)
        row("% de mídia (gasto ÷ receita)", bl["A"]["media_pct"], (bl.get("B") or {}).get("media_pct"), None, kind="rate", better="down")
        row("CAC de novos (R$)", bl["A"]["cac_new"], (bl.get("B") or {}).get("cac_new"), None, better="down")
    row("Clientes novos", ka["new_customers"], kb["new_customers"], ky["new_customers"] if ky else None, kind="count", noise=count_noise(ka["new_customers"], kb["new_customers"]), per_day=True)
    row("Receita de novos (share)", ka["new_revenue_share"], kb["new_revenue_share"], None, kind="rate")
    row("Cancelamento (÷ decididos)", ka["cancel_rate"], kb["cancel_rate"], None, kind="rate", better="down",
        noise=rate_noise(ka["orders_canceled"], ka["decided"], kb["orders_canceled"], kb["decided"]))
    row("Devolução (÷ pagos)", ka["return_rate"], kb["return_rate"], None, kind="rate", better="down")
    row("Frete ÷ receita", ka["shipping_share_of_revenue"], kb["shipping_share_of_revenue"], None, kind="rate", better="down")
    return rows


def analyze(data_dir, pa, pb, pyoy, margin, tz_offset, sector):
    res = {"meta": {"version": VERSION, "generated_at": datetime.now().isoformat(timespec="seconds"), "data_dir": os.path.abspath(data_dir),
                    "periods": {"A": pa.as_dict(), "B": pb.as_dict(), "YoY": pyoy.as_dict() if pyoy else None},
                    "calendar_flags": {"A": calendar_flags(pa), "B": calendar_flags(pb)}, "margin": margin, "breakeven_roas": r2(1 / margin) if margin else None,
                    "tz_offset": tz_offset}, "assumptions": dict(ASSUMPTIONS), "sources": {}, "notes": []}
    res["assumptions"]["margem_bruta_usada"] = f"{margin:.0%}" + (" (premissa padrão, não informada)" if abs(margin - ASSUMPTIONS["margem_bruta_padrao"]) < 1e-9 else " (informada pelo usuário)")
    manifest = read_json(os.path.join(data_dir, "manifest.json")) or {}
    res["meta"]["manifest"] = {k: manifest.get(k) for k in ("requestIds", "listed_at", "sector")}
    sector = sector or manifest.get("sector")

    def src(name, status, detail=None):
        res["sources"][name] = {"status": status, "detail": detail}

    # Pedidos
    orders_rows = read_csv(os.path.join(data_dir, "orders.csv"))
    orders = load_orders(orders_rows, tz_offset) if orders_rows else []
    src("orders", "ok" if orders else ("vazio" if orders_rows is not None else "ausente"), f"{len(orders)} pedidos de {orders[0]['date']} a {orders[-1]['date']}" if orders else None)
    first_paid = first_paid_dates(orders)
    if orders:
        res["meta"]["orders_history_from"] = orders[0]["date"].isoformat()
        if (pb.start - orders[0]["date"]).days < 300:
            res["notes"].append(f"Histórico de pedidos começa em {orders[0]['date']} (menos de 12 meses antes de B): 'cliente novo' e CAC de novos são aproximados (sem pedido pago desde essa data).")
        if pyoy is None:
            try:
                ys, ye = pa.start.replace(year=pa.start.year - 1), pa.end.replace(year=pa.end.year - 1)
            except ValueError:
                ys, ye = pa.start - timedelta(days=365), pa.end - timedelta(days=365)
            if orders[0]["date"] <= ys:
                pyoy = Period("YoY", ys, ye)
                res["meta"]["periods"]["YoY"] = pyoy.as_dict()
                res["notes"].append(f"YoY ({ys} a {ye}) calculado automaticamente a partir do histórico de pedidos (só pedidos; sem GA4 nem mídia do ano anterior).")
    periods = {"A": pa, "B": pb, "YoY": pyoy}
    res["kpis"] = {tag: order_kpis(orders, p, first_paid, pa.end) for tag, p in periods.items() if p}
    res["seasonality"] = None
    if pyoy and orders:
        try:
            pb_yoy = Period("B_YoY", pb.start.replace(year=pb.start.year - 1), pb.end.replace(year=pb.end.year - 1))
        except ValueError:
            pb_yoy = Period("B_YoY", pb.start - timedelta(days=365), pb.end - timedelta(days=365))
        if orders[0]["date"] <= pb_yoy.start:
            kb_y = order_kpis(orders, pb_yoy, first_paid, pa.end)
            ka_y = res["kpis"]["YoY"]
            if kb_y["revenue"] and ka_y["revenue"] and res["kpis"]["B"]["revenue_per_day"]:
                expected = pct_change(ka_y["revenue_per_day"], kb_y["revenue_per_day"])
                observed = pct_change(res["kpis"]["A"]["revenue_per_day"], res["kpis"]["B"]["revenue_per_day"])
                res["seasonality"] = {"b_yoy": pb_yoy.as_dict(), "revenue_per_day_b_yoy": kb_y["revenue_per_day"], "revenue_per_day_a_yoy": ka_y["revenue_per_day"],
                                      "expected_change_per_day": r4(expected), "observed_change_per_day": r4(observed),
                                      "adjusted_change": r4((observed or 0) - (expected or 0)),
                                      "orders_b_yoy": kb_y["orders_approved"], "orders_a_yoy": ka_y["orders_approved"]}
                res["notes"].append(f"Sazonalidade: no ano anterior, do período equivalente a B ({pb_yoy.start.strftime('%d/%m')} a {pb_yoy.end.strftime('%d/%m/%Y')}) para o equivalente a A ({pyoy.start.strftime('%d/%m')} a {pyoy.end.strftime('%d/%m/%Y')}), a receita por dia variou {expected:+.1%}; agora variou {observed:+.1%}, logo cerca de {(observed or 0) - (expected or 0):+.1%} é performance, não calendário (só pedidos).")
    res["payments"] = {tag: payments_by_method(orders, p) for tag, p in periods.items() if p}
    readiness = (res["kpis"]["A"]["orders_approved"] + res["kpis"]["B"]["orders_approved"]) == 0
    if readiness:
        res["notes"].append("Sem pedidos aprovados em A nem em B: relatório de prontidão (o que está conectado e o que falta), não de performance.")
    if res["kpis"]["A"]["orders_pending_recent"]:
        res["notes"].append(f"{res['kpis']['A']['orders_pending_recent']} pedidos pendentes nos últimos {ASSUMPTIONS['dias_imaturos']} dias de A: imaturidade, não problema de aprovação.")

    # Itens
    items_rows = read_csv(os.path.join(data_dir, "order_items.csv"))
    items = load_items(items_rows, tz_offset) if items_rows else []
    src("order_items", "ok" if items else ("vazio" if items_rows is not None else "ausente"), f"{len(items)} linhas" if items else None)
    orders_by_id = {o["order_id"]: o for o in orders}
    res["items"] = {tag: items_kpis(items, p, orders_by_id) for tag, p in periods.items() if p} if items else {}
    res["product_movers"] = product_movers(res["items"].get("A"), res["items"].get("B")) if items else None

    # GA4
    ga4_names = manifest.get("ga4", {})
    g_ch = parse_ga4(os.path.join(data_dir, "ga4_channels.csv"), ga4_names.get("ga4_channels"))
    g_yoy = parse_ga4(os.path.join(data_dir, "ga4_channels_yoy.csv"), ga4_names.get("ga4_channels_yoy"))
    g_fun = parse_ga4(os.path.join(data_dir, "ga4_funnel.csv"), ga4_names.get("ga4_funnel"))
    g_dev = parse_ga4(os.path.join(data_dir, "ga4_devices.csv"), ga4_names.get("ga4_devices"))
    g_la = parse_ga4(os.path.join(data_dir, "ga4_landing_organic_A.csv"), ga4_names.get("ga4_landing_organic_A"))
    g_lb = parse_ga4(os.path.join(data_dir, "ga4_landing_organic_B.csv"), ga4_names.get("ga4_landing_organic_B"))
    g_src = parse_ga4(os.path.join(data_dir, "ga4_sources.csv"), ga4_names.get("ga4_sources"))
    for name, g in (("ga4_channels", g_ch), ("ga4_funnel", g_fun), ("ga4_devices", g_dev), ("ga4_landing_organic_A", g_la), ("ga4_landing_organic_B", g_lb), ("ga4_channels_yoy", g_yoy), ("ga4_sources", g_src)):
        if g is None:
            src(name, "ausente")
        elif not g["rows"]:
            src(name, "vazio" if not g["unknown"] else "formato não reconhecido", (g["sample"] or "")[:200])
        else:
            src(name, "ok", f"{len(g['rows'])} linhas" + (f", {g['unknown']} não reconhecidas" if g["unknown"] else ""))
    res["channels"] = None
    if g_ch and g_ch["rows"]:
        res["channels"] = {"A": ga4_channels_block(g_ch["rows"], pa), "B": ga4_channels_block(g_ch["rows"], pb)}
        if g_yoy and g_yoy["rows"] and pyoy:
            res["channels"]["YoY"] = ga4_channels_block(g_yoy["rows"], pyoy)
        ga4_rev_a = res["channels"]["A"]["total"]["revenue"] or 0
        if res["kpis"]["A"]["revenue"]:
            gap = pct_change(ga4_rev_a, res["kpis"]["A"]["revenue"])
            res["channels"]["ga4_vs_orders_revenue_gap_a"] = r4(gap)
            if gap is not None and abs(gap) > 0.20:
                res["notes"].append(f"Receita do GA4 em A difere {gap:+.0%} da receita aprovada de pedidos. O GA4 conta o pedido na confirmação, pago ou não, então ficar acima é esperado quando a aprovação é baixa; muito abaixo indica tag perdendo compras. Leia canais como proporção, não como valor absoluto.")
    res["funnel"] = None
    if g_fun and g_fun["rows"]:
        res["funnel"] = {"source": "GA4", "A": ga4_funnel_block(g_fun["rows"], pa), "B": ga4_funnel_block(g_fun["rows"], pb)}
    res["devices"] = {"A": ga4_devices_block(g_dev["rows"], pa), "B": ga4_devices_block(g_dev["rows"], pb)} if g_dev and g_dev["rows"] else None
    res["seo_landing"] = landing_movers(g_la["rows"] if g_la else None, g_lb["rows"] if g_lb else None) if (g_la and g_la["rows"]) or (g_lb and g_lb["rows"]) else None

    # Navegação (SDK)
    res["nav"] = {"A": nav_block(data_dir, "A"), "B": nav_block(data_dir, "B")}
    if not res["nav"]["A"] and not res["nav"]["B"]:
        res["nav"] = None
        src("navigation", "ausente")
    else:
        src("navigation", "ok", f"sessões SDK A={((res['nav']['A'] or {}).get('sessions') or 0):.0f} B={((res['nav']['B'] or {}).get('sessions') or 0):.0f}; carrinho rastreado: {(res['nav']['A'] or {}).get('tracks_cart')}")
        if res["funnel"] is None and res["nav"]["A"] and res["nav"]["B"] and res["nav"]["A"]["tracks_cart"]:
            res["funnel"] = {"source": "SDK Adstart (cobertura parcial)", "A": res["nav"]["A"], "B": res["nav"]["B"]}

    # Mídia
    meta = parse_meta(os.path.join(data_dir, "meta_ads.csv"))
    goog = parse_google(os.path.join(data_dir, "google_ads.csv"))
    for name, g in (("meta_ads", meta), ("google_ads", goog)):
        if g is None:
            src(name, "ausente")
        elif not g["rows"]:
            src(name, "vazio" if not g["unknown"] else "formato não reconhecido", (g["sample"] or "")[:200])
        else:
            src(name, "ok", f"{len(g['rows'])} linhas" + (f", {g['unknown']} não reconhecidas" if g["unknown"] else ""))
    native_rows = (meta["rows"] if meta else []) + (goog["rows"] if goog else [])
    fallback_blocks, pseudo_rows = ({}, [])
    if g_src and g_src["rows"]:
        fallback_blocks, pseudo_rows = ga4_sources_fallback(g_src["rows"], pa, pb)
    native_plats = {p for p, g in (("meta", meta), ("google", goog)) if g and g["rows"]}
    # plataformas sem dado nativo entram pelo GA4 (origem/mídia): sessões, pedidos e receita; custo só se o GA4 estiver vinculado à conta de anúncios
    fb_plats = {p: b for p, b in fallback_blocks.items() if p not in native_plats}
    media_rows = native_rows + [r for r in pseudo_rows if r["platform"] in fb_plats]
    breakeven = (1 / margin) if margin else None
    res["media"] = None
    res["fallbacks"] = []
    if media_rows:
        res["media"] = {"breakeven_roas": r2(breakeven), "platforms": {}, "blended": {}, "campaigns": {}, "sources": {}, "spend_complete": True}
        for plat, g in (("meta", meta), ("google", goog)):
            if g and g["rows"]:
                res["media"]["platforms"][plat] = {tag: media_totals(g["rows"], p) for tag, p in (("A", pa), ("B", pb))}
                res["media"]["platforms"][plat]["source"] = "nativa"
                res["media"]["sources"][plat] = "nativa"
        for plat, blk in fb_plats.items():
            res["media"]["platforms"][plat] = blk
            res["media"]["sources"][plat] = "GA4 (fallback)"
            if not blk["has_cost"]:
                res["media"]["spend_complete"] = False
        for tag, p in (("A", pa), ("B", pb)):
            tot = media_totals(media_rows, p)
            k = res["kpis"][tag]
            tot["paid_sessions_ga4"] = sum((r.get("sessions") or 0) for r in media_rows if r.get("fallback") and p.contains(r["date"]))
            tot.update({"mer": r2(safe_div(k["revenue"], tot["spend"])), "media_pct": r4(safe_div(tot["spend"], k["revenue"])),
                        "cac_new": r2(safe_div(tot["spend"], k["new_customers"])), "cac_total": r2(safe_div(tot["spend"], k["buyers"])),
                        "platform_roas_sum": r2(safe_div(tot["purchase_value"], tot["spend"])),
                        "platform_revenue_vs_orders": r4(safe_div(tot["purchase_value"], k["revenue"]))})
            res["media"]["blended"][tag] = tot
            res["media"]["campaigns"][tag] = media_by_campaign(media_rows, p, breakeven)
        res["media"]["marginal"] = marginal_roas(media_rows, orders, pa, pb)
        if not res["media"]["spend_complete"]:
            res["notes"].append("Gasto de mídia incompleto: pelo menos uma plataforma entrou só pelo GA4, sem custo. MER, % de mídia e CAC consideram apenas o gasto conhecido e estão otimistas.")
        if (res["media"]["blended"]["A"].get("platform_revenue_vs_orders") or 0) > 1.0:
            res["notes"].append("A receita que as plataformas de mídia atribuem a si mesmas em A supera a receita real da loja: use o MER para decidir, o ROAS da plataforma só para comparar campanhas.")

    # CRM
    campaigns = read_json(os.path.join(data_dir, "campaigns.json"))
    res["crm"] = crm_block(data_dir, {"A": pa, "B": pb}, campaigns)
    src("campaigns", "ok" if campaigns else "ausente", f"{len(campaigns)} campanhas" if campaigns else None)
    src("campaign_metrics_day", "ok" if res["crm"].get("available") else "ausente")
    if res["nav"] and not (res.get("channels")):
        for tag in ("A", "B"):
            if res["nav"].get(tag):
                res["crm"].setdefault("sdk_crm_sessions", {})[tag] = res["nav"][tag]["crm_sessions"]

    # Estoque e feed
    inventory = read_json(os.path.join(data_dir, "inventory.json"))
    res["inventory"] = inventory_block(inventory, res["items"].get("A"), res["items"].get("B"), pa, items) if items else inventory_block(inventory, None, None, pa)
    src("inventory", "ok" if res["inventory"].get("available") else ("vazio" if inventory is not None else "ausente"), f"{res['inventory'].get('total')} SKUs" if inventory else None)
    feed_rows = read_csv(os.path.join(data_dir, "feed.csv"))
    res["feed"] = feed_block(feed_rows)
    src("feed", "ok" if feed_rows else ("vazio" if feed_rows is not None else "ausente"), f"{len(feed_rows)} itens" if feed_rows else None)

    # Atendimento
    kb = read_json(os.path.join(data_dir, "kb_suggestions.json"))
    if kb is not None:
        themes = Counter()
        keys = {"frete/prazo": ["frete", "prazo", "entrega", "envio"], "troca/devolução": ["troca", "devolu", "reembolso"], "pagamento": ["pagamento", "boleto", "pix", "cartão", "cartao", "parcel"],
                "rastreio": ["rastre", "código", "codigo", "correios"], "cupom/promoção": ["cupom", "desconto", "promo"], "tamanho/produto": ["tamanho", "medida", "cor", "material", "funciona"],
                "cancelamento": ["cancel"]}
        for s in kb:
            text = ((s.get("name") or "") + " " + (s.get("reason") or "")).lower()
            hit = False
            for t, ks in keys.items():
                if any(k in text for k in ks):
                    themes[t] += 1
                    hit = True
            if not hit:
                themes["outros"] += 1
        res["support"] = {"pending_suggestions": len(kb), "themes": dict(themes.most_common()), "sample": [{"name": s.get("name"), "reason": (s.get("reason") or "")[:160]} for s in kb[:8]]}
        src("kb_suggestions", "ok", f"{len(kb)} sugestões pendentes")
    else:
        res["support"] = None
        src("kb_suggestions", "ausente")

    # Benchmark
    bench_rows = read_csv(os.path.join(data_dir, "benchmark.csv"))
    store_values = {}
    ka = res["kpis"]["A"]
    store_values["ADSTART_ECOM_AOV"] = ka["aov"]
    if res.get("media"):
        bl = res["media"]["blended"]["A"]
        if res["media"].get("spend_complete", True):
            store_values.update({"ADSTART_ECOM_GLOBAL_ROAS": bl["mer"], "ADSTART_ECOM_MEDIA_PERCENTAGE": bl["media_pct"], "CAC_NEW_CUSTOMERS": bl["cac_new"], "CAC_TOTAL_CUSTOMERS": bl["cac_total"]})
        else:
            res["notes"].append("Benchmark de MER, % de mídia e CAC não comparado: o gasto de mídia está incompleto (plataforma sem custo).")
        m = (res["media"]["platforms"].get("meta") or {}).get("A") if res["media"]["sources"].get("meta") == "nativa" else None
        if m:
            store_values.update({"FACEBOOK_CPM": m["cpm"], "FACEBOOK_CPC": m["cpc"], "FACEBOOK_CTR": m["ctr"], "FACEBOOK_ROAS": m["roas"],
                                 "FACEBOOK_COST_PER_ACTION_PURCHASE": m["cpa_purchase"], "FACEBOOK_COST_PER_ACTION_ADD_TO_CART": m["cpa_add_to_cart"],
                                 "FACEBOOK_COST_PER_ACTION_INITIATE_CHECKOUT": m["cpa_checkout"]})
        g = (res["media"]["platforms"].get("google") or {}).get("A") if res["media"]["sources"].get("google") == "nativa" else None
        if g:
            store_values.update({"GOOGLE_CPM": g["cpm"], "GOOGLE_CPC": g["cpc"], "GOOGLE_CTR": g["ctr"], "GOOGLE_CONVERSIONS_VALUE_BY_COST": g["roas"], "GOOGLE_COST_PER_PURCHASE": g["cpa_purchase"]})
    if res.get("channels"):
        t = res["channels"]["A"]["total"]
        store_values["GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE"] = t["conversion"]
        store_values["GOOGLE_ANALYTICS_AVERAGE_PURCHASE_REVENUE"] = safe_div(t["revenue"], t["transactions"])
    res["benchmark"] = benchmark_block(bench_rows, sector, store_values)
    src("benchmark", "ok" if bench_rows else ("vazio" if bench_rows is not None else "ausente"), f"setor {res['benchmark'].get('sector')}" if bench_rows else None)

    # Escada de fontes: o que entrou por fallback e o que conectar
    fb = res["fallbacks"]
    def fallback(area, nativa, usado, perde, recomendacao, ganho):
        fb.append({"area": area, "nativa": nativa, "usado": usado, "perde": perde, "recomendacao": recomendacao, "ganho": ganho})
    for plat, label in (("meta", "Meta Ads"), ("google", "Google Ads")):
        cap = "meta_ads_data" if plat == "meta" else "google_ads_data"
        if plat in native_plats:
            continue
        blk = fb_plats.get(plat)
        if blk:
            usado = f"GA4 por origem/mídia ({label.split()[0].lower()} pago): sessões, pedidos e receita" + (" e custo (GA4 vinculado à conta de anúncios)" if blk["has_cost"] else ", sem custo")
            perde = "gasto, impressões, CPM, CPC, CTR, ROAS por campanha e CAC" if not blk["has_cost"] else "impressões, CPM, CTR, custo por ação e a atribuição da própria plataforma"
        else:
            usado = "nenhum (sem GA4 ou sem sessões pagas dessa origem)"
            perde = "tudo de mídia: gasto, ROAS, CAC, campanhas"
        fallback(f"Mídia paga: {label}", cap, usado, perde, f"Conectar o {label} na Adstart", "gasto e ROAS por campanha e por dia, CPC/CPM/CTR, CAC real, ROAS marginal e comparação com o benchmark do setor")
    for plat in ("tiktok", "pinterest", "outras"):
        blk = fb_plats.get(plat)
        if blk:
            fallback(f"Mídia paga: {PLATFORM_LABELS[plat]}", "não existe no MCP", f"GA4 por origem/mídia: sessões, pedidos e receita" + (" e custo" if blk["has_cost"] else ", sem custo"),
                     "gasto, ROAS e CAC dessa plataforma" if not blk["has_cost"] else "impressões, CPM, CTR e a atribuição da plataforma",
                     "Pedir à Adstart a integração nativa; até lá, informar o gasto do período para fechar o MER", "MER e CAC completos e ROAS marginal por plataforma")
    if not (g_ch and g_ch["rows"]):
        usado = "navegação do SDK da Adstart (cobertura parcial)" if res.get("nav") else "só pedidos (árvore Receita = Pedidos × Ticket)"
        fallback("Tráfego, funil e canais", "ga4_data", usado, "sessões por canal, funil por etapa, dispositivo, páginas de entrada orgânicas, receita por canal", "Conectar o GA4 na Adstart",
                 "a árvore de receita completa (sessões × conversão × ticket), a ponte por canal e o fallback de mídia por origem")
    fallback("SEO", "Search Console (não existe no MCP)", "GA4 orgânico por página de entrada" if (g_la and g_la["rows"]) else ("navegação do SDK (utm/referrer)" if res.get("nav") else "nenhum"),
             "consultas, impressões, posição média e CTR no Google", "Enviar a exportação do Search Console (Desempenho → Páginas e Consultas) ou pedir a integração à Adstart",
             "ver quais buscas perderam cliques, páginas que caíram de posição e o CTR vs o benchmark GOOGLE_SEARCH_CONSOLE_CTR")
    if not res["benchmark"].get("metrics"):
        fallback("Benchmark", "benchmark_snapshots", "faixas de referência de references/limiares.md", "posição da loja vs o setor (p50/p75/p90)", "Verificar o setor cadastrado do business na Adstart", "comparação real com lojas parecidas")
    if not res["inventory"].get("available"):
        fallback("Estoque", "list_product_inventory", "availability do feed de produtos" if res["feed"].get("items") else "sinal indireto: produtos que pararam de vender", "saldo por SKU, cobertura em dias, receita perdida por ruptura", "Conectar o estoque da plataforma na Adstart", "ruptura e cobertura por SKU com valor")
    if not res["crm"].get("available"):
        fallback("CRM", "message_campaign_metrics", "canal Email do GA4" if (g_ch and g_ch["rows"]) else "utm_source na navegação", "entrega, abertura, clique, bounce e reclamação por campanha", "Usar as campanhas da Adstart para email e WhatsApp", "saúde da base e receita por envio")
    if abs(margin - ASSUMPTIONS["margem_bruta_padrao"]) < 1e-9:
        fallback("Margem", "informada pelo usuário", f"premissa padrão de {margin:.0%}", "ponto de equilíbrio do ROAS, ganho e custo do desconto corretos", "Informar a margem bruta média (e, se possível, por categoria)", "decisões de verba e desconto com o número da loja")
    res["connect_next"] = [{"o_que": f["recomendacao"], "ganho": f["ganho"]} for f in fb if f["nativa"] != "informada pelo usuário" or True]

    # Ponte, placar, restrições, série
    traffic_a = traffic_b = None
    model = ""
    if res.get("channels"):
        traffic_a, traffic_b, model = res["channels"]["A"]["total"]["sessions"], res["channels"]["B"]["total"]["sessions"], "sessões do GA4"
    elif res.get("nav") and res["nav"].get("A") and res["nav"].get("B") and res["nav"]["A"]["sessions"] > 100 and res["nav"]["B"]["sessions"] > 100:
        traffic_a, traffic_b, model = res["nav"]["A"]["sessions"], res["nav"]["B"]["sessions"], "sessões do SDK Adstart, cobertura parcial"
    res["bridge"] = bridge(res["kpis"]["A"], res["kpis"]["B"], traffic_a, traffic_b, model)
    if pyoy and res["kpis"].get("YoY"):
        res["bridge_yoy"] = bridge(res["kpis"]["A"], res["kpis"]["YoY"], None, None, "")
    res["scoreboard"] = scoreboard(res)
    res["constraints"] = constraints(res, pa, pb, margin) if not readiness else []
    res["constraints_by_area"] = constraints_by_area(res["constraints"])
    ga4_days = ga4_daily(g_ch["rows"] if g_ch else None, g_fun["rows"] if g_fun else None) if (g_ch or g_fun) else None
    res["daily"] = daily_series(res, pa, pb, orders, media_rows, ga4_days)
    res["change_points"] = change_points(res["daily"])
    if pa.days != pb.days:
        res["notes"].append(f"A tem {pa.days} dias e B tem {pb.days}: compare também a receita por dia.")
    if pa.weekend_days() != pb.weekend_days():
        res["notes"].append(f"A tem {pa.weekend_days()} dias de fim de semana e B tem {pb.weekend_days()}.")
    for tag in ("A", "B"):
        if res["meta"]["calendar_flags"][tag]:
            res["notes"].append(f"Datas do calendário varejista em {tag}: " + ", ".join(sorted({f['name'] for f in res['meta']['calendar_flags'][tag]})) + ".")
    return res


# ---------------------------------------------------------------- markdown

def brl(x):
    if x is None:
        return "—"
    s = f"{x:,.0f}".replace(",", ".")
    return f"R$ {s}"


def pct(x, digits=1):
    if x is None:
        return "—"
    return f"{x * 100:.{digits}f}%".replace(".", ",")


def num(x, digits=0):
    if x is None:
        return "—"
    if isinstance(x, float) and digits:
        return f"{x:,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{x:,.0f}".replace(",", ".")


def signed_pct(x):
    if x is None:
        return "—"
    return ("+" if x >= 0 else "−") + pct(abs(x))


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join("—" if c is None else str(c) for c in r) + " |")
    return "\n".join(out)


def fmt_value(v, kind):
    if v is None:
        return "—"
    if kind == "rate":
        return pct(v)
    if kind == "count":
        return num(v)
    if kind == "money":
        return f"R$ {num(v, 2)}" if abs(v) < 1000 else brl(v)
    return num(v, 2) if (isinstance(v, float) and abs(v) < 100) else num(v)


def render_md(res):
    m = res["meta"]
    A, B, Y = m["periods"]["A"], m["periods"]["B"], m["periods"].get("YoY")
    L = [f"# Análise de performance · A: {A['start']} a {A['end']} ({A['days']} dias) vs B: {B['start']} a {B['end']} ({B['days']} dias)" + (f" · YoY: {Y['start']} a {Y['end']}" if Y else "")]
    L.append(f"\nGerado em {m['generated_at']} · script v{m['version']} · margem usada {pct(m['margin'])} (ponto de equilíbrio do ROAS {num(m['breakeven_roas'], 2)})")
    if res["notes"]:
        L.append("\n## Avisos\n" + "\n".join(f"- {n}" for n in res["notes"]))
    fb_by_cap = {f["nativa"]: f for f in (res.get("fallbacks") or [])}
    L.append("\n## Fontes\n" + table(["Fonte", "Status", "Detalhe"], [(k, v["status"] + (f" → fallback: {fb_by_cap[k]['usado']}" if (k in fb_by_cap and v["status"] != "ok") else ""), v.get("detail") or "") for k, v in res["sources"].items()]))
    cf = m["calendar_flags"]
    if cf["A"] or cf["B"]:
        L.append("\n## Datas do calendário varejista\n" + table(["Período", "Data", "Evento"], [(t, f["date"], f["name"]) for t in ("A", "B") for f in cf[t]]))

    # Placar
    rows = []
    show_per_day = A["days"] != B["days"]
    for r in res["scoreboard"]:
        k = r["kind"]
        label = "dentro do ruído" if r["noise"] else ("" if r["noise"] is None else ("pequena (< 3%)" if r.get("small") else "mudança real"))
        base = [r["metric"], fmt_value(r["a"], k), fmt_value(r["b"], k), signed_pct(r["delta_pct"]) if r["delta_pct"] is not None else "—"]
        if show_per_day:
            base.append(signed_pct(r["delta_per_day_pct"]) if r.get("delta_per_day_pct") is not None else "—")
        rows.append(tuple(base + [signed_pct(r["yoy_pct"]) if r.get("yoy_pct") is not None else "—", label]))
    headers = ["Indicador", "A", "B", "Δ vs B"] + (["Δ por dia"] if show_per_day else []) + ["Δ vs YoY", "Leitura"]
    L.append("\n## Placar\n" + table(headers, rows) + ("\n\nA e B têm números de dias diferentes: a coluna 'Δ por dia' é a comparação justa para contagens e valores." if show_per_day else ""))

    # Ponte
    br = res["bridge"]
    L.append(f"\n## Ponte de receita\n\nModelo: {br['model']}. ΔReceita = {brl(br['delta'])}.\n")
    if br.get("factors"):
        L.append(table(["Fator", "B", "A", "Variação", "Contribuição (R$)"],
                       [(f["factor"], pct(f["b"]) if "Conversão" in f["factor"] else num(f["b"], 2 if "Ticket" in f["factor"] else 0),
                         pct(f["a"]) if "Conversão" in f["factor"] else num(f["a"], 2 if "Ticket" in f["factor"] else 0), signed_pct(f["change_pct"]), brl(f["contribution"])) for f in br["factors"]]))
    if br.get("new_vs_returning"):
        L.append("\nNovos vs recorrentes (aditivo):\n" + table(["Fator", "B", "A", "Contribuição (R$)"], [(f["factor"], brl(f["b"]), brl(f["a"]), brl(f["contribution"])) for f in br["new_vs_returning"]]))
    if res.get("bridge_yoy") and res["bridge_yoy"].get("factors"):
        by = res["bridge_yoy"]
        L.append(f"\nVs ano anterior: ΔReceita = {brl(by['delta'])} · " + " · ".join(f"{f['factor']}: {brl(f['contribution'])}" for f in by["factors"]))
    sz = res.get("seasonality")
    if sz:
        L.append(f"\n### Sazonalidade esperada (só pedidos)\n\nNo ano anterior, do período equivalente a B para o equivalente a A, a receita por dia variou **{signed_pct(sz['expected_change_per_day'])}** ({brl(sz['revenue_per_day_b_yoy'])} → {brl(sz['revenue_per_day_a_yoy'])} por dia). Agora variou {signed_pct(sz['observed_change_per_day'])}. Descontando o calendário, a variação de performance é de cerca de **{signed_pct(sz['adjusted_change'])}**.")

    # Restrições
    L.append("\n## Ranking de restrição (receita recuperável se a alavanca voltar ao melhor patamar conhecido)\n")
    if res["constraints"]:
        L.append(table(["#", "Alavanca", "Área", "A", "Melhor patamar (fonte)", "Receita recuperável", "Confiança", "Evidência"],
                       [(i + 1, c["lever"], c["area"], fmt_value(c["value_a"], c.get("kind", "value")), (f"{fmt_value(c['best'], c.get('kind', 'value'))} ({c['best_source']})" if c["best"] is not None else c["best_source"]), brl(c["recoverable_revenue"]), c["confidence"], c["evidence"]) for i, c in enumerate(res["constraints"][:10])]))
        L.append("\nA primeira linha é a **candidata a restrição**; confirme com os três testes (momento bate? outros sinais concordam? é a maior alavanca?). Confiança baixa = variação dentro do ruído ou estimativa com premissa forte. **Alavancas da mesma área medem a mesma receita por ângulos diferentes e não se somam**; a tabela abaixo mostra a maior de cada área.\n")
        L.append(table(["Área", "Maior alavanca", "Receita recuperável", "Alavancas na área"], [(a["area"], a["lever"], brl(a["recoverable_revenue"]), a["levers"]) for a in res.get("constraints_by_area", [])]))
    else:
        L.append("Nenhuma alavanca com receita recuperável calculável (sem pedidos ou sem variação negativa).")
    cp = res.get("change_points") or {}
    if cp:
        L.append("\n### Ponto de quebra (quando a métrica mudou de patamar)\n\nDois detectores: 3 dias seguidos abaixo da média de B menos o maior entre 1 desvio e 5% (mesmo tipo de dia: semana ou fim de semana), e média móvel de 7 dias 15% ou mais abaixo da média diária de B. Cruze com a última venda dos produtos em ruptura e com as datas do calendário.\n" +
                 table(["Métrica", "Média/dia em B", "Limite (dia útil)", "Limite (fim de semana)", "Quebra (3 dias)", "Quebra (média móvel 7d)", "Dias abaixo em A"],
                       [(k, fmt_value(v["mean_b"], "rate" if "rate" in k or "to_" in k else "value"), fmt_value(v["threshold_weekday"], "rate" if "rate" in k or "to_" in k else "value"), fmt_value(v["threshold_weekend"], "rate" if "rate" in k or "to_" in k else "value"), v["first_break_day"] or "nenhuma", v["rolling_7d_break_day"] or "nenhuma", f"{v['days_below_in_a']}/{v['days_in_a']}") for k, v in cp.items()]))

    # KPIs detalhados
    ka, kb = res["kpis"]["A"], res["kpis"]["B"]
    L.append("\n## Pedidos, pagamento, frete e origem\n" + table(["Indicador", "A", "B"], [
        ("Pedidos fechados (todos os status)", num(ka["orders_placed"]), num(kb["orders_placed"])),
        ("Pagos (aprovados + devolvidos)", num(ka["orders_paid"]), num(kb["orders_paid"])),
        ("Pendentes (dos quais recentes)", f"{num(ka['orders_pending'])} ({num(ka['orders_pending_recent'])})", f"{num(kb['orders_pending'])} ({num(kb['orders_pending_recent'])})"),
        ("Cancelados", num(ka["orders_canceled"]), num(kb["orders_canceled"])),
        ("Devolvidos (R$)", f"{num(ka['orders_returned'])} ({brl(ka['revenue_returned'])})", f"{num(kb['orders_returned'])} ({brl(kb['revenue_returned'])})"),
        ("Aprovação (pagos ÷ decididos)", pct(ka["approval_rate"]), pct(kb["approval_rate"])),
        ("Frete cobrado ÷ receita", pct(ka["shipping_share_of_revenue"]), pct(kb["shipping_share_of_revenue"])),
        ("Pedidos com frete grátis", pct(ka["free_shipping_share"]), pct(kb["free_shipping_share"])),
        ("Parcelas médias (cartão)", num(ka["avg_installments_card"], 1), num(kb["avg_installments_card"], 1)),
        ("Compradores distintos", num(ka["buyers"]), num(kb["buyers"])),
        ("Clientes novos (receita)", f"{num(ka['new_customers'])} ({brl(ka['new_revenue'])})", f"{num(kb['new_customers'])} ({brl(kb['new_revenue'])})"),
        ("Receita de recorrentes", brl(ka["returning_revenue"]), brl(kb["returning_revenue"])),
    ]))
    pm = res["payments"]
    rows = []
    for meth in sorted(set(pm["A"]) | set(pm["B"]), key=lambda x: -(pm["A"].get(x, {}).get("decided", 0))):
        a, b = pm["A"].get(meth, {}), pm["B"].get(meth, {})
        rows.append((a.get("label") or b.get("label") or meth, pct(a.get("share_of_decided")), pct(a.get("approval_rate")), pct(b.get("approval_rate")),
                     num(a.get("canceled")), num(a.get("pending")), brl(a.get("lost_revenue_canceled")), num(a.get("avg_installments"), 1)))
    L.append("\n### Pagamento por método (A, com aprovação de B)\n" + table(["Método", "Share de decididos", "Aprovação A", "Aprovação B", "Cancelados A", "Pendentes A", "R$ cancelado A", "Parcelas"], rows))
    L.append("\n### Origem (pedidos aprovados em A)\n" + table(["Origem / marketplace", "Pedidos A", "Receita A", "Pedidos B", "Receita B"],
                                                               [(k, num(v), brl(ka["origin_revenue"].get(k)), num(kb["origin_orders"].get(k)), brl(kb["origin_revenue"].get(k))) for k, v in ka["origin_orders"].items()]))
    L.append("\n### Estados (top 5 em A)\n" + table(["UF", "Pedidos", "Receita"], [(s["state"], num(s["orders"]), brl(s["revenue"])) for s in ka["states_top"]]))

    # Itens
    ia, ib = res["items"].get("A"), res["items"].get("B")
    if ia and ib:
        L.append("\n## Ticket e mix\n" + table(["Indicador", "A", "B"], [
            ("Itens por pedido", num(ia["items_per_order"], 2), num(ib["items_per_order"], 2)),
            ("Preço médio por item pago", brl(ia["avg_unit_price"]), brl(ib["avg_unit_price"])),
            ("Desconto ÷ receita bruta de itens", pct(ia["discount_share"]), pct(ib["discount_share"])),
            ("Share do top 10 produtos", pct(ia["top10_share"]), pct(ib["top10_share"])),
            ("Produtos distintos vendidos", num(ia["distinct_products"]), num(ib["distinct_products"])),
        ]))
        mv = res["product_movers"]
        if mv:
            L.append("\n### Produtos que mais caíram em receita (A − B)\n" + table(["Produto", "Receita B", "Receita A", "Δ"], [(p["product"][:60], brl(p["revenue_b"]), brl(p["revenue_a"]), brl(p["delta"])) for p in mv["down"]]))
            L.append("\n### Produtos que mais subiram\n" + table(["Produto", "Receita B", "Receita A", "Δ"], [(p["product"][:60], brl(p["revenue_b"]), brl(p["revenue_a"]), brl(p["delta"])) for p in mv["up"]]))

    # Estoque e feed
    inv = res["inventory"]
    L.append("\n## Estoque e feed\n")
    if inv.get("available"):
        L.append(f"SKUs: {num(inv['skus'])} · sem saldo: {num(inv['out_of_stock'])} · saldo desconhecido: {num(inv['unknown_qty'])} · com saldo e sem venda em A∪B: {num(inv['idle_skus_with_stock'])} · receita perdida estimada por ruptura: **{brl(inv['lost_revenue_total'])}** *(premissa: {res['assumptions']['ruptura']})*\n")
        if inv["stockouts_with_demand"]:
            L.append(table(["Produto", "SKU", "Venda/dia em B", "Última venda", "Dias sem saldo", "Preço médio", "Receita perdida est.", "Top 20 em B"],
                           [(s["product"][:50], s["sku"], num(s["daily_qty_b"], 2), s.get("last_sale_date") or "—", s["days_out"], brl(s["avg_price"]), brl(s["lost_revenue_estimate"]), "sim" if s["top20_in_b"] else "") for s in inv["stockouts_with_demand"]]))
        if inv.get("low_coverage"):
            L.append("\nRisco de ruptura nos próximos dias (saldo ÷ maior venda média diária entre A e B, abaixo de 14 dias):\n" +
                     table(["Produto", "SKU", "Saldo", "Venda/dia em A", "Venda/dia em B", "Cobertura (dias)", "Receita A"], [(c["product"][:50], c["sku"], num(c["qty"]), num(c["daily_qty_a"], 2), num(c.get("daily_qty_b"), 2), num(c["coverage_days"], 1), brl(c["revenue_a"])) for c in inv["low_coverage"]]))
    else:
        L.append(f"Estoque não disponível (total informado: {inv.get('total')}).")
    fd = res["feed"]
    if fd.get("available") and fd.get("items"):
        L.append(f"\nFeed: {num(fd['items'])} itens · fora de estoque {pct(fd['out_of_stock_share'])} · inválidos {pct(fd['invalid_share'])} · disponibilidade {fd['availability']} · status {fd['status']}")

    # Mídia
    md = res.get("media")
    L.append("\n## Mídia paga\n")
    if md:
        bl = md["blended"]
        partial = "" if md.get("spend_complete", True) else " (gasto parcial: falta custo de pelo menos uma plataforma)"
        L.append(table(["Indicador", "A", "B"], [
            ("Gasto total" + partial, brl(bl["A"]["spend"]), brl(bl["B"]["spend"])),
            ("MER (receita da loja ÷ gasto)" + partial, num(bl["A"]["mer"], 2), num(bl["B"]["mer"], 2)),
            ("% de mídia" + partial, pct(bl["A"]["media_pct"]), pct(bl["B"]["media_pct"])),
            ("CAC de novos" + partial, brl(bl["A"]["cac_new"]), brl(bl["B"]["cac_new"])),
            ("CAC total (÷ compradores)" + partial, brl(bl["A"]["cac_total"]), brl(bl["B"]["cac_total"])),
            ("ROAS somado das plataformas" + (" (inclui plataformas pelo GA4: receita do GA4 ÷ custo conhecido)" if any(v != "nativa" for v in md.get("sources", {}).values()) else ""), num(bl["A"]["platform_roas_sum"], 2), num(bl["B"]["platform_roas_sum"], 2)),
            ("Receita atribuída pelas plataformas ÷ receita real" + (" (plataformas pelo GA4 usam a atribuição do GA4)" if any(v != "nativa" for v in md.get("sources", {}).values()) else ""), pct(bl["A"]["platform_revenue_vs_orders"]), pct(bl["B"]["platform_revenue_vs_orders"])),
            ("Ponto de equilíbrio do ROAS (1 ÷ margem)", num(md["breakeven_roas"], 2), ""),
        ]))
        if md.get("sources"):
            L.append("\nFonte por plataforma: " + " · ".join(f"{PLATFORM_LABELS.get(p, p)}: {srcname}" for p, srcname in md["sources"].items()) + (" · **gasto incompleto** (plataforma sem custo)" if not md.get("spend_complete", True) else ""))
        for plat, t in md["platforms"].items():
            if t.get("source") == "GA4 (fallback)":
                L.append(f"\n### {PLATFORM_LABELS.get(plat, plat)} (fallback pelo GA4, origem/mídia)\n" + table(["Indicador", "A", "B"], [
                    ("Sessões pagas", num(t["A"]["sessions"]), num(t["B"]["sessions"])), ("Pedidos (GA4)", num(t["A"]["transactions"]), num(t["B"]["transactions"])),
                    ("Receita (GA4)", brl(t["A"]["revenue"]), brl(t["B"]["revenue"])), ("Conversão", pct(t["A"]["conversion"], 2), pct(t["B"]["conversion"], 2)),
                    ("Custo (GA4, se vinculado)", brl(t["A"]["cost"]), brl(t["B"]["cost"])), ("ROAS (GA4)", num(t["A"]["roas_ga4"], 2), num(t["B"]["roas_ga4"], 2)),
                    ("CPA (GA4)", brl(t["A"]["cpa_ga4"]), brl(t["B"]["cpa_ga4"]))]))
                if t.get("campaigns_a"):
                    L.append("\nCampanhas em A (pelo nome de campanha do GA4):\n" + table(["Campanha", "Sessões", "Pedidos", "Receita", "Custo"], [(c["campaign"][:50], num(c["sessions"]), num(c["transactions"]), brl(c["revenue"]), brl(c["cost"])) for c in t["campaigns_a"]]))
                L.append(f"\nSem a integração nativa não há impressões, CPM, CTR nem a atribuição da plataforma{'; sem custo não há ROAS nem CAC' if not t.get('has_cost') else ''}. Conectar o {PLATFORM_LABELS.get(plat, plat)} na Adstart resolve.")
                continue
            L.append(f"\n### {PLATFORM_LABELS.get(plat, plat)}\n" + table(["Indicador", "A", "B"], [
                ("Gasto", brl(t["A"]["spend"]), brl(t["B"]["spend"])), ("Impressões", num(t["A"]["impressions"]), num(t["B"]["impressions"])),
                ("Cliques", num(t["A"]["clicks"]), num(t["B"]["clicks"])), ("CTR", pct(t["A"]["ctr"], 2), pct(t["B"]["ctr"], 2)),
                ("CPC", brl(t["A"]["cpc"]) if t["A"]["cpc"] is None else f"R$ {num(t['A']['cpc'], 2)}", f"R$ {num(t['B']['cpc'], 2)}" if t["B"]["cpc"] is not None else "—"),
                ("CPM", f"R$ {num(t['A']['cpm'], 2)}" if t["A"]["cpm"] is not None else "—", f"R$ {num(t['B']['cpm'], 2)}" if t["B"]["cpm"] is not None else "—"),
                ("Compras atribuídas", num(t["A"]["purchases"]), num(t["B"]["purchases"])), ("Receita atribuída", brl(t["A"]["purchase_value"]), brl(t["B"]["purchase_value"])),
                ("ROAS (plataforma)", num(t["A"]["roas"], 2), num(t["B"]["roas"], 2)), ("CPA compra", brl(t["A"]["cpa_purchase"]), brl(t["B"]["cpa_purchase"])),
            ]))
        ca = md["campaigns"]["A"]
        L.append(f"\n### Campanhas em A (top por gasto; {ca['campaigns']} campanhas; top campanha = {pct(ca['top_campaign_share'])} do gasto{'; share só entre plataformas com custo conhecido' if not md.get('spend_complete', True) else ''})\n" +
                 table(["Plataforma", "Campanha", "Gasto", "Share", "CTR", "CPC", "Compras", "Receita atrib.", "ROAS", "Abaixo do equilíbrio"],
                       [(c["platform"], c["campaign"][:45], brl(c["spend"]), pct(c["spend_share"]), pct(c["ctr"], 2), f"R$ {num(c['cpc'], 2)}" if c["cpc"] is not None else "—", num(c["purchases"]), brl(c["purchase_value"]), num(c["roas"], 2), "sim" if c["below_breakeven"] else "") for c in ca["top"]]))
        mg = md["marginal"]
        L.append("\n### ROAS marginal (o que o último real trouxe; aproximação, outras coisas mudam junto)\n")
        if mg.get("period"):
            pm_ = mg["period"]
            L.append(f"Entre B e A o gasto por dia foi de {brl(pm_['spend_per_day_b'])} para {brl(pm_['spend_per_day_a'])} ({signed_pct(pm_['spend_change_pct'])}) e a receita por dia de {brl(pm_['revenue_per_day_b'])} para {brl(pm_['revenue_per_day_a'])}: **ROAS marginal {num(pm_['marginal_roas'], 2)}** (ponto de equilíbrio {num(md['breakeven_roas'], 2)}).\n")
        else:
            L.append("Gasto por dia variou menos de 10% entre B e A: sem leitura de marginal no período.\n")
        L.append(f"Mediana dos pares de semanas com gasto ≥ 10% diferente: {num(mg['median_marginal_roas'], 2)}\n" +
                 table(["Semana (início)", "Gasto", "Receita da loja", "MER"], [(w["start"], brl(w["spend"]), brl(w["revenue"]), num(w["mer"], 2)) for w in mg["weeks"]]))
        if mg["pairs"]:
            L.append(table(["De → para", "Gasto", "Receita", "ROAS marginal"], [(f"{p['week_from']} → {p['week_to']}", f"{brl(p['spend_from'])} → {brl(p['spend_to'])}", f"{brl(p['revenue_from'])} → {brl(p['revenue_to'])}", num(p["marginal_roas"], 2)) for p in mg["pairs"]]))
    else:
        L.append("Não disponível: sem `meta_ads.csv` nem `google_ads.csv` (integração não conectada ou exportação falhou).")

    # Canais e SEO
    ch = res.get("channels")
    L.append("\n## Tráfego, canais e SEO\n")
    if ch:
        rows = []
        for name in sorted(set(ch["A"]["channels"]) | set(ch["B"]["channels"]), key=lambda n: -(ch["A"]["channels"].get(n, {}).get("sessions", 0))):
            a, b = ch["A"]["channels"].get(name, {}), ch["B"]["channels"].get(name, {})
            rows.append((name, num(a.get("sessions")), num(b.get("sessions")), signed_pct(pct_change(a.get("sessions"), b.get("sessions"))), pct(a.get("conversion"), 2), pct(b.get("conversion"), 2), brl(a.get("revenue")), brl(b.get("revenue"))))
        L.append(table(["Canal (GA4)", "Sessões A", "Sessões B", "Δ", "Conv. A", "Conv. B", "Receita A", "Receita B"], rows))
        if ch.get("YoY"):
            L.append(f"\nYoY: sessões {num(ch['YoY']['total']['sessions'])}, conversão {pct(ch['YoY']['total']['conversion'], 2)}, orgânico {pct(ch['YoY']['organic']['session_share'])} das sessões.")
        if ch.get("ga4_vs_orders_revenue_gap_a") is not None:
            L.append(f"\nReceita GA4 vs pedidos em A: {signed_pct(ch['ga4_vs_orders_revenue_gap_a'])}.")
        sl = res.get("seo_landing")
        if sl:
            L.append("\n### Páginas de entrada orgânicas que mais perderam sessões\n" + table(["Página", "Sessões B", "Sessões A", "Δ", "Receita A"], [(p["page"][:70], num(p["sessions_b"]), num(p["sessions_a"]), num(p["delta_sessions"]), brl(p["revenue_a"])) for p in sl["down"]]))
            L.append("\n### Páginas de entrada orgânicas que mais ganharam\n" + table(["Página", "Sessões B", "Sessões A", "Δ"], [(p["page"][:70], num(p["sessions_b"]), num(p["sessions_a"]), num(p["delta_sessions"])) for p in sl["up"]]))
    else:
        L.append("GA4 não disponível." + (" O SDK da Adstart viu (cobertura parcial):" if res.get("nav") else ""))
    nv = res.get("nav")
    if nv:
        for tag in ("A", "B"):
            n = nv.get(tag)
            if not n:
                continue
            L.append(f"\n### SDK Adstart · {tag}: {num(n['sessions'])} sessões, {num(n['pageviews'])} pageviews, {num(n['product_views'])} produtos vistos, carrinho rastreado: {'sim' if n['tracks_cart'] else 'não'}\n" +
                     table(["utm_source", "Sessões", "Compras"], [(u["source"], num(u["sessions"]), num(u["purchases"])) for u in n["utm_sources"][:8]]))
            if n["viewed_no_cart"]:
                L.append("\nPáginas com ≥ 20 visualizações de produto e nenhum carrinho em " + tag + ":\n" + table(["URL", "Sessões", "Produtos vistos"], [(u["url"][:80], num(u["sessions"]), num(u["product_views"])) for u in n["viewed_no_cart"]]))

    # Funil e dispositivos
    fun = res.get("funnel")
    L.append("\n## Funil de conversão\n")
    if fun:
        ra, rb = fun["A"]["rates"], fun["B"]["rates"]
        L.append(f"Fonte: {fun['source']}.\n" + table(["Etapa", "A", "B", "Δ (pontos)"], [
            (label, pct(ra.get(k), 2), pct(rb.get(k), 2), (f"{(ra[k] - rb[k]) * 100:+.1f} pp".replace(".", ",") if ra.get(k) is not None and rb.get(k) is not None else "—"))
            for k, label in (("session_to_view", "Sessão → viu produto"), ("view_to_cart", "Viu produto → carrinho"), ("cart_to_checkout", "Carrinho → checkout"),
                             ("checkout_to_purchase", "Checkout → compra"), ("session_to_purchase", "Sessão → compra (geral)"))]))
        L.append(f"\nVolumes A: sessões {num(fun['A'].get('sessions'))}, produtos vistos {num(fun['A'].get('item_views', fun['A'].get('product_views')))}, carrinhos {num(fun['A'].get('add_to_carts'))}, checkouts {num(fun['A'].get('checkouts'))}, compras {num(fun['A'].get('purchases'))}.")
    else:
        L.append("Não disponível: sem GA4 e sem eventos de carrinho no SDK.")
    dv = res.get("devices")
    if dv:
        rows = []
        for name in sorted(set(dv["A"]) | set(dv["B"]), key=lambda n: -(dv["A"].get(n, {}).get("sessions", 0))):
            a, b = dv["A"].get(name, {}), dv["B"].get(name, {})
            rows.append((name, num(a.get("sessions")), pct(a.get("session_share")), pct(a.get("conversion"), 2), pct(b.get("conversion"), 2), brl(a.get("revenue"))))
        L.append("\n### Dispositivos\n" + table(["Dispositivo", "Sessões A", "Share", "Conv. A", "Conv. B", "Receita A"], rows))

    # CRM
    crm = res.get("crm") or {}
    L.append("\n## CRM\n")
    if crm.get("campaigns_listed"):
        L.append(f"Campanhas listadas: {crm['campaigns_listed']} · ativas: {crm.get('active')} · por gatilho: {crm.get('by_trigger')} · jornadas básicas ausentes: {', '.join(crm.get('missing_journeys') or []) or 'nenhuma'}")
    if crm.get("A"):
        a, b = crm["A"], crm.get("B") or {}
        L.append("\n" + table(["Indicador", "A", "B"], [
            ("Enviados", num(a["sent"]), num(b.get("sent"))), ("Entrega", pct(a["delivery_rate"]), pct(b.get("delivery_rate"))), ("Abertura", pct(a["open_rate"]), pct(b.get("open_rate"))),
            ("Clique (÷ entregues)", pct(a["click_rate"], 2), pct(b.get("click_rate"), 2)), ("Bounce", pct(a["bounce_rate"], 2), pct(b.get("bounce_rate"), 2)),
            ("Reclamação", pct(a["complaint_rate"], 3), pct(b.get("complaint_rate"), 3)), ("Descadastro", pct(a["unsubscribe_rate"], 2), pct(b.get("unsubscribe_rate"), 2)),
            ("Campanhas enviando", num(a["campaigns_sending"]), num(b.get("campaigns_sending")))]))
        if a["alerts"]:
            L.append("\nAlertas de reputação em A:\n" + table(["Campanha", "Bounce", "Reclamação"], [(al["campaign"], pct(al["bounce_rate"], 2), pct(al["complaint_rate"], 3)) for al in a["alerts"]]))
    if ch:
        L.append(f"\nCanal Email (GA4): receita A {brl(ch['A']['email']['revenue'])} vs B {brl(ch['B']['email']['revenue'])}; sessões {num(ch['A']['email']['sessions'])} vs {num(ch['B']['email']['sessions'])}.")
    elif crm.get("sdk_crm_sessions"):
        L.append(f"\nSessões com utm de CRM no SDK: A {num(crm['sdk_crm_sessions'].get('A'))} vs B {num(crm['sdk_crm_sessions'].get('B'))} (sem receita: não há GA4).")
    if not crm.get("available") and not crm.get("campaigns_listed"):
        L.append("Não disponível.")

    # Atendimento
    sp = res.get("support")
    L.append("\n## Atendimento (sugestões pendentes das bases de conhecimento)\n")
    if sp:
        L.append(f"{sp['pending_suggestions']} sugestões pendentes · temas: {sp['themes']}\n" + table(["Sugestão", "Motivo"], [(s["name"], s["reason"]) for s in sp["sample"]]))
    else:
        L.append("Não disponível.")

    # Benchmark
    bm = res.get("benchmark") or {}
    L.append("\n## Benchmark do setor\n")
    if bm.get("metrics"):
        L.append(f"Setor: {bm['sector']} (percentis ordenados por 'melhor'; em métricas em que menor é melhor, p90 < p50).\n" +
                 table(["Métrica", "Loja (A)", "p50", "p75", "p90", "Melhor é", "Posição"], [(x["metric_key"], num(x["store"], 2) if x["store"] is not None else "—", num(x["p50"], 2), num(x["p75"], 2), num(x["p90"], 2), "maior" if x["higher_is_better"] else "menor", x["position"] or "sem valor da loja") for x in bm["metrics"]]))
    else:
        L.append("Não disponível.")

    # Série semanal
    L.append("\n## Série por semana (B∪A)\n")
    weeks = defaultdict(lambda: {"revenue": 0.0, "orders": 0, "spend": 0.0, "sessions": 0.0, "period": set(), "days": 0})
    start = date.fromisoformat(min(A["start"], B["start"]))
    for s in res["daily"]:
        d = date.fromisoformat(s["date"])
        w = (d - start).days // 7
        weeks[w]["revenue"] += s["revenue"] or 0
        weeks[w]["orders"] += s["orders_paid"] or 0
        weeks[w]["spend"] += s["spend"] or 0
        weeks[w]["sessions"] += s["sessions"] or 0
        weeks[w]["period"].add(s["period"])
        weeks[w]["days"] += 1
    L.append("Semanas de 7 dias contadas a partir do início de B; '(parcial)' = menos de 7 dias ou dias de A e B misturados.\n" +
             table(["Semana (início)", "Período", "Dias", "Receita", "Pedidos pagos", "Gasto mídia", "Sessões GA4"],
                   [((start + timedelta(days=7 * w)).isoformat(), "/".join(sorted(v["period"])) + (" (parcial)" if (v["days"] < 7 or len(v["period"]) > 1) else ""), v["days"], brl(v["revenue"]), num(v["orders"]), brl(v["spend"]) if v["spend"] else "—", num(v["sessions"]) if v["sessions"] else "—") for w, v in sorted(weeks.items())]))

    fbs = res.get("fallbacks") or []
    L.append("\n## Fontes usadas por fallback e o que conectar\n")
    if fbs:
        L.append("Escada de fontes: nativa → fallback → indisponível. Cada linha abaixo entrou por fallback; o relatório precisa dizer isso e recomendar a conexão nativa.\n" +
                 table(["Área", "Fonte nativa", "O que foi usado", "O que se perde", "Recomendação", "O que a conexão traz"], [(f["area"], f["nativa"], f["usado"], f["perde"], f["recomendacao"], f["ganho"]) for f in fbs]))
    else:
        L.append("Todas as fontes entraram pela integração nativa.")
    L.append("\n## Premissas\n" + "\n".join(f"- **{k}**: {v}" for k, v in res["assumptions"].items()))
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data_dir")
    ap.add_argument("--period", nargs=2, metavar=("INICIO", "FIM"))
    ap.add_argument("--compare", nargs=2, metavar=("INICIO", "FIM"))
    ap.add_argument("--yoy", nargs=2, metavar=("INICIO", "FIM"))
    ap.add_argument("--margin", type=float, default=None, help="margem bruta média (0 a 1); padrão 0,40 declarado como premissa")
    ap.add_argument("--tz-offset", type=int, default=-3)
    ap.add_argument("--sector", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    manifest = read_json(os.path.join(args.data_dir, "manifest.json")) or {}
    periods = manifest.get("periods") or {}
    pa = args.period or periods.get("A")
    pb = args.compare or periods.get("B")
    py = args.yoy or periods.get("YoY")
    if not pa or not pb:
        print("Informe --period e --compare (ou um manifest.json com periods).", file=sys.stderr)
        return 2
    PA = Period("A", date.fromisoformat(pa[0]), date.fromisoformat(pa[1]))
    PB = Period("B", date.fromisoformat(pb[0]), date.fromisoformat(pb[1]))
    PY = Period("YoY", date.fromisoformat(py[0]), date.fromisoformat(py[1])) if py else None
    margin = args.margin if args.margin is not None else ASSUMPTIONS["margem_bruta_padrao"]
    res = analyze(args.data_dir, PA, PB, PY, margin, args.tz_offset, args.sector)
    if args.margin is None:
        res["notes"].insert(0, f"Margem bruta não informada: usada a premissa padrão de {margin:.0%}.")
    out_dir = args.out or (os.path.dirname(os.path.abspath(args.data_dir)) if os.path.basename(os.path.normpath(args.data_dir)) == "data" else os.path.abspath(args.data_dir))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "performance.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
    with open(os.path.join(out_dir, "performance.md"), "w", encoding="utf-8") as fh:
        fh.write(render_md(res))
    ka, kb = res["kpis"]["A"], res["kpis"]["B"]
    print(f"performance.json e performance.md em {out_dir}")
    print(f"Receita A {ka['revenue']} ({ka['orders_approved']} pedidos) vs B {kb['revenue']} ({kb['orders_approved']} pedidos); fontes ok: {sum(1 for v in res['sources'].values() if v['status'] == 'ok')}/{len(res['sources'])}")
    if res["constraints"]:
        c = res["constraints"][0]
        print(f"Candidata a restrição: {c['lever']} ({c['area']}), receita recuperável ≈ {c['recoverable_revenue']}")
    for n in res["notes"]:
        print(f"- {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
