#!/usr/bin/env python3
"""Gera uma loja sintética no contrato de arquivos de `references/extracao-mcp.md`.

Uso:
    python3 make_fixture.py <pasta data> --scenario checkout|stockout|media|stable|bare [--seed 7]
        [--period 2026-09-01 2026-09-30] [--compare 2026-08-01 2026-08-31] [--yoy 2025-09-01 2025-09-30]

Cenários (problemas plantados em A, o período analisado):
- checkout: a partir do 10º dia de A, a taxa checkout→compra cai (0,62 → 0,50) e a aprovação de cartão cai (0,86 → 0,70).
- stockout: o produto-herói fica sem estoque a partir do 8º dia de A; Meta sobe gasto em 25% com CPM +35% e receita não responde.
- media:    sessões pagas caem 35% em A (verba cortada 40%), conversão estável.
- stable:   nada muda além do acaso.
- bare:     só pedidos e itens (sem GA4, mídia, navegação, estoque, CRM, benchmark).
- --no-ads: qualquer cenário sem meta_ads.csv e google_ads.csv (integrações não conectadas): o GA4 por origem/mídia vira o fallback.

Só biblioteca padrão. Determinístico para a mesma semente.
"""
import argparse
import csv
import json
import math
import os
import random
from datetime import date, datetime, timedelta, timezone

STATES = [("SP", 0.38), ("RJ", 0.12), ("MG", 0.10), ("PR", 0.07), ("RS", 0.06), ("SC", 0.05), ("BA", 0.05), ("GO", 0.04), ("PE", 0.04), ("DF", 0.03), ("ES", 0.03), ("CE", 0.03)]
CHANNELS = [("Paid Social", 0.30, 0.90), ("Paid Search", 0.16, 1.80), ("Organic Search", 0.22, 1.40), ("Direct", 0.14, 1.50), ("Email", 0.08, 2.60), ("Organic Social", 0.06, 0.70), ("Referral", 0.04, 1.20)]
PAID = {"Paid Social", "Paid Search"}
DEVICES = [("mobile", 0.72, 0.75), ("desktop", 0.25, 1.75), ("tablet", 0.03, 1.0)]
META_CAMPAIGNS = [("Prospecção Advantage+", 0.42, 1.0), ("Remarketing catálogo", 0.25, 2.2), ("Lançamento primavera", 0.15, 0.9), ("Branding vídeo", 0.10, 0.3), ("Promo frete grátis", 0.08, 1.4)]
GOOGLE_CAMPAIGNS = [("Search Marca", 0.22, "SEARCH", 3.5), ("Search Genérico", 0.30, "SEARCH", 1.2), ("Shopping", 0.28, "SHOPPING", 1.5), ("Performance Max", 0.20, "PERFORMANCE_MAX", 1.3)]
LANDINGS = ["/", "/vestidos", "/blusas", "/calcas", "/saias", "/acessorios", "/novidades", "/blog/como-usar-vestido-midi", "/blog/tendencias-primavera", "/vestido-midi-floral-azul", "/blusa-linho-off-white", "/calca-wide-leg-preta", "/sale", "/kits", "/blog/guia-de-medidas", "/jaqueta-jeans-oversized", "/saia-plissada-verde", "/conjunto-alfaiataria", "/body-canelado", "/cardigan-trico"]
KB_SUGGESTIONS = [
    {"name": "Prazo de entrega para o Nordeste", "reason": "Cliente perguntou quantos dias leva para Recife e a IA não tinha a tabela de prazos por região."},
    {"name": "Frete grátis acima de quanto?", "reason": "Dúvida recorrente sobre o valor mínimo para frete grátis; a base não informa o limiar atual."},
    {"name": "Como trocar tamanho", "reason": "Cliente quer trocar P por M; falta o passo a passo e o prazo de troca."},
    {"name": "Pix não gerou QR code", "reason": "Relato de erro ao pagar com Pix no checkout em 12/09; a IA não soube orientar."},
    {"name": "Cartão recusado, e agora?", "reason": "Vários clientes relatam recusa de cartão desde meados de setembro e perguntam o que fazer."},
    {"name": "Cupom PRIMAVERA10 não aplica", "reason": "Cupom da campanha de lançamento não aceito em itens em promoção; regra não documentada."},
]


def pick(pairs, rng):
    r = rng.random() * sum(item[1] for item in pairs)
    acc = 0
    for item in pairs:
        acc += item[1]
        if r <= acc:
            return item
    return pairs[-1]


def daterange(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def seasonal(d):
    m = d.month
    f = {1: 0.85, 2: 0.90, 3: 1.00, 4: 0.95, 5: 1.10, 6: 0.95, 7: 0.95, 8: 1.00, 9: 1.00, 10: 1.05, 11: 1.55, 12: 1.25}[m]
    if m == 11 and 23 <= d.day <= 30:
        f *= 1.8
    return f


def ga4_row(dims, mets):
    return json.dumps({"dimensionValues": [{"value": str(v)} for v in dims], "metricValues": [{"value": str(v)} for v in mets]}, ensure_ascii=False)


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL)
        w.writerow(header)
        for r in rows:
            w.writerow(["\\N" if v is None else v for v in r])


def generate(out_dir, scenario="stable", seed=7, period=("2026-09-01", "2026-09-30"), compare=("2026-08-01", "2026-08-31"), yoy=("2025-09-01", "2025-09-30"), only_orders=False, scale=1.0, no_ads=False):
    rng = random.Random(seed)
    os.makedirs(out_dir, exist_ok=True)
    A = (date.fromisoformat(period[0]), date.fromisoformat(period[1]))
    B = (date.fromisoformat(compare[0]), date.fromisoformat(compare[1]))
    Y = (date.fromisoformat(yoy[0]), date.fromisoformat(yoy[1])) if yoy else None
    earliest = min(B[0], Y[0]) if Y else B[0]
    hist_start = date(earliest.year - 1, earliest.month, earliest.day)
    break_day = A[0] + timedelta(days=9 if scenario == "checkout" else 7)
    bare = only_orders or scenario == "bare"

    # catálogo: 40 produtos, pesos tipo Pareto, herói = índice 0
    names8 = ["Vestido midi floral azul", "Blusa linho off-white", "Calça wide leg preta", "Saia plissada verde", "Conjunto alfaiataria", "Body canelado", "Cardigan tricô", "Jaqueta jeans oversized"]
    kinds = ["cropped", "macacão", "camisa", "short", "kimono", "regata", "colete", "legging"]
    products = []
    for i in range(40):
        price = round(rng.uniform(59, 180) if i % 4 else rng.uniform(220, 520), 2)
        products.append({"id": f"P{i + 1:03d}", "sku": f"SKU-{i + 1:03d}", "name": names8[i] if i < 8 else f"Peça {i + 1} {kinds[i % 8]}", "price": price, "weight": 1.0 / (i + 1) ** 0.9})
    hero = products[0]
    hero["price"] = 289.9
    hero["weight"] = 0.5
    prod_pairs = [(p, p["weight"]) for p in products]
    prod_pairs_no_hero = [(p, p["weight"]) for p in products[1:]]
    hours = [(h, w) for h, w in zip(range(24), [1, 1, 1, 1, 1, 1, 2, 3, 5, 7, 8, 8, 8, 8, 8, 8, 8, 8, 9, 10, 10, 8, 5, 3])]

    customers = []
    orders, items = [], []
    ga4_channels, ga4_funnel, ga4_devices, ga4_yoy, ga4_sources = [], [], [], [], []
    meta_rows, google_rows = [], []
    day_stats = {}
    order_seq = 100000

    for d in daterange(hist_start, A[1]):
        in_a = A[0] <= d <= A[1]
        after_break = in_a and d >= break_day
        years = (d - hist_start).days / 365.0
        wk = 0.82 if d.weekday() >= 5 else 1.0
        base_sessions = 4000 * scale * seasonal(d) * (1 + 0.15 * years) * wk * math.exp(rng.gauss(0, 0.05))
        sess = {}
        for name, share, convw in CHANNELS:
            s = base_sessions * share * math.exp(rng.gauss(0, 0.07))
            if scenario == "media" and in_a and name in PAID:
                s *= 0.65
            if scenario == "stockout" and in_a and name in PAID:
                s *= 0.93
            sess[name] = s
        total_sessions = sum(sess.values())
        r_cp = (0.50 if (scenario == "checkout" and after_break) else 0.62) * math.exp(rng.gauss(0, 0.03))
        checkouts = total_sessions * 0.0209 * math.exp(rng.gauss(0, 0.05))
        purchases_ga4 = checkouts * r_cp
        placed_target = purchases_ga4 / 0.95
        weights = {n: sess[n] * convw for n, _, convw in CHANNELS}
        wpairs = [(n, w) for n, w in weights.items()]
        placed_by_channel = {n: 0 for n in weights}
        n_placed = max(0, int(round(rng.gauss(placed_target, math.sqrt(max(placed_target, 1))))))
        for _ in range(n_placed):
            placed_by_channel[pick(wpairs, rng)[0]] += 1
        paid_count, revenue_day, placed_real = 0, 0.0, 0
        for channel, n in placed_by_channel.items():
            for _ in range(n):
                basket = [pick(prod_pairs, rng)[0] for _k in range(1 + (rng.random() < 0.40) + (rng.random() < 0.10))]
                if scenario == "stockout" and after_break and any(p is hero for p in basket):
                    if rng.random() < 0.6:
                        continue  # desistiu: herói em ruptura
                    basket = [pick(prod_pairs_no_hero, rng)[0] if p is hero else p for p in basket]
                placed_real += 1
                order_seq += 1
                if customers and rng.random() < 0.45:
                    cust = rng.choice(customers)
                else:
                    cust = {"email": f"cliente{len(customers) + 1}@exemplo.com", "phone": f"119{rng.randint(10000000, 99999999)}", "state": pick(STATES, rng)[0]}
                    customers.append(cust)
                method = pick([("pix", 0.42), ("cartao", 0.48), ("boleto", 0.10)], rng)[0]
                approval = {"pix": 0.82, "cartao": 0.86, "boleto": 0.42}[method]
                if scenario == "checkout" and after_break and method == "cartao":
                    approval = 0.70
                paid = rng.random() < approval
                subtotal, lines = 0.0, []
                for p in basket:
                    qty = 1 if rng.random() < 0.90 else 2
                    disc = round(p["price"] * qty * (0.10 if rng.random() < 0.18 else 0.0), 2)
                    line_paid = round(p["price"] * qty - disc, 2)
                    subtotal += line_paid
                    lines.append((p, qty, disc, line_paid))
                shipping = 0.0 if (subtotal >= 249 or rng.random() < 0.15) else round(rng.uniform(17, 39), 2)
                total = round(subtotal + shipping, 2)
                if paid:
                    status = pick([("DELIVERED", 0.6), ("INVOICED", 0.2), ("PAYMENT_APPROVED", 0.2)], rng)[0]
                    if rng.random() < 0.03:
                        status = "RETURNED"
                else:
                    status = "PAYMENT_PENDING" if ((A[1] - d).days < 2 and rng.random() < 0.7) else "CANCELED"
                hour = pick(hours, rng)[0]
                local = datetime(d.year, d.month, d.day, hour, rng.randint(0, 59), rng.randint(0, 59))
                ot = (local + timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
                origin = "marketplace" if rng.random() < 0.15 else "ecommerce"
                mkt = "Mercado Livre" if origin == "marketplace" else None
                orders.append([f"rec{order_seq}", f"ORD-{order_seq}", ot, status, origin, method, {"pix": "Pix", "cartao": "Cartão de crédito", "boleto": "Boleto bancário"}[method],
                               shipping, (rng.choice([1, 2, 3, 4, 6, 10]) if method == "cartao" else 1), mkt, total, cust["email"], cust["phone"], f"0{rng.randint(1000000, 9999999)}",
                               "Cidade", cust["state"], "BR", "ecom1", ot, ot])
                for p, qty, disc, line_paid in lines:
                    items.append([f"ORD-{order_seq}", ot, status, p["id"], p["sku"], "B1", p["name"], qty, p["price"], disc, line_paid])
                if status in ("DELIVERED", "INVOICED", "PAYMENT_APPROVED", "RETURNED"):
                    paid_count += 1
                    if status != "RETURNED":
                        revenue_day += total
        day_stats[d] = {"sessions": total_sessions, "placed": placed_real, "paid": paid_count, "revenue": revenue_day}

        if bare:
            continue
        rows_target = None
        if B[0] <= d <= A[1]:
            rows_target = ga4_channels
        elif Y and Y[0] <= d <= Y[1]:
            rows_target = ga4_yoy
        if rows_target is not None:
            aov = (revenue_day / paid_count) if paid_count else 300.0
            for name, share, convw in CHANNELS:
                tr = placed_by_channel[name] * 0.95
                rows_target.append(ga4_row([d.strftime("%Y%m%d"), name], [int(sess[name]), int(sess[name] * 0.6), int(round(tr)), round(tr * aov * 0.97, 2)]))
        if B[0] <= d <= A[1]:
            views = checkouts / 0.52 / 0.085 * 1.6
            ga4_funnel.append(ga4_row([d.strftime("%Y%m%d")], [int(total_sessions), int(views), int(checkouts / 0.52), int(checkouts), int(round(purchases_ga4)), round(revenue_day * 0.97, 2)]))
            dev_norm = sum(sh * cw for _, sh, cw in DEVICES)
            for dev, share, convw in DEVICES:
                t = placed_real * 0.95 * (share * convw) / dev_norm
                ga4_devices.append(ga4_row([d.strftime("%Y%m%d"), dev], [int(total_sessions * share), int(round(t)), round(t * 300 * 0.97, 2)]))
            meta_mult = 1.25 if (scenario == "stockout" and in_a) else (0.60 if (scenario == "media" and in_a) else 1.0)
            cpm = 34.0 * (1.35 if (scenario == "stockout" and in_a) else 1.0) * (1.15 if d.month == 11 else 1.0) * math.exp(rng.gauss(0, 0.08))
            paid_social_orders = placed_by_channel["Paid Social"]
            meta_norm = sum(s * r for _, s, r in META_CAMPAIGNS)
            for idx, (cname, share, roasw) in enumerate(META_CAMPAIGNS):
                spend = 1500 * scale * share * meta_mult * wk * math.exp(rng.gauss(0, 0.10))
                imp = spend / cpm * 1000
                clicks = imp * 0.014 * math.exp(rng.gauss(0, 0.1))
                purchases = max(0, int(round(paid_social_orders * share * roasw / meta_norm * 1.6)))
                value = round(purchases * 300 * math.exp(rng.gauss(0, 0.1)), 2)
                meta_rows.append(["act_123", json.dumps({"campaign_id": f"23850{idx}", "campaign_name": cname, "objective": "OUTCOME_SALES", "spend": f"{spend:.2f}", "impressions": str(int(imp)), "clicks": str(int(clicks * 1.3)), "inline_link_clicks": str(int(clicks)),
                                                        "actions": [{"action_type": "omni_purchase", "value": str(purchases)}, {"action_type": "purchase", "value": str(purchases)}, {"action_type": "omni_add_to_cart", "value": str(int(clicks * 0.09))}, {"action_type": "omni_initiated_checkout", "value": str(int(clicks * 0.045))}],
                                                        "action_values": [{"action_type": "omni_purchase", "value": f"{value:.2f}"}, {"action_type": "purchase", "value": f"{value:.2f}"}],
                                                        "purchase_roas": [{"action_type": "omni_purchase", "value": f"{(value / spend) if spend else 0:.4f}"}],
                                                        "date_start": d.isoformat(), "date_stop": d.isoformat()}, ensure_ascii=False)])
            g_mult = 0.60 if (scenario == "media" and in_a) else 1.0
            paid_search_orders = placed_by_channel["Paid Search"]
            g_norm = sum(s * r for _, s, _c, r in GOOGLE_CAMPAIGNS)
            g_day = []
            for idx, (cname, share, ctype, roasw) in enumerate(GOOGLE_CAMPAIGNS):
                spend = 800 * scale * share * g_mult * wk * math.exp(rng.gauss(0, 0.10))
                cpc = {"SEARCH": 1.1, "SHOPPING": 0.8, "PERFORMANCE_MAX": 0.9}[ctype] * math.exp(rng.gauss(0, 0.08))
                clicks = spend / cpc
                g_day.append((cname, share, spend, clicks))
                imp = clicks / {"SEARCH": 0.045, "SHOPPING": 0.011, "PERFORMANCE_MAX": 0.02}[ctype]
                conv = paid_search_orders * share * roasw / g_norm * 1.25
                google_rows.append(["1234567890", json.dumps({"campaign": {"resourceName": f"customers/1234567890/campaigns/{idx + 1}", "id": str(9000 + idx), "name": cname, "status": "ENABLED", "advertisingChannelType": ctype},
                                                              "metrics": {"costMicros": str(int(spend * 1_000_000)), "impressions": str(int(imp)), "clicks": str(int(clicks)), "conversions": f"{conv:.2f}", "conversionsValue": f"{conv * 310:.2f}"},
                                                              "segments": {"date": d.isoformat()}}, ensure_ascii=False)])
            # GA4 por origem/mídia e campanha (determinístico: sem novos sorteios, para não mudar o resto dos dados)
            aov_d = (revenue_day / paid_count) if paid_count else 300.0
            ds = d.strftime("%Y%m%d")
            ps_tr = placed_by_channel["Paid Social"] * 0.95
            m_norm = sum(sh for _, sh, _r in META_CAMPAIGNS)
            for src, frac in (("facebook", 0.7), ("instagram", 0.3)):
                for cname, share, _r in META_CAMPAIGNS:
                    sess_sm = sess["Paid Social"] * frac * share / m_norm
                    tr = ps_tr * frac * share / m_norm
                    ga4_sources.append(ga4_row([ds, f"{src} / cpc", cname], [int(sess_sm), round(tr, 2), round(tr * aov_d * 0.97, 2), 0, 0]))
            ps_tr_g = placed_by_channel["Paid Search"] * 0.95
            g_share_norm = sum(sh for _c, sh, _s, _k in g_day)
            for cname, share, spend, clicks in g_day:
                sess_sm = sess["Paid Search"] * share / g_share_norm
                tr = ps_tr_g * share / g_share_norm
                ga4_sources.append(ga4_row([ds, "google / cpc", cname], [int(sess_sm), round(tr, 2), round(tr * aov_d * 0.97, 2), round(spend, 2), int(clicks)]))
            for src, frac in (("tiktok", 0.02), ("pinterest", 0.01)):
                sess_sm = total_sessions * frac
                tr = sess_sm * 0.006
                ga4_sources.append(ga4_row([ds, f"{src} / paid", f"{src}_prospeccao"], [int(sess_sm), round(tr, 2), round(tr * aov_d * 0.97, 2), 0, 0]))
            for name, sm in (("Organic Search", "google / organic"), ("Direct", "(direct) / (none)"), ("Email", "email / email"), ("Organic Social", "instagram / social"), ("Referral", "parceiro.com.br / referral")):
                tr = placed_by_channel[name] * 0.95
                ga4_sources.append(ga4_row([ds, sm, "(not set)"], [int(sess[name]), round(tr, 2), round(tr * aov_d * 0.97, 2), 0, 0]))

    write_csv(os.path.join(out_dir, "orders.csv"), ["id", "order_id", "order_time", "status", "order_origin", "payment_method", "payment_method_name", "order_shipping_value", "installments", "marketplace_name", "order_total_value", "user_email", "user_phone", "zip_code", "city", "address_state", "country", "ecommerce_id", "created_at", "updated_at"], orders)
    write_csv(os.path.join(out_dir, "order_items.csv"), ["order_id", "order_time", "order_status", "ecommerce_product_id", "ecommerce_product_sku_id", "ecommerce_brand_id", "product_name", "quantity", "unit_price", "discount_value", "paid_price"], items)
    manifest = {"periods": {"A": list(period), "B": list(compare), "YoY": list(yoy) if yoy else None}, "ga4": {}, "requestIds": {}, "sector": "moda", "listed_at": datetime.now(timezone.utc).isoformat(), "fixture": {"scenario": scenario, "seed": seed, "break_day": break_day.isoformat(), "hero": hero["name"]}}
    public = lambda m: {k: v for k, v in m.items() if k != "fixture"}  # noqa: E731  (o cenário plantado não vai para o disco)
    if bare:
        with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as fh:
            json.dump(public(manifest), fh, ensure_ascii=False, indent=1)
        return manifest

    manifest["ga4"] = {"ga4_channels": {"dimensions": ["date", "sessionDefaultChannelGroup"], "metrics": ["sessions", "newUsers", "transactions", "totalRevenue"]},
                       "ga4_channels_yoy": {"dimensions": ["date", "sessionDefaultChannelGroup"], "metrics": ["sessions", "newUsers", "transactions", "totalRevenue"]},
                       "ga4_funnel": {"dimensions": ["date"], "metrics": ["sessions", "itemViewEvents", "addToCarts", "checkouts", "ecommercePurchases", "totalRevenue"]},
                       "ga4_devices": {"dimensions": ["date", "deviceCategory"], "metrics": ["sessions", "transactions", "totalRevenue"]},
                       "ga4_landing_organic_A": {"dimensions": ["landingPagePlusQueryString"], "metrics": ["sessions", "transactions", "totalRevenue"]},
                       "ga4_landing_organic_B": {"dimensions": ["landingPagePlusQueryString"], "metrics": ["sessions", "transactions", "totalRevenue"]},
                       "ga4_sources": {"dimensions": ["date", "sessionSourceMedium", "sessionCampaignName"], "metrics": ["sessions", "transactions", "totalRevenue", "advertiserAdCost", "advertiserAdClicks"]}}
    write_csv(os.path.join(out_dir, "ga4_channels.csv"), ["source_account_id", "row_json"], [["properties/1", r] for r in ga4_channels])
    if Y:
        write_csv(os.path.join(out_dir, "ga4_channels_yoy.csv"), ["source_account_id", "row_json"], [["properties/1", r] for r in ga4_yoy])
    write_csv(os.path.join(out_dir, "ga4_funnel.csv"), ["source_account_id", "row_json"], [["properties/1", r] for r in ga4_funnel])
    write_csv(os.path.join(out_dir, "ga4_devices.csv"), ["source_account_id", "row_json"], [["properties/1", r] for r in ga4_devices])
    land_norm = sum(1.0 / (k + 1) ** 1.1 for k in range(len(LANDINGS)))
    for tag, P in (("A", A), ("B", B)):
        org_sessions = sum(day_stats[d]["sessions"] * 0.22 for d in daterange(P[0], P[1]))
        rows = []
        for i, page in enumerate(LANDINGS):
            s = org_sessions * (1.0 / (i + 1) ** 1.1) / land_norm * math.exp(rng.gauss(0, 0.08))
            if tag == "A" and page.startswith("/blog") and scenario == "media":
                s *= 0.7
            cr = 0.004 if "blog" in page else 0.016
            rows.append(["properties/1", ga4_row([page], [int(s), int(s * cr), round(s * cr * 300, 2)])])
        write_csv(os.path.join(out_dir, f"ga4_landing_organic_{tag}.csv"), ["source_account_id", "row_json"], rows)
    write_csv(os.path.join(out_dir, "ga4_sources.csv"), ["source_account_id", "row_json"], [["properties/1", r] for r in ga4_sources])
    if not no_ads:
        write_csv(os.path.join(out_dir, "meta_ads.csv"), ["source_account_id", "result_json"], meta_rows)
        write_csv(os.path.join(out_dir, "google_ads.csv"), ["source_account_id", "result_json"], google_rows)

    # Navegação do SDK (cobertura parcial ≈ 30% das sessões, rastreia carrinho)
    nav_header = ["dimension_type", "dimension_value", "events_count", "sessions_count", "devices_count", "pageviews_count", "product_views_count", "view_cart_count", "add_to_cart_count", "checkout_count", "purchase_count", "first_event_at", "last_event_at"]
    url_norm = sum(1.0 / (k + 1) for k in range(len(LANDINGS)))
    for tag, P in (("A", A), ("B", B)):
        days = list(daterange(P[0], P[1]))
        S = sum(day_stats[d]["sessions"] for d in days) * 0.30
        placed = sum(day_stats[d]["placed"] for d in days) * 0.30
        chk = placed / (0.50 if (scenario == "checkout" and tag == "A") else 0.62) / 0.95
        atc = chk / 0.52
        pv = atc / 0.085
        first, last = f"{P[0]} 08:00:00", f"{P[1]} 22:00:00"
        write_csv(os.path.join(out_dir, f"nav_summary_{tag}.csv"), nav_header, [["summary", "all", int(S * 9), int(S), int(S * 0.9), int(S * 4.2), int(pv), int(atc * 1.3), int(atc), int(chk), int(placed), first, last]])
        write_csv(os.path.join(out_dir, f"nav_event_type_{tag}.csv"), nav_header, [["event_type", et, int(c), int(S * sh), int(S * sh * 0.9), 0, 0, 0, 0, 0, 0, first, last] for et, c, sh in (("page_viewed", S * 4.2, 1.0), ("product_viewed", pv, 0.6), ("add_to_cart", atc, 0.05), ("checkout", chk, 0.025), ("purchase", placed, 0.012), ("scroll_depth_reached", S * 2, 0.7))])
        srcs = [("(not set)", 0.55), ("google", 0.15), ("facebook", 0.12), ("email", 0.08), ("adstart", 0.04), ("instagram", 0.06)]
        write_csv(os.path.join(out_dir, f"nav_utm_source_{tag}.csv"), nav_header, [["utm_source", s, int(S * sh * 9), int(S * sh), int(S * sh * 0.9), int(S * sh * 4.2), int(pv * sh), 0, int(atc * sh), int(chk * sh), int(placed * sh), first, last] for s, sh in srcs])
        url_rows = []
        for i, page in enumerate(LANDINGS):
            sh = (1.0 / (i + 1)) / url_norm
            is_pdp = page.count("-") >= 2 and "blog" not in page
            url_rows.append(["url", f"https://loja.exemplo.com.br{page}", int(S * sh * 3), int(S * sh), int(S * sh * 0.9), int(S * sh * 1.2), int(S * sh * (0.9 if is_pdp else 0.1)), 0, int(S * sh * (0.08 if is_pdp else 0.01)), 0, 0, first, last])
        for row in url_rows:  # PDP do herói: muitas visitas e nenhum carrinho quando está em ruptura
            if row[1].endswith("/vestido-midi-floral-azul"):
                row[6] = int(S * 0.08); row[8] = 0 if (scenario == "stockout" and tag == "A") else int(S * 0.08 * 0.09)
        write_csv(os.path.join(out_dir, f"nav_url_{tag}.csv"), nav_header, url_rows)

    # CRM
    crm_header = ["message_campaign_id", "account_timezone_year", "account_timezone_month", "account_timezone_day", "sent_messages", "delivered_messages", "opened_messages", "clicked_messages", "bounced_messages", "complained_messages", "unsubscribed_messages", "delivery_rate", "open_rate", "click_rate", "bounce_rate", "complaint_rate", "unsubscribe_rate"]
    crm_rows = []
    camps = [("cmp_welcome", "Loja Exemplo | Boas-vindas | E1", "audience", 40), ("cmp_cart", "Loja Exemplo | Carrinho abandonado | E1", "cart", 65), ("cmp_news", "Loja Exemplo | Newsletter | Semanal", "audience", 0)]
    for d in daterange(B[0], A[1]):
        for cid, name, trig, daily in camps:
            sent = daily * math.exp(rng.gauss(0, 0.15)) if daily else (15000 if d.weekday() == 1 else 0)
            if not sent:
                continue
            deliv = sent * 0.985
            bounce = sent - deliv
            opened = deliv * (0.42 if daily else 0.21)
            clicked = deliv * (0.06 if daily else 0.018)
            compl = deliv * 0.0002
            unsub = deliv * 0.0015
            crm_rows.append([cid, d.year, d.month, d.day, int(sent), int(deliv), int(opened), int(clicked), int(bounce), int(compl), int(unsub), round(deliv / sent, 4), round(opened / deliv, 4), round(clicked / deliv, 4), round(bounce / sent, 4), round(compl / deliv, 5), round(unsub / deliv, 4)])
    write_csv(os.path.join(out_dir, "campaign_metrics_day.csv"), crm_header, crm_rows)
    with open(os.path.join(out_dir, "campaigns.json"), "w", encoding="utf-8") as fh:
        json.dump([{"id": cid, "name": name, "status": "active", "trigger": trig, "scheduling": "continuous" if trig == "cart" else "once", "audienceId": "aud1", "firstSentAt": "2026-03-10T12:00:00.000Z"} for cid, name, trig, _ in camps], fh, ensure_ascii=False, indent=1)

    # Estoque e feed
    inv_items = []
    for i, p in enumerate(products):
        qty = rng.randint(5, 300)
        upd = f"{A[1]}T03:00:00.000Z"
        if p is hero and scenario == "stockout":
            qty, upd = 0, f"{break_day}T10:00:00.000Z"
        elif i in (33, 37):
            qty = 0  # ruptura em produto de pouca demanda
        inv_items.append({"sku": p["sku"], "product": p["id"], "name": p["name"], "variant": "Único", "status": "ACTIVE", "qty": qty, "updatedAt": upd})
    inv_items.append({"sku": "SKU-900", "product": "P900", "name": "Peça encalhada inverno", "variant": "Único", "status": "ACTIVE", "qty": 140, "updatedAt": f"{A[1]}T03:00:00.000Z"})
    inv_items.append({"sku": "SKU-901", "product": "P901", "name": "Bota cano alto", "variant": "38", "status": "ACTIVE", "qty": 60, "updatedAt": f"{A[1]}T03:00:00.000Z"})
    with open(os.path.join(out_dir, "inventory.json"), "w", encoding="utf-8") as fh:
        json.dump({"total": len(inv_items), "items": inv_items}, fh, ensure_ascii=False, indent=1)
    price_by_sku = {p["sku"]: p["price"] for p in products}
    write_csv(os.path.join(out_dir, "feed.csv"), ["item_id", "title", "availability", "price_amount", "brand", "item_status", "validation_errors"],
              [[it["sku"], it["name"], "OUT_OF_STOCK" if it["qty"] == 0 else "IN_STOCK", price_by_sku.get(it["sku"], 199.9), "Loja Exemplo", "invalid" if i % 20 == 19 else "active", "missing gtin" if i % 20 == 19 else None] for i, it in enumerate(inv_items)])

    # Benchmark (setor moda, valores plausíveis; percentis ordenados por "melhor")
    bench = [("ADSTART_ECOM_AOV", 230, 380, 600), ("ADSTART_ECOM_GLOBAL_ROAS", 5.0, 9.0, 16.0), ("ADSTART_ECOM_MEDIA_PERCENTAGE", 0.16, 0.10, 0.06), ("CAC_NEW_CUSTOMERS", 80, 50, 30), ("CAC_TOTAL_CUSTOMERS", 45, 28, 15),
             ("FACEBOOK_CPM", 32, 24, 17), ("FACEBOOK_CPC", 1.6, 1.1, 0.7), ("FACEBOOK_CTR", 0.012, 0.018, 0.026), ("FACEBOOK_ROAS", 3.5, 5.5, 9.0), ("FACEBOOK_COST_PER_ACTION_ADD_TO_CART", 9, 6, 4), ("FACEBOOK_COST_PER_ACTION_INITIATE_CHECKOUT", 25, 16, 10), ("FACEBOOK_COST_PER_ACTION_PURCHASE", 70, 45, 28),
             ("GOOGLE_CPM", 28, 20, 14), ("GOOGLE_CPC", 1.3, 0.9, 0.6), ("GOOGLE_CTR", 0.035, 0.05, 0.07), ("GOOGLE_CONVERSIONS_VALUE_BY_COST", 5.0, 8.0, 13.0), ("GOOGLE_COST_PER_ADD_TO_CART", 8, 5, 3), ("GOOGLE_COST_PER_PURCHASE", 60, 40, 25),
             ("GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE", 0.012, 0.018, 0.026), ("GOOGLE_ANALYTICS_AVERAGE_PURCHASE_REVENUE", 240, 390, 610), ("GOOGLE_ANALYTICS_AVERAGE_SESSION_DURATION", 95, 140, 200), ("GOOGLE_SEARCH_CONSOLE_CTR", 0.025, 0.04, 0.06)]
    write_csv(os.path.join(out_dir, "benchmark.csv"), ["metric_key", "dimension_type", "dimension_value", "snapshots_count", "min_value_min", "max_value_max", "average_value_mean", "p50_value_mean", "p75_value_mean", "p90_value_mean", "range_start_date", "range_end_date"],
              [[k, "sector", "moda", 180, min(p50, p90) * 0.3, max(p50, p90) * 3, (p50 + p75) / 2, p50, p75, p90, f"{A[1].year - 1}-{A[1].month:02d}-01 00:00:00", f"{A[1]} 00:00:00"] for k, p50, p75, p90 in bench])
    with open(os.path.join(out_dir, "kb_suggestions.json"), "w", encoding="utf-8") as fh:
        json.dump(KB_SUGGESTIONS if scenario == "checkout" else KB_SUGGESTIONS[:3], fh, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(public(manifest), fh, ensure_ascii=False, indent=1)
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_dir")
    ap.add_argument("--scenario", default="stable", choices=["checkout", "stockout", "media", "stable", "bare"])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--period", nargs=2, default=["2026-09-01", "2026-09-30"])
    ap.add_argument("--compare", nargs=2, default=["2026-08-01", "2026-08-31"])
    ap.add_argument("--yoy", nargs=2, default=["2025-09-01", "2025-09-30"])
    ap.add_argument("--no-yoy", action="store_true")
    ap.add_argument("--scale", type=float, default=1.0, help="tamanho da loja (1,0 ≈ 50 pedidos/dia)")
    ap.add_argument("--no-ads", action="store_true", help="sem meta_ads.csv e google_ads.csv (Meta e Google Ads não conectados; testa o fallback pelo GA4)")
    args = ap.parse_args(argv)
    m = generate(args.out_dir, args.scenario, args.seed, tuple(args.period), tuple(args.compare), None if args.no_yoy else tuple(args.yoy), scale=args.scale, no_ads=args.no_ads)
    print(f"fixture '{args.scenario}' em {args.out_dir} (semente {args.seed}, quebra em {m['fixture']['break_day']}, herói: {m['fixture']['hero']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
