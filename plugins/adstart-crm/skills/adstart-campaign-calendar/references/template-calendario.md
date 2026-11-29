# Template de `calendario-<slug>.md` e mapa do brief

## Calendário

```markdown
# Calendário de campanhas: <Nome da loja> | <período>

Gerado em <dd/mm/aaaa> por adstart-campaign-calendar · a partir de `dossie-<slug>.md` (<data>), `estrategia-<slug>.md` (<data> | ausente) e `ofertas-<slug>.md` (<data> | ausente: tetos padrão do plugin) · vertical: <categoria principal, origem> · status: **aguardando aprovação**

## 1. Datas selecionadas e origem

| Data | Campanha | Peso | Origem (índice sazonal §7 / ★★★ genérica / ★★ da vertical / não explorada: teste) | Segmentos | Oferta permitida | Observação |
|---|---|---|---|---|---|---|

Datas descartadas e por quê (colisão de 7 dias, índice < 0,8, sem catálogo).

## 2. Tabela mensal

### <Mês/ano>

| Data | Hora | Campanha | Fase | Audiência (nome padrão `<Segmento> \| <campanha> \| <mmm/aa>`) | Tamanho (origem) | Canal | Oferta | Heróis (ids) | Supressões extras |
|---|---|---|---|---|---|---|---|---|---|

Uma linha por envio, em ordem cronológica. Repita por mês. Em calendário anual, meses 4 a 12 só com a tabela da seção 1.

## 3. Fichas das campanhas

### <Campanha> | <data> | <peso>

- Por que entra: <índice sazonal ou motivo>
- Objetivo e métrica: <ex.: receita atribuída R$ X; receita por email enviado ≥ média 90 d>
- Preparação (T-45/T-21/T-7): oferta aprovada por <nome | pendente>; heróis conferidos com §8 em <data>; cupons: <códigos | a criar na loja>; preço de referência congelado a partir de <data>
- Fases: tabela T · data · fase · audiência · canal · oferta · herói (como em `fases-e-tminus.md`)
- Supressões: obrigatórias + <específicas>
- Cutoff de entrega: <por região | n/a>
- Brief: `brief-<slug>-<campanha>.md`

## 4. Datas que a loja não explora

| Data | Peso genérico | Por que pode ser da loja (vertical, catálogo) | Teste proposto (peso rebaixado, audiência Campeão + Fiel, oferta de valor) | Métrica de decisão |
|---|---|---|---|---|

## 5. Ajustes de frequência

| Semana | Segmento | Jornadas | Campanhas | Total antes | O que foi feito | Total depois |
|---|---|---|---|---|---|---|

## 6. Premissas

Toques/semana usados; C e timings das jornadas assumidos; tetos de oferta (política da loja ou padrão); tamanhos de audiência (dossiê de <data> ou preview de <data>); cutoffs; o que foi assumido sobre app e opt-in de WhatsApp.

## 7. Aprovações pendentes e próximos passos

| Item | Decisão proposta | Quem aprova | Bloqueia |
|---|---|---|---|

Próximos: `adstart-offer-policy` (se ausente) → `adstart-audience-builder` → skills de peça a partir dos briefs → `adstart-journey-builder`.
```

## Mapa de preenchimento do brief

Cada campanha gera `brief-<slug>-<campanha>.md` no template de `../../../shared/message-brief.md`. Nome da campanha no arquivo em minúsculas com hífens (`brief-casa-verde-black-friday-2026.md`). O que esta skill preenche e de onde:

| Seção do brief | Preenchimento | Origem |
|---|---|---|
| Título | `<Loja> \| <Campanha> \| <data ou gatilho>` | calendário |
| Objetivo | resultado + métrica + prazo | ficha da campanha; estratégia §2 quando existir |
| Segmento e audiência | segmento(s), nome padrão da audiência, tamanho com origem (dossiê §4 de <data> ou `preview_audience_customers` de <data>), id "a criar" | dossiê; preview opcional |
| Supressões | obrigatórias + específicas da campanha | `politica-de-oferta.md` + ficha |
| Oferta | o que, teto do segmento, "aprovado por: pendente" até aprovação, prazo, regras (mínimo, exclusões, não cumulativo), preço de referência | `ofertas-<slug>.md` ou tetos padrão (dizer qual) |
| Mensagem central | promessa e motivo (o que a data e a loja permitem dizer), prova (dossiê §10 promessas, §6 best-sellers), objeção (§10), heróis com ids (§6 cruzado com §8), CTA e destino (URL da coleção ou da home, a confirmar) | dossiê |
| Mix de canal por etapa | tabela com datas reais e horários; "Peça: a criar" | ficha; estratégia §6 |
| Tom por canal | deixar para a primeira skill de peça, com uma linha do que a data pede ("gratidão, não liquidação" no Dia do Cliente) | calendário genérico, coluna "Ângulo" |
| Rastreamento | `utm_source=<canal>`, `utm_medium=crm`, `utm_campaign=<slug-campanha>`, `utm_content=<fase>`; data do review = D+15 (★★★), D+10 (★★), D+7 (★) | padrão |
| Pendências | aprovação de oferta, códigos de cupom, URL, confirmação de estoque em T-7, opt-in de WhatsApp | ficha |

Uma campanha com várias fases é **um** brief (as fases são as linhas do mix de canal), porque todas dizem a mesma coisa com a mesma oferta. Duas ofertas diferentes para dois segmentos na mesma data continuam um brief, com a oferta por segmento na seção "Oferta"; o `adstart-journey-builder` ramifica por audiência.
