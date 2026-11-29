#!/usr/bin/env python3
"""Testes do analyze_performance.py com lojas sintéticas (python3 -I scripts/test_analyze_performance.py)."""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ap = load("analyze_performance")
mf = load("make_fixture")

FAILS = []


def check(cond, msg):
    if cond:
        print(f"  ok   {msg}")
    else:
        print(f"  FAIL {msg}")
        FAILS.append(msg)


def run(scenario, yoy=("2025-09-01", "2025-09-30"), no_ads=False):
    d = tempfile.mkdtemp(prefix=f"perf-{scenario}-")
    data = os.path.join(d, "data")
    fixture = mf.generate(data, scenario=scenario, seed=11, yoy=yoy, no_ads=no_ads)["fixture"]
    pa = ap.Period("A", date(2026, 9, 1), date(2026, 9, 30))
    pb = ap.Period("B", date(2026, 8, 1), date(2026, 8, 31))
    py = ap.Period("YoY", date(2025, 9, 1), date(2025, 9, 30)) if yoy else None
    res = ap.analyze(data, pa, pb, py, 0.45, -3, None)
    md = ap.render_md(res)
    json.dumps(res, default=str)  # serializável
    return res, md, d, fixture


def test_helpers():
    print("helpers")
    check(abs(ap.log_mean(100, 100) - 100) < 1e-9, "log_mean(a,a) = a")
    check(abs(ap.log_mean(200, 100) - (100 / ap.math.log(2))) < 1e-9, "log_mean(200,100)")
    check(ap.count_noise(40, 52) is True, "40 vs 52 pedidos é ruído")
    check(ap.count_noise(400, 520) is False, "400 vs 520 pedidos não é ruído")
    p = ap.ztest_two_proportions(50, 1000, 80, 1000)
    check(p is not None and p < 0.05, "z-test detecta 5% vs 8% em n=1000")
    check(ap.rate_noise(5, 50, 8, 50) is True, "taxas com n<100 são ruído")
    check(ap.normalize_method("Cartão de crédito", None) == "cartao" and ap.normalize_method(None, "pix") == "pix" and ap.normalize_method("Boleto bancário", None) == "boleto", "normalização de método")
    rd = ap.retail_dates(2026)
    check(rd.get(date(2026, 11, 27)) == "Black Friday" and rd.get(date(2026, 5, 10)) == "Dia das Mães", "calendário: Black Friday e Dia das Mães 2026")


def test_checkout():
    print("cenário checkout")
    res, md, d, fx = run("checkout")
    ka, kb = res["kpis"]["A"], res["kpis"]["B"]
    check(ka["revenue"] < kb["revenue"] * 0.92, f"receita caiu: A {ka['revenue']:.0f} vs B {kb['revenue']:.0f}")
    top = res["constraints"][0]
    check(("Checkout" in top["lever"] or "Aprovação" in top["lever"]), f"restrição candidata é checkout/pagamento: {top['lever']}")
    fun = res["funnel"]
    check(fun["source"] == "GA4" and fun["A"]["rates"]["checkout_to_purchase"] < fun["B"]["rates"]["checkout_to_purchase"] - 0.04, "funil GA4: checkout→compra caiu")
    pa, pb = res["payments"]["A"]["cartao"], res["payments"]["B"]["cartao"]
    check(pa["approval_rate"] < pb["approval_rate"] - 0.05, f"aprovação de cartão caiu: {pb['approval_rate']:.2f} → {pa['approval_rate']:.2f}")
    br = res["bridge"]
    s = sum(f["contribution"] for f in br["factors"])
    check(abs(s - br["delta"]) < 1.0 and "Sessões" in br["model"], f"ponte fecha: soma {s:.0f} vs delta {br['delta']:.0f} ({br['model']})")
    cp = res["change_points"].get("checkout_to_purchase", {})
    bd = fx["break_day"]
    check("fixture" not in json.load(open(os.path.join(d, "data", "manifest.json"))), "manifest.json gravado não revela o cenário plantado")
    check(cp.get("first_break_day") is not None and abs((date.fromisoformat(cp["first_break_day"]) - date.fromisoformat(bd)).days) <= 2, f"ponto de quebra ≈ {bd}: {cp.get('first_break_day')}")
    check(res["support"] and res["support"]["themes"].get("pagamento", 0) >= 1, "atendimento: tema pagamento aparece")
    check(res["benchmark"]["sector"] == "moda" and any(m["position"] for m in res["benchmark"]["metrics"]), "benchmark lido com posição da loja")
    check("Ranking de restrição" in md and "Ponte de receita" in md, "markdown tem ranking e ponte")
    shutil.rmtree(d)


def test_stockout():
    print("cenário stockout")
    res, md, d, fx = run("stockout")
    inv = res["inventory"]
    check(inv["available"] and inv["top20_stockouts"] and inv["top20_stockouts"][0]["product"].startswith("Vestido midi"), "herói aparece como ruptura do top 20")
    levers = [c["lever"] for c in res["constraints"][:4]]
    check(any(l.startswith("Ruptura") for l in levers), f"ruptura entre as 4 primeiras alavancas: {levers}")
    mv = res["product_movers"]["down"][0]
    check(mv["product"].startswith("Vestido midi"), f"produto que mais caiu é o herói: {mv['product']}")
    bl = res["media"]["blended"]
    check(bl["A"]["spend"] > bl["B"]["spend"] * 1.10 and bl["A"]["mer"] < bl["B"]["mer"], "gasto subiu e MER caiu")
    mg = res["media"]["marginal"]
    check(mg["period"] is not None and mg["period"]["marginal_roas"] < 1.0, f"ROAS marginal entre períodos baixo (verba a mais não trouxe receita): {mg['period']}")
    shutil.rmtree(d)


def test_media():
    print("cenário media")
    res, md, d, fx = run("media")
    top = res["constraints"][0]
    check(top["lever"] == "Sessões de mídia paga", f"restrição candidata é mídia paga: {top['lever']}")
    ch = res["channels"]
    check(ch["A"]["paid"]["sessions"] < ch["B"]["paid"]["sessions"] * 0.75, "sessões pagas caíram > 25%")
    check(abs((ch["A"]["total"]["conversion"] or 0) - (ch["B"]["total"]["conversion"] or 0)) < 0.004, "conversão estável")
    shutil.rmtree(d)


def test_stable():
    print("cenário stable")
    res, md, d, fx = run("stable")
    row = next(r for r in res["scoreboard"] if r["metric"] == "Pedidos aprovados")
    check(row["noise"] is True or abs(row["delta_pct"]) < 0.08, f"variação de pedidos pequena ou dentro do ruído: {row['delta_pct']}")
    rev = res["kpis"]["A"]["revenue"]
    top = res["constraints"][0]["recoverable_revenue"] if res["constraints"] else 0
    check(top < rev * 0.08, f"maior receita recuperável é pequena ({top:.0f} de {rev:.0f})")
    shutil.rmtree(d)


def test_fallback_media():
    print("fallback de mídia pelo GA4 (sem Meta e Google Ads conectados)")
    res, md, d, fx = run("media", no_ads=True)
    srcs = res["media"]["sources"]
    check(srcs.get("google") == "GA4 (fallback)" and srcs.get("meta") == "GA4 (fallback)", f"Google e Meta entram pelo GA4: {srcs}")
    check(res["media"]["platforms"]["google"]["has_cost"] is True and res["media"]["platforms"]["meta"]["has_cost"] is False, "custo do Google via GA4 vinculado; Meta sem custo")
    check("tiktok" in srcs and "pinterest" in srcs, f"TikTok e Pinterest aparecem pelo GA4: {sorted(srcs)}")
    check(res["media"]["spend_complete"] is False and any("incompleto" in n for n in res["notes"]), "aviso de gasto incompleto")
    areas = [f["area"] for f in res["fallbacks"]]
    check(any("Google Ads" in a for a in areas) and any("Meta Ads" in a for a in areas) and any(a == "SEO" for a in areas), f"escada de fontes registra Google, Meta e SEO: {areas}")
    check(all("Conectar" in f["recomendacao"] or "integração" in f["recomendacao"] or "Enviar" in f["recomendacao"] for f in res["fallbacks"]), "toda linha de fallback recomenda a conexão nativa")
    check("fallback pelo GA4" in md and "o que conectar" in md, "markdown mostra plataformas por fallback e a seção do que conectar")
    top = res["constraints"][0]
    check(top["lever"] == "Sessões de mídia paga", f"restrição continua sendo mídia paga: {top['lever']}")
    shutil.rmtree(d)
    res2, md2, d2, _ = run("stable")
    check(res2["media"]["sources"].get("google") == "nativa" and res2["media"]["sources"].get("tiktok") == "GA4 (fallback)", "com Meta/Google nativos, só TikTok/Pinterest entram pelo GA4")
    shutil.rmtree(d2)


def test_bare_and_empty():
    print("cenário bare (só pedidos) e pasta vazia")
    res, md, d, fx = run("bare", yoy=None)
    check("Pedidos × Ticket" in res["bridge"]["model"], f"ponte sem sessões: {res['bridge']['model']}")
    check(res["sources"]["ga4_channels"]["status"] == "ausente" and res["media"] is None and res["channels"] is None, "fontes ausentes marcadas")
    check("Não disponível" in md, "markdown marca indisponíveis")
    shutil.rmtree(d)
    e = tempfile.mkdtemp(prefix="perf-empty-")
    pa = ap.Period("A", date(2026, 9, 1), date(2026, 9, 30))
    pb = ap.Period("B", date(2026, 8, 1), date(2026, 8, 31))
    res = ap.analyze(e, pa, pb, None, 0.4, -3, None)
    md = ap.render_md(res)
    check(res["constraints"] == [] and any("prontidão" in n for n in res["notes"]), "pasta vazia vira relatório de prontidão")
    shutil.rmtree(e)


def test_cli():
    print("linha de comando")
    d = tempfile.mkdtemp(prefix="perf-cli-")
    data = os.path.join(d, "data")
    mf.generate(data, scenario="stable", seed=3)
    rc = ap.main([data, "--margin", "0.5"])
    check(rc == 0 and os.path.exists(os.path.join(d, "performance.json")) and os.path.exists(os.path.join(d, "performance.md")), "CLI lê períodos do manifest e grava saídas na pasta acima de data/")
    shutil.rmtree(d)


if __name__ == "__main__":
    for t in (test_helpers, test_checkout, test_stockout, test_media, test_stable, test_fallback_media, test_bare_and_empty, test_cli):
        try:
            t()
        except Exception as exc:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            FAILS.append(f"{t.__name__}: {exc}")
    print(f"\n{len(FAILS)} falha(s)")
    sys.exit(1 if FAILS else 0)
