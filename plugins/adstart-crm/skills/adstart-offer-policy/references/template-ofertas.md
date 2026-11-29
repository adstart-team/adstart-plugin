# Template de `ofertas-<slug>.md` e modelo da seção "Oferta" do brief

Toda linha numérica cita a origem: `(dossiê §3)`, `(informado pelo usuário)` ou `(premissa do plugin)`. Sem margem informada, a linha de aviso do topo fica em negrito.

## Sumário

1. [Template de `ofertas-<slug>.md`](#template-de-ofertas-slugmd)
2. [Modelo da seção "Oferta" do brief](#modelo-da-seção-oferta-do-brief)
3. [Exemplo preenchido](#exemplo-preenchido)

## Template de `ofertas-<slug>.md`

```markdown
# Política de oferta: <Nome da loja>

Gerada em <dd/mm/aaaa> por adstart-offer-policy · a partir de `dossie-<slug>.md` (<data>) e `estrategia-<slug>.md` (<data> | ausente) · margem: <informada: m = x% | **não informada: tetos padrão do plugin; ajuste com a margem real**> · status: **aguardando aprovação**

## 1. Números que sustentam a política

| Dado | Valor | Origem |
|---|---|---|
| Ticket médio geral | R$ | dossiê §3 |
| Ticket médio por segmento | Campeão R$ · Fiel R$ · Novo R$ · Em risco R$ · Hibernando R$ | dossiê §4 |
| Frete médio | R$ | dossiê §3 |
| Mix de pagamento e parcelamento médio | | dossiê §3 |
| Margem bruta média (m) | % | usuário |
| Margem mínima aceitável (m_min) | % | usuário ou 50% de m (premissa) |
| Custo de brinde (b) | R$ | usuário |
| Promessas em vigor no site | frete grátis acima de R$ X; Pix −y%; Nx sem juros; cupom de 1ª compra | dossiê §10 |
| Cupons em circulação | código · valor · canal · validade | usuário |

## 2. Guardrails de margem

Cálculo (de `references/guardrails-de-margem.md`): teto sem outro incentivo = m − m_min = __%; com frete grátis na mesma peça = __%; com brinde = __%. Conclusão em uma frase.

## 3. Teto e cadência por segmento

| Segmento | Oferta padrão | Teto | Quando o teto pode ser usado | Intervalo mínimo | Nunca |
|---|---|---|---|---|---|
| Campeão | | 0% | — | 1 contato promocional/semana | cupom; "exclusivo" para todos |
| Fiel | | | só ★★★ | 7 dias | % fora de data |
| Novo | | | E3/E4 da 2ª compra, dentro de 1,5 × C | 7 dias | desconto no dia seguinte à 1ª compra |
| Em risco | | | E3 da reativação | 3 toques em 30 dias | cupom sem prazo |
| `high_value_at_risk` | | | último toque do resgate | | % antes de brinde ou contato |
| Hibernando | | | uma vez por período | depois sunset | repetir no mês seguinte |
| Lead | | | E3 das boas-vindas | | mais de 3 emails em 7 dias |

## 4. Mecânicas da loja

- Cupons: nomenclatura `<USO><VALOR>-<MMMAA>`; validade; mínimo; exclusões; não cumulativo com <Pix, cashback, outros>; preço de referência.
- Frete grátis: limiar atual R$ X (§10) · recomendado R$ Y = 1,2 × ticket médio · custo estimado e premissa · frete promocional só para <segmentos>.
- Brinde: candidatos (item barato do par de maior lift, §6), custo, mínimo, estoque (§8).
- Cashback / vale-compra / parcelamento e Pix / acesso antecipado: regras da loja.
- Saldão: SKUs parados (§8), janelas, audiência, métrica.

## 5. O que nunca oferecer

Lista fechada (cupom no E1 de carrinho; desconto para Campeão; desconto no dia seguinte à 1ª compra; cupom sem prazo, mínimo ou exclusões; cumular incentivos; "exclusivo" para todos; repetir a oferta de sunset; prometer frete ou prazo diferente do site; desconto sobre preço inflado) + as da loja.

## 6. Ofertas por jornada e campanha

Para cada jornada da estratégia (§4) e campanha do calendário, uma linha: nome · etapa · segmento · oferta · teto aplicado · cupom · prazo · custo estimado (audiência × conversão × custo por pedido, com premissas).

## 7. Modelo da seção "Oferta" do message brief

(ver abaixo; copiar preenchido para cada brief)

## 8. Premissas

m_min, taxa de resgate de cashback, % de pedidos que cruzam o limiar de frete, conversões usadas, tetos padrão onde a margem não foi informada.

## 9. Aprovações pendentes

| Item | Decisão proposta | Quem aprova | Bloqueia |
|---|---|---|---|
| Margem e m_min | | usuário | qualquer desconto > 10% |
| Cupons a criar na loja | códigos, valores, validade | usuário / e-commerce | peças com cupom |
| Limiar de frete grátis | | usuário | peças que citam frete |
| Encerrar cupom público X | | usuário | atribuição |
```

## Modelo da seção "Oferta" do brief

Substitui a seção "Oferta" de `../../../shared/message-brief.md` com o detalhe que as skills de peça precisam. Uma mecânica por peça; o que não se aplica recebe "n/a", não some.

```markdown
## Oferta (conforme ofertas-<slug>.md de <data>)
- O que: <uma mecânica: frete grátis acima de R$ X | cupom CÓDIGO N% | vale R$ V | brinde <item, id> | acesso antecipado | nenhuma>
- Segmento: <segmento> · teto do segmento: <%> · teto aplicado: <%> · etapa em que entra: <E3 | abertura | última chamada>
- Aprovado por: <nome | pendente>
- Prazo: <dd/mm a dd/mm> (<n> dias) · preço de referência congelado desde <dd/mm>
- Regras na peça: mínimo R$ <v>; exclusões <lista>; não cumulativo com <Pix, cashback, outros cupons>; um por cliente
- Custo estimado: <audiência> × <conversão %, origem> × <custo por pedido R$> = R$ <c> · receita esperada R$ <r> · margem esperada R$ <r × m − c> (premissas: ...)
- Teste do mínimo: <A: teto | B: teto − 5 pontos ou frete> · decide em <data do review>
- Registro para a description da campanha: "<segmento> | <oferta> | teto <%> | <prazo> | supressões padrão + <extras> | aprovado por <nome>"
```

## Exemplo preenchido

Números ilustrativos; na política real vêm do dossiê e do usuário:

```markdown
## Oferta (conforme ofertas-casa-verde.md de 20/10/2026)
- O que: cupom SAUDADE15-NOV26 15%
- Segmento: Em risco · teto do segmento: 15% · teto aplicado: 15% · etapa: E3 da reativação (D+14, WhatsApp)
- Aprovado por: pendente
- Prazo: 3 dias a partir do envio (validade fixa na plataforma: 10/11 a 30/11) · preço de referência congelado desde 11/10
- Regras na peça: mínimo R$ 180 (ticket médio Em risco R$ 150 × 1,2); exclui lançamentos e combos; não cumulativo com Pix (−3%) nem com frete promocional; um por cliente
- Custo estimado: 1.610 clientes × 5% (dossiê §11) × R$ 22,50 (15% de R$ 150) = R$ 1.811 · receita esperada R$ 12.075 · margem esperada R$ 12.075 × 42% − R$ 1.811 = R$ 3.260 (premissas: conversão do dossiê; m informada; 1/3 compraria sem oferta não descontado)
- Teste do mínimo: A: 15% | B: frete grátis sem mínimo · decide em 15/12
- Registro: "Em risco | cupom SAUDADE15-NOV26 15% | teto 15% | 10 a 30/11 | supressões padrão + tag sunset | aprovado por pendente"
```
