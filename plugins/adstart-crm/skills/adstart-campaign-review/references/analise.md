# Análise: fórmulas, limiares, atribuição, A/B, benchmark e template

## Sumário

1. Métricas e fórmulas
2. Limiares e alertas (com a fonte de cada um)
3. Receita atribuída
4. Testes A/B
5. Código de análise (Python, só biblioteca padrão)
6. Template de `review-<slug>-<periodo>.md`

## 1. Métricas e fórmulas

| Métrica | Fórmula (linha `campaign` do CSV) | Leitura |
|---|---|---|
| Entrega | `delivered_messages ÷ sent_messages` | saúde da lista e do domínio |
| Abertura | `opened_messages ÷ delivered_messages` | assunto, remetente, horário; inflada pelo Apple Mail Privacy (abre tudo em alguns clientes) |
| Clique | `clicked_messages ÷ delivered_messages` | oferta e CTA; a métrica de engajamento mais confiável |
| CTOR | `clicked_messages ÷ opened_messages` | qualidade do conteúdo para quem abriu |
| Bounce, reclamação, descadastro | `*_messages ÷ sent_messages` | reputação; ver limiares |
| Pedidos e receita atribuídos | seção 3 | resultado de negócio |
| Receita por mil entregues (RPM) | `receita atribuída ÷ delivered × 1000` | compara campanhas de tamanhos diferentes |

As taxas prontas do CSV usam o mesmo denominador? Não está documentado; recalcule a partir dos contadores e use os seus números no review (diga que recalculou). Com `sent_messages` < 100, apresente contagens, não taxas: 1 clique em 2 envios não é "50% de clique".

## 2. Limiares e alertas

Fonte: regras públicas de reputação dos provedores (Gmail/Yahoo exigem reclamação < 0,3% e recomendam < 0,1%; Amazon SES coloca a conta em revisão com bounce ≥ 5% e reclamação ≥ 0,1%, e alerta a partir de 2% e 0,05%) e prática de mercado para e-commerce brasileiro. Não é benchmark da Adstart: o `benchmark_snapshots` não tem métricas de email.

| Métrica | Alerta (vermelho) | Atenção (amarelo) | Bom para e-commerce em base própria |
|---|---|---|---|
| Entrega | < 97% | 97 a 98,5% | ≥ 98,5% |
| Bounce | > 2% | 1 a 2% | < 1% |
| Reclamação | > 0,1% | 0,05 a 0,1% | < 0,05% |
| Descadastro por envio | > 0,5% | 0,2 a 0,5% | < 0,2% |
| Abertura (promocional) | < 10% | 10 a 18% | 18 a 30% |
| Abertura (automação: boas-vindas, carrinho, pós-compra) | < 25% | 25 a 40% | > 40% |
| Clique (promocional) | < 0,8% | 0,8 a 1,5% | 1,5 a 3% |
| Clique (automação) | < 2% | 2 a 4% | > 4% |
| CTOR | < 5% | 5 a 10% | > 10% |

Ação por alerta: bounce ou reclamação acima do vermelho → recomendar **pausar** e limpar a audiência (hard bounces fora, inativos há > 180 dias em sunset) antes de voltar; entrega baixa → verificar domínio/autenticação e concentração de bounce por `email_domain`; descadastro alto → frequência ou promessa quebrada (compare com o brief); abertura baixa com entrega ok → assunto/remetente/horário, teste A/B; clique baixo com abertura ok → oferta, CTA, peça (`adstart-email-template`).

## 3. Receita atribuída

Regra padrão (o brief pode mudar; escreva a regra usada no review):

1. Universo: eventos `email-clicked` da campanha no período, com `customer_email` preenchido (abertura **não** conta: o pixel de abertura é disparado por proxies de privacidade).
2. Pedidos: `ecommerce_orders` com `status` na família aprovada e `user_email` preenchido; normalize os dois emails (minúsculas, sem espaços).
3. Atribuição: pedido cujo `order_time` está em `[clique, clique + 7 dias]`. Se houver cliques em mais de uma campanha, o **último clique antes do pedido** leva. Cada pedido conta uma vez.
4. Receita = soma de `order_total_value` (inclui frete; diga). Pedidos = contagem; ticket = média.
5. Sensibilidade: calcule também com 3 e 14 dias. Se a receita de 14 dias for mais que o dobro da de 7, parte dela é compra que aconteceria de qualquer jeito (clientes recorrentes); diga isso.
6. Diga o que ficou fora: pedidos sem `user_email`, cliques sem `customer_email`, pedidos de marketplace (`marketplace_name`), WhatsApp (sem clique rastreável no CSV).
7. Incrementalidade não é medida: sem grupo de controle, receita atribuída é teto, não lucro. Escreva isso na premissa.

## 4. Testes A/B

Variantes = templates distintos (`email_message_template_id` nos eventos) ligados ao nó com `abTestVariantsCount` no grafo. Sem nó A/B, duas campanhas "A" e "B" enviadas à mesma audiência no mesmo dia também servem, com a ressalva.

Métrica de decisão: a do brief (`ab_metric`); padrão clique por entregue; se o objetivo for receita, pedidos atribuídos por entregue.

Teste z de duas proporções: `p = (x1 + x2) / (n1 + n2)`, `z = (p1 − p2) / sqrt(p · (1 − p) · (1/n1 + 1/n2))`, p-valor bicaudal = `2 · (1 − Φ(|z|))`. Vencedor só com **p < 0,05 e** cada variante com a amostra mínima abaixo (para detectar uma diferença relativa de 20% com 80% de poder):

| Taxa base da métrica | Mínimo por variante |
|---|---|
| 1% (clique promocional) | ~ 39.000 |
| 3% (clique automação) | ~ 12.500 |
| 10% (abertura baixa) | ~ 3.500 |
| 20% (abertura) | ~ 1.600 |
| 40% (abertura automação) | ~ 600 |

Abaixo do mínimo: "sem diferença detectável; continue até N por variante" e, se o teste é de jornada contínua, estime em quantos dias chega lá pelo envio diário. Nunca declare vencedor por "A teve 12 cliques e B teve 9".

## 5. Código de análise

Salve como `analyze_review.py` na pasta do review e rode `python3 -I analyze_review.py .`. Lê os CSVs e `campaigns.json`/`metas.json` da seção 4 de `extracao-mcp.md` e imprime JSON com funil, alertas, atribuição (3/7/14 dias) e A/B.

```python
import csv, json, math, re, sys, urllib.parse
from collections import defaultdict
from datetime import datetime, timedelta
d = sys.argv[1]
N = lambda v: None if v in ("\\N", "", None) else v
F = lambda v: float(v) if N(v) is not None else 0.0
rows = lambda f: list(csv.DictReader(open(f"{d}/{f}", encoding="utf-8")))
ts = lambda s: datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S")
camps = {c["id"]: c for c in json.load(open(f"{d}/campaigns.json"))["campaigns"]}
metas = json.load(open(f"{d}/metas.json")) if __import__("os").path.exists(f"{d}/metas.json") else {}
LIM = {"delivery_rate": (0.97, "<"), "bounce_rate": (0.02, ">"), "complaint_rate": (0.001, ">"), "unsubscribe_rate": (0.005, ">")}
out = {"campaigns": {}, "alerts": [], "attribution": {}, "ab": {}}
for r in rows("metrics_campaign.csv"):
    cid = r["message_campaign_id"]; s, dl, op, ck = (F(r[k]) for k in ("sent_messages", "delivered_messages", "opened_messages", "clicked_messages"))
    m = {"name": camps.get(cid, {}).get("name", f"(sem nome: {cid})"), "sent": s, "delivered": dl, "opened": op, "clicked": ck,
         "delivery_rate": dl / s if s else None, "open_rate": op / dl if dl else None, "click_rate": ck / dl if dl else None, "ctor": ck / op if op else None,
         "bounce_rate": F(r["bounced_messages"]) / s if s else None, "complaint_rate": F(r["complained_messages"]) / s if s else None, "unsubscribe_rate": F(r["unsubscribed_messages"]) / s if s else None,
         "meta": metas.get(cid), "small_sample": s < 100}
    for k, (lim, op_) in LIM.items():
        v = m[k]
        if v is not None and s >= 100 and ((op_ == ">" and v > lim) or (op_ == "<" and v < lim)): out["alerts"].append({"campaign": m["name"], "metric": k, "value": round(v, 4), "limit": lim})
    out["campaigns"][cid] = m
ev = rows("events.csv"); orders = rows("orders.csv")
clicks = [(e["message_campaign_id"], e["customer_email"].strip().lower(), ts(e["full_timestamp"]), e["email_message_template_id"]) for e in ev if e["type"] == "email-clicked" and N(e["customer_email"]) and N(e["message_campaign_id"])]
byemail = defaultdict(list)
for cid, em, t, tpl in clicks: byemail[em].append((t, cid))
for win in (3, 7, 14):
    agg = defaultdict(lambda: {"orders": 0, "revenue": 0.0}); skipped = 0
    for o in orders:
        em = (N(o["user_email"]) or "").strip().lower()
        if not em: skipped += 1; continue
        ot = ts(o["order_time"]); prev = [(t, cid) for t, cid in byemail.get(em, []) if t <= ot <= t + timedelta(days=win)]
        if prev: cid = max(prev)[1]; agg[cid]["orders"] += 1; agg[cid]["revenue"] += F(o["order_total_value"])
    out["attribution"][f"{win}d"] = {"by_campaign": {camps.get(c, {}).get("name", c): v for c, v in agg.items()}, "orders_without_email": skipped}
# A/B: variantes por template dentro da mesma campanha (entregues e cliques por template)
deliv = defaultdict(lambda: defaultdict(int)); clk = defaultdict(lambda: defaultdict(int))
for e in ev:
    cid, tpl = e["message_campaign_id"], e["email_message_template_id"]
    if not N(cid) or not N(tpl): continue
    if e["type"] == "email-delivered": deliv[cid][tpl] += 1
    if e["type"] == "email-clicked": clk[cid][tpl] += 1
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
for cid, tpls in deliv.items():
    if len(tpls) < 2: continue
    (a, n1), (b, n2) = sorted(tpls.items(), key=lambda kv: -kv[1])[:2]; x1, x2 = clk[cid][a], clk[cid][b]
    p1, p2, p = x1 / n1, x2 / n2, (x1 + x2) / (n1 + n2); se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) if 0 < p < 1 else 0
    z = (p1 - p2) / se if se else 0; pv = 2 * (1 - Phi(abs(z)))
    base = max(p, 0.001); nmin = math.ceil(2 * ((1.96 + 0.84) ** 2) * base * (1 - base) / ((0.2 * base) ** 2))
    out["ab"][camps.get(cid, {}).get("name", cid)] = {"A": {"template": a, "delivered": n1, "clicks": x1, "rate": round(p1, 4)}, "B": {"template": b, "delivered": n2, "clicks": x2, "rate": round(p2, 4)}, "z": round(z, 2), "p_value": round(pv, 4), "min_per_variant": nmin, "winner": (a if p1 > p2 else b) if pv < 0.05 and min(n1, n2) >= nmin else None}
links = defaultdict(int)
for e in ev:
    if e["type"] == "email-clicked" and N(e["click_link"]):
        u = e["click_link"]
        if "/L0/" in u: u = u.split("/L0/", 1)[1]                      # wrapper awstrack.me/L0/<url>/1/<id>/<hash>
        u = re.sub(r"/1/[0-9a-f]{16}-[0-9a-f-]{36}-\d+/.*$", "", u)     # sufixo de rastreio (com ou sem /L0/)
        links[urllib.parse.unquote(u).split("?")[0]] += 1
out["clicks_by_link"] = sorted(links.items(), key=lambda kv: -kv[1])[:20]
bounces = defaultdict(int)
for e in ev:
    if e["type"] == "email-bounced": bounces[f'{N(e["bounce_type"]) or "?"}/{N(e["bounce_sub_type"]) or "?"} @ {N(e["email_domain"]) or "?"}'] += 1
out["bounces"] = sorted(bounces.items(), key=lambda kv: -kv[1])[:20]
wa = defaultdict(int)
for e in ev:
    if e["type"].startswith("whatsapp-"): wa[e["type"]] += 1
out["whatsapp_events_uncampaigned"] = dict(wa)
print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
```

Confira à mão os três números que mais pesam (entregues totais, cliques totais, receita atribuída de 7 dias) contra os CSVs antes de escrever.

## 6. Template do review

```markdown
# Review de campanhas: <Loja> | <período dd/mm a dd/mm/aaaa>

Gerado em <dd/mm/aaaa> por adstart-campaign-review · business `<id>` · campanhas listadas em <hh:mm UTC> (<n> ativas, <n> pausadas) · janela de atribuição <7> dias · metas de <brief/estratégia/limiares padrão>

## 1. Resumo executivo
3 decisões: o que parar hoje, o que ajustar esta semana, o que escalar. Receita atribuída total (R$, pedidos) com a premissa em itálico.

## 2. Desempenho por campanha
| Campanha | Enviados | Entrega | Abertura | Clique | CTOR | Bounce | Recl. | Desc. | Pedidos (7d) | Receita (7d) | Meta | Status |
(valores em %; contagens quando enviados < 100; meta do brief ou limiar; status = ok / atenção / alerta)

## 3. Alertas
Lista com métrica, valor, limiar, causa provável (bounce por domínio, dia do pico) e ação + skill.

## 4. Receita atribuída
Regra usada; tabela por campanha com 3/7/14 dias; o que ficou fora; nota de incrementalidade.

## 5. Testes A/B
Por teste: variantes (template, nome), métrica, taxas, z, p-valor, amostra mínima, decisão (vencedor / continuar até N / encerrar sem vencedor).

## 6. Cliques por link e tendência
Top links; links sem clique; curva por dia (fadiga, pico).

## 7. WhatsApp e outros canais
Entregues/lidos contados dos eventos; limitações.

## 8. Benchmark
Ticket médio e conversão de sessão da loja (dossiê) vs p50/p75/p90 do setor; nota de que não há benchmark de email.

## 9. Manter, ajustar, parar
| Campanha | Decisão | Por quê (número) | Próximo passo | Skill |

## 10. Aprendizados a gravar
- Dossiê seção 9: novas linhas de base (abertura, clique, bounce por campanha).
- Estratégia: metas revisadas, canal/horário que funcionou.
- Brief da campanha: variante vencedora, próximo teste.
- Atendimento: cupom/promessa que gerou dúvida → adstart-knowledge-base-curator.

## 11. Fontes e premissas
requestIds, hora da listagem, período, janela, campanhas sem nome, pedidos sem email, recalcular taxas.
```
