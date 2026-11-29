#!/usr/bin/env python3
"""Testes de analyze_store.py com dados sintéticos.

Gera uma loja fictícia com padrões plantados e confere que o script os
encontra: segmentos RFM, ciclo de recompra, par de afinidade, pico de
sexta-feira e de dezembro, SKU em ruptura, SKU parado, maior salto do funil,
tema de atendimento dominante e ranking de oportunidades. Também confere que
uma pasta vazia não derruba o script.

Rodar (da pasta scripts/):
    python3 -I test_analyze_store.py
"""
from __future__ import annotations

import csv
import json
import os
import random
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_store as az  # noqa: E402

AS_OF = datetime(2026, 10, 16, 23, 59, 59)
PRODUCTS = {
    "P1": ("Calça Jeans Skinny", 149.90, "SKU-P1"),
    "P2": ("Cinto de Couro", 59.90, "SKU-P2"),
    "P3": ("Camiseta Básica", 49.90, "SKU-P3"),
    "P4": ("Jaqueta Jeans", 229.90, "SKU-P4"),
    "P5": ("Meia Kit 3", 29.90, "SKU-P5"),
    "P6": ("Tênis Casual", 199.90, "SKU-P6"),
    "P7": ("Boné", 39.90, "SKU-P7"),
    "P9": ("Vestido Festa", 299.90, "SKU-P9"),
}


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL)
        w.writerow(header)
        for r in rows:
            w.writerow(["\\N" if v is None else v for v in r])


def build_store(data_dir, seed=7):
    rng = random.Random(seed)
    orders, items = [], []
    oid = [1000]

    def add_order(email, when, prods, status="PAYMENT_APPROVED", phone=None):
        oid[0] += 1
        o = f"O{oid[0]}"
        total = 0.0
        for p in prods:
            name, price, sku = PRODUCTS[p]
            q = 1
            items.append([f"I{len(items)}", o, o, when.strftime("%Y-%m-%d %H:%M:%S"), status, "ec1", p, sku, "B1" if p in ("P1", "P4") else "B2", name, q, price, 0, price * q, when.strftime("%Y-%m-%d"), "", ""])
            total += price * q
        shipping = 15.0
        orders.append([f"R{o}", o, when.strftime("%Y-%m-%d %H:%M:%S"), status, "site", "credit_card", rng.choice(["Pix", "Cartão", "Cartão", "Boleto"]), shipping, rng.choice([1, 1, 3, 6]), "", round(total + shipping, 2), email, phone, "89000-000", "Blumenau", rng.choice(["SC", "SC", "SP", "PR", "RJ"]), "BR", "ec1", when.strftime("%Y-%m-%d %H:%M:%S"), when.strftime("%Y-%m-%d %H:%M:%S")])
        return o

    def random_basket():
        if rng.random() < 0.35:
            b = ["P1"]
            if rng.random() < 0.8:
                b.append("P2")  # par plantado
            return b
        pool = ["P3", "P4", "P5", "P6", "P7"]
        return rng.sample(pool, k=rng.choice([1, 1, 1, 2]))

    def random_day(start, end):
        # sexta 3x mais provável; dezembro 3x (só nas primeiras compras; recompras seguem o ciclo)
        while True:
            d = start + timedelta(days=rng.randint(0, (end - start).days))
            w_day = 3.0 if d.weekday() == 4 else 1.0
            w_month = 3.0 if d.month == 12 else 1.0
            if rng.random() < (w_day * w_month) / 9.0:
                return d.replace(hour=rng.choice([10, 12, 14, 20, 20, 21]), minute=rng.randint(0, 59))

    start, end = datetime(2024, 1, 1), AS_OF
    # 300 clientes "normais": 60% compram 1 vez, 40% recorrentes com ciclo ~45 dias
    for i in range(300):
        email = f"c{i}@teste.com"
        first = random_day(start, end - timedelta(days=5))
        add_order(email, first, random_basket())
        if rng.random() < 0.4:
            t = first
            for _ in range(rng.randint(1, 4)):
                t = t + timedelta(days=rng.randint(40, 50))
                if t > end:
                    break
                add_order(email, t, random_basket())
    # plantados
    t = AS_OF - timedelta(days=5)
    for n in range(6):
        add_order("champ@teste.com", t - timedelta(days=45 * n), ["P4", "P6", "P1"])
    add_order("hib@teste.com", AS_OF - timedelta(days=400), ["P3"])
    add_order("hib@teste.com", AS_OF - timedelta(days=445), ["P3"])
    for n in range(3):
        add_order("risk@teste.com", AS_OF - timedelta(days=130 + 45 * n), ["P4", "P6", "P9"])
    add_order("new@teste.com", AS_OF - timedelta(days=10), ["P1", "P2"])
    add_order("cancel@teste.com", AS_OF - timedelta(days=3), ["P9"], status="CANCELED")
    add_order(None, AS_OF - timedelta(days=2), ["P3"], phone="+55 47 99999-0000")
    # ruptura: P2 vendeu nos últimos 90 dias e está com saldo 0; P9 parado com saldo 100 (só vendeu há > 90 dias)
    write_csv(os.path.join(data_dir, "ecommerce_orders.csv"),
              ["id", "order_id", "order_time", "status", "order_origin", "payment_method", "payment_method_name", "order_shipping_value", "installments", "marketplace_name", "order_total_value", "user_email", "user_phone", "zip_code", "city", "address_state", "country", "ecommerce_id", "created_at", "updated_at"], orders)
    write_csv(os.path.join(data_dir, "ecommerce_order_products.csv"),
              ["id", "ecommerce_order_id", "order_id", "order_time", "order_status", "ecommerce_id", "ecommerce_product_id", "ecommerce_product_sku_id", "ecommerce_brand_id", "product_name", "quantity", "unit_price", "discount_value", "paid_price", "order_date", "created_at", "updated_at"], items)
    customers = [[f"K{i}", None, f"Cliente {i}", f"c{i}@teste.com", None, "[]", 0, 0, "2025-01-01 00:00:00", "2025-01-01 00:00:00"] for i in range(300)]
    customers += [[f"L{i}", None, f"Lead {i}", f"lead{i}@teste.com", None, "[]", 0, 0, "2026-09-01 00:00:00", "2026-09-01 00:00:00"] for i in range(40)]
    customers += [["X1", None, "Sem contato", None, None, "[]", 0, 0, "2026-09-01 00:00:00", "2026-09-01 00:00:00"]]
    write_csv(os.path.join(data_dir, "customers.csv"), ["id", "customer_platform_id", "full_name", "email", "phone", "addresses", "orders_amount", "ltv", "created_at", "updated_at"], customers)
    feed = [[f"F{p}", "feed1", "Feed loja", "https://loja.com/feed.xml", "XML", "ACTIVE", sku, name, "OUT_OF_STOCK" if p == "P2" else "IN_STOCK", price, "BRL", "Loja", "NEW", "ACTIVE", "", "2026-10-16 00:00:00", "", ""] for p, (name, price, sku) in PRODUCTS.items()]
    write_csv(os.path.join(data_dir, "product_feed_items.csv"), ["id", "feed_id", "feed_name", "feed_url", "feed_format", "feed_status", "item_id", "title", "availability", "price_amount", "price_currency", "brand", "condition", "item_status", "validation_errors", "last_seen_at", "created_at", "updated_at"], feed)
    inv = {"total": 8, "items": [
        {"sku": "SKU-P1", "product": "P1", "name": "Calça Jeans Skinny", "variant": "38", "status": "ACTIVE", "qty": 40, "updatedAt": "2026-10-15"},
        {"sku": "SKU-P2", "product": "P2", "name": "Cinto de Couro", "variant": None, "status": "ACTIVE", "qty": 0, "updatedAt": "2026-10-15"},
        {"sku": "SKU-P3", "product": "P3", "name": "Camiseta Básica", "variant": "M", "status": "ACTIVE", "qty": 10, "updatedAt": "2026-10-15"},
        {"sku": "SKU-P4", "product": "P4", "name": "Jaqueta Jeans", "variant": "M", "status": "ACTIVE", "qty": 5, "updatedAt": "2026-10-15"},
        {"sku": "SKU-P5", "product": "P5", "name": "Meia Kit 3", "variant": None, "status": "ACTIVE", "qty": None, "updatedAt": None},
        {"sku": "SKU-P6", "product": "P6", "name": "Tênis Casual", "variant": "41", "status": "ACTIVE", "qty": 12, "updatedAt": "2026-10-15"},
        {"sku": "SKU-P7", "product": "P7", "name": "Boné", "variant": None, "status": "ACTIVE", "qty": 7, "updatedAt": "2026-10-15"},
        {"sku": "SKU-P9", "product": "P9", "name": "Vestido Festa", "variant": "P", "status": "ACTIVE", "qty": 100, "updatedAt": "2026-10-15"},
    ]}
    with open(os.path.join(data_dir, "inventory.json"), "w", encoding="utf-8") as fh:
        json.dump(inv, fh)
    nav_header = ["dimension_type", "dimension_value", "events_count", "sessions_count", "devices_count", "pageviews_count", "product_views_count", "view_cart_count", "add_to_cart_count", "checkout_count", "purchase_count", "first_event_at", "last_event_at"]
    write_csv(os.path.join(data_dir, "navigation_summary.csv"), nav_header, [["summary", "all", 5000, 1000, 900, 3000, 600, 250, 200, 100, 50, "2026-07-18 00:00:00", "2026-10-16 00:00:00"]])
    write_csv(os.path.join(data_dir, "navigation_event_type.csv"), nav_header, [["event_type", "page_viewed", 3000, 1000, 900, 3000, 0, 0, 0, 0, 0, "", ""], ["event_type", "product_viewed", 600, 400, 380, 0, 600, 0, 0, 0, 0, "", ""], ["event_type", "add_to_cart", 200, 150, 140, 0, 0, 0, 200, 0, 0, "", ""]])
    write_csv(os.path.join(data_dir, "navigation_url.csv"), nav_header, [["url", "https://loja.com/", 2000, 800, 700, 2000, 0, 0, 0, 0, 0, "", ""], ["url", "https://loja.com/calca-jeans?utm_source=x", 500, 300, 280, 500, 300, 0, 0, 0, 0, "", ""]])
    write_csv(os.path.join(data_dir, "message_campaign_metrics.csv"),
              ["message_campaign_id", "account_timezone_day", "account_timezone_month", "account_timezone_year", "event_type", "events_count", "sent_messages", "delivered_messages", "opened_messages", "clicked_messages", "bounced_messages", "complained_messages", "unsubscribed_messages", "delivery_rate", "open_rate", "click_rate", "bounce_rate", "complaint_rate", "unsubscribe_rate", "first_event_at", "last_event_at"],
              [["C1", None, None, None, None, 1000, 1000, 950, 300, 40, 50, 0, 2, 0.95, 0.3158, 0.0421, 0.05, 0, 0.002, "2026-09-01 00:00:00", "2026-09-02 00:00:00"],
               ["C2", None, None, None, None, 500, 500, 495, 200, 30, 5, 0, 1, 0.99, 0.404, 0.0606, 0.01, 0, 0.002, "2026-09-10 00:00:00", "2026-09-11 00:00:00"]])
    with open(os.path.join(data_dir, "campaigns.json"), "w", encoding="utf-8") as fh:
        json.dump([{"id": "C1", "name": "Promo Setembro", "status": "paused", "trigger": "audience", "scheduling": "once"},
                   {"id": "C2", "name": "Boas-vindas", "status": "active", "trigger": "audience", "scheduling": "continuous"}], fh)
    kbs = [
        {"id": "k1", "name": "Dúvidas sobre o tamanho", "purpose": "tabela de medidas", "keywords": "tamanho", "content": "Oriente a usar a tabela de medidas. Trabalhamos do tamanho 4 ao 18.", "score": 6.0},
        {"id": "k2", "name": "Qual tamanho comprar", "purpose": "", "keywords": "", "content": "Verifique as medidas da peça e compare com uma roupa que já veste bem.", "score": 5.0},
        {"id": "k3", "name": "Tamanhos e medidas das peças de inverno", "purpose": "", "keywords": "", "content": "Medidas da peça fora do corpo, esticada.", "score": 7.0},
        {"id": "k4", "name": "Instruções de troca", "purpose": "", "keywords": "", "content": "Trocas e devoluções em até 30 dias para troca pelo formulário do site.", "score": 8.0},
        {"id": "k5", "name": "Frete grátis", "purpose": "", "keywords": "", "content": "Frete grátis acima de R$ 199 para todo o Brasil. Parcelamos em até 6x sem juros no cartão.", "score": 7.5},
    ]
    with open(os.path.join(data_dir, "knowledge_bases.json"), "w", encoding="utf-8") as fh:
        json.dump(kbs, fh, ensure_ascii=False)


class SyntheticStoreTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="adstart-crm-test-")
        cls.data = os.path.join(cls.tmp, "data")
        os.makedirs(cls.data)
        build_store(cls.data)
        cls.res, cls.per_customer = az.analyze(cls.data, AS_OF, 90, 0, 3, az.DEFAULT_APPROVED)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_sources_and_kpis(self):
        status = {s["source"]: s["status"] for s in self.res["sources"]}
        self.assertEqual(status["Pedidos"], "ok")
        self.assertEqual(status["GA4"], "não consultado")
        self.assertEqual(status["Conversas de atendimento"], "indisponível")
        k = self.res["kpis"]
        self.assertTrue(k["available"])
        self.assertEqual(k["status_counts_all"].get("CANCELED"), 1)
        self.assertGreater(k["orders"], 300)
        self.assertGreater(k["repeat_buyer_rate"], 0.3)
        self.assertAlmostEqual(k["aov"], k["revenue"] / k["orders"], places=2)
        self.assertEqual(k["orders_without_customer_key"], 0)  # pedido só com telefone tem chave

    def test_rfm_segments(self):
        rf = self.res["rfm"]
        self.assertTrue(rf["available"])
        self.assertEqual(rf["repurchase_cycle_source"], "observed")
        self.assertTrue(40 <= rf["repurchase_cycle_days"] <= 50, rf["repurchase_cycle_days"])
        pc = self.per_customer
        self.assertEqual(pc["email:champ@teste.com"]["segment"], "Campeão")
        self.assertEqual(pc["email:hib@teste.com"]["segment"], "Hibernando")
        self.assertEqual(pc["email:risk@teste.com"]["segment"], "Em risco")
        self.assertTrue(pc["email:risk@teste.com"]["high_value_at_risk"])
        self.assertEqual(pc["email:new@teste.com"]["segment"], "Novo")
        self.assertNotIn("email:cancel@teste.com", pc)  # cancelado não entra
        self.assertIn("phone:5547999990000", pc)
        seg = {s["segment"]: s for s in rf["segments"]}
        self.assertEqual(sum(s["customers"] for s in rf["segments"]), rf["customers_scored"])
        self.assertAlmostEqual(sum(s["share_revenue"] for s in rf["segments"]), 1.0, places=2)
        self.assertGreaterEqual(rf["high_value_at_risk"]["customers"], 1)
        self.assertEqual(rf["leads_without_purchase"], 40)
        self.assertEqual(rf["customers_without_contact_key"], 1)
        self.assertEqual(pc["email:champ@teste.com"]["r"], 5)
        self.assertEqual(pc["email:champ@teste.com"]["f"], 5)

    def test_cohorts(self):
        co = self.res["cohorts"]
        self.assertTrue(co["available"])
        d = co["days_to_second_order"]
        self.assertTrue(40 <= d["p50"] <= 50, d)
        mature = [c for c in co["cohorts"] if c["repurchase_90d"] is not None]
        self.assertTrue(mature)
        self.assertTrue(all(0 <= c["repurchase_90d"] <= 1 for c in mature))
        recent = [c for c in co["cohorts"] if c["cohort"] == "2026-10"]
        self.assertTrue(recent and recent[0]["repurchase_30d"] is None)  # coorte imatura

    def test_categories_and_products(self):
        cp = self.res["categories"]
        self.assertTrue(cp["available"])
        self.assertIn("marca", cp["category_method"])
        self.assertAlmostEqual(sum(c["share"] for c in cp["categories"]), 1.0, places=2)
        top = cp["top_products_by_orders"][0]["name"]
        self.assertEqual(top, "Calça Jeans Skinny")

    def test_affinity_pair(self):
        af = self.res["affinity"]
        self.assertTrue(af["available"])
        best = af["pairs"][0]
        self.assertEqual({best["a_name"], best["b_name"]}, {"Calça Jeans Skinny", "Cinto de Couro"})
        self.assertGreater(best["lift"], 1.5)
        conf_p1_to_p2 = best["confidence_a_to_b"] if best["a"] == "P1" else best["confidence_b_to_a"]
        self.assertGreater(conf_p1_to_p2, 0.7)

    def test_seasonality(self):
        se = self.res["seasonality"]
        self.assertTrue(se["available"])
        wd = {w["weekday"]: w["index"] for w in se["weekday_index"]}
        self.assertGreater(wd["sexta"], 1.8, wd)
        self.assertIn("sexta", [w["weekday"] for w in se["peak_weekdays"]])
        mi = {m["label"]: m["index"] for m in se["month_index"]}
        self.assertGreater(mi["dez"], 1.3, mi)
        self.assertIn("dez", [m["label"] for m in se["peak_months"]])
        self.assertNotIn("2026-10", [m["month"] for m in se["monthly"]])  # mês corrente excluído

    def test_inventory(self):
        inv = self.res["inventory"]
        self.assertTrue(inv["available"])
        self.assertIn("SKU-P2", [r["sku"] for r in inv["stockout_with_demand"]])
        self.assertIn("SKU-P9", [r["sku"] for r in inv["idle_stock"]])
        self.assertEqual(inv["unknown_quantity"], 1)
        self.assertGreater(inv["stockout_lost_revenue_30d"], 0)
        p9 = next(r for r in inv["idle_stock"] if r["sku"] == "SKU-P9")
        self.assertAlmostEqual(p9["stock_value"], 100 * 299.90, places=1)
        self.assertTrue(inv["feed"]["usable"])
        self.assertIn("Cinto de Couro", inv["feed"]["out_of_stock"])

    def test_funnel_and_campaigns(self):
        fu = self.res["funnel"]
        self.assertTrue(fu["available"])
        self.assertEqual(fu["biggest_drop"]["from"], "visualizações de produto")
        self.assertEqual(fu["biggest_drop"]["to"], "adições ao carrinho")
        self.assertEqual(fu["top_urls"][0]["url"], "https://loja.com/")
        c = fu["campaigns"]
        self.assertEqual(c["count"], 2)
        self.assertEqual(c["rows"][0]["name"], "Promo Setembro")
        self.assertTrue(any("bounce" in a for a in c["alerts"]))
        self.assertFalse(any("Boas-vindas" in a for a in c["alerts"]))
        self.assertEqual(fu["campaign_inventory"]["active"][0]["name"], "Boas-vindas")

    def test_voice(self):
        vo = self.res["voice"]
        self.assertTrue(vo["available"])
        self.assertEqual(vo["themes"][0]["theme"], "escolha_produto")
        self.assertEqual(vo["themes"][0]["bases"], 3)
        kinds = {(p["type"], p["value"]) for p in vo["promises"]}
        self.assertIn(("frete grátis acima de", "R$ 199"), kinds)
        self.assertIn(("parcelamento sem juros", "6x"), kinds)
        self.assertIn(("prazo de troca", "30 dias"), kinds)

    def test_opportunities_ranked(self):
        ops = self.res["opportunities"]
        self.assertGreaterEqual(len(ops), 6)
        vals = [o["potential_revenue"] for o in ops if o["potential_revenue"] is not None]
        self.assertEqual(vals, sorted(vals, reverse=True))
        self.assertEqual([o["rank"] for o in ops], list(range(1, len(ops) + 1)))
        names = " ".join(o["opportunity"] for o in ops)
        for needle in ("2ª compra", "Em risco", "Hibernando", "Cross-sell", "carrinho", "ruptura", "parados", "dez", "Escolha do produto"):
            self.assertIn(needle, names, needle)
        for o in ops:
            self.assertTrue(o["premises"], o["opportunity"])
            self.assertTrue(o["skill"])
        self.assertIsNone(ops[-1]["potential_revenue"])  # objeção fica por último, sem estimativa

    def test_markdown_and_json(self):
        md = az.render_md(self.res)
        self.assertIn("## Oportunidades ranqueadas", md)
        self.assertIn("R$ ", md)
        self.assertIn("Calça Jeans Skinny", md)
        json.dumps(self.res, ensure_ascii=False, default=str)  # serializável

    def test_cli(self):
        out = os.path.join(self.tmp, "a.json")
        rc = az.main([self.data, "--as-of", "2026-10-16", "--out", out])
        self.assertEqual(rc, 0)
        self.assertTrue(os.path.exists(out))
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "a.md")))
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "rfm_per_customer.json")))


class EmptyStoreTest(unittest.TestCase):
    def test_empty_dir(self):
        tmp = tempfile.mkdtemp(prefix="adstart-crm-empty-")
        try:
            res, pc = az.analyze(tmp, AS_OF, 90, -3, 3, az.DEFAULT_APPROVED)
            for key in ("kpis", "rfm", "cohorts", "categories", "affinity", "seasonality", "inventory", "funnel", "voice"):
                self.assertFalse(res[key]["available"], key)
                self.assertIn("reason", res[key])
            self.assertEqual(res["opportunities"], [])
            self.assertIsNone(pc)
            md = az.render_md(res)
            self.assertIn("Não disponível", md)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_headers_only(self):
        tmp = tempfile.mkdtemp(prefix="adstart-crm-hdr-")
        try:
            with open(os.path.join(tmp, "ecommerce_orders.csv"), "w", encoding="utf-8") as fh:
                fh.write("id,order_id,order_time,status,order_total_value,user_email\n")
            res, _ = az.analyze(tmp, AS_OF, 90, -3, 3, az.DEFAULT_APPROVED)
            self.assertEqual(next(s for s in res["sources"] if s["source"] == "Pedidos")["status"], "vazio")
            self.assertFalse(res["kpis"]["available"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class HelpersTest(unittest.TestCase):
    def test_null_and_parse(self):
        self.assertIsNone(az.null("\\N"))
        self.assertIsNone(az.null(""))
        self.assertEqual(az.parse_dt("2026-09-01 11:59:05").hour, 11)
        self.assertEqual(az.parse_dt("2026-09-01T11:59:05.123Z").second, 5)
        self.assertEqual(az.parse_dt("2026-10-16 06:11:23.022").day, 16)
        self.assertEqual(az.customer_key(" Ana@X.com ", None), "email:ana@x.com")
        self.assertEqual(az.customer_key(None, "+55 (47) 9999-0000"), "phone:554799990000")
        self.assertIsNone(az.customer_key("\\N", "\\N"))

    def test_quintiles(self):
        vals = {f"k{i}": i for i in range(100)}
        hi = az.quintile_scores(vals, True)
        lo = az.quintile_scores(vals, False)
        self.assertEqual(hi["k0"], 1)
        self.assertEqual(hi["k99"], 5)
        self.assertEqual(lo["k0"], 5)
        self.assertEqual(lo["k99"], 1)
        ties = az.quintile_scores({"a": 1, "b": 1, "c": 1, "d": 1, "e": 9}, True)
        self.assertEqual(ties["a"], ties["d"])
        self.assertEqual(ties["e"], 5)

    def test_formatting(self):
        self.assertEqual(az.brl(12345.678), "R$ 12.345,68")
        self.assertEqual(az.pct(0.1234), "12,3%")
        self.assertEqual(az.num(1234567), "1.234.567")
        self.assertEqual(az.brl(None), "n/d")


if __name__ == "__main__":
    unittest.main(verbosity=2)
