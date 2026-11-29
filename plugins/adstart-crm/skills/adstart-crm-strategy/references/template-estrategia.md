# Template de `estrategia-<slug>.md`

Use este template sem pular seção. Seção sem dado recebe "Não disponível: <motivo>", como no dossiê, porque a ausência também orienta (sem C observado, as janelas de 2ª compra são premissa). Todo número cita a origem: `(dossiê §4)`, `(informado pelo usuário)` ou `(premissa do plugin)`. Formato brasileiro: `R$ 12.345,67`, `12,3%`, `dd/mm/aaaa`.

```markdown
# Estratégia de CRM: <Nome da loja> | <período: T1 2027 | 2027>

Gerada em <dd/mm/aaaa> por adstart-crm-strategy · a partir de `dossie-<slug>.md` de <dd/mm/aaaa> · modo <operação | prontidão> · status: **aguardando aprovação** (seção 10)

## 1. Diagnóstico: onde está o dinheiro

5 a 8 linhas: % da receita de recompra (dossiê §3), segmento que concentra receita e o que concentra gente (§4), alto valor em risco (§4), maior vazamento do funil (§9), objeção dominante (§10), entregabilidade (§9) e o que isso muda na ordem.

## 2. Objetivos do período

| # | Objetivo | KPI | Baseline (origem) | Meta | Prazo | Como chegamos ao número |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

3 a 5 linhas. "Como chegamos" cita a oportunidade da §11 ou o histórico do usuário.

## 3. Segmentos prioritários

| Ordem | Segmento | Clientes (§4) | Receita (§4) | Nota (impacto × esforço × dados) | Por quê, em uma frase |
|---|---|---|---|---|---|

Quem fica de fora neste período e por quê.

## 4. Jornadas always-on

Para cada jornada escolhida (tabela ou bloco):
- Nome · segmento · status (ativar no mês X | bloqueada por <dado> | já existe na conta, ajustar)
- Gatilho · condição de entrada
- Etapas: E1 <quando> <canal> <mensagem>; E2 ...; condição de saída; cooldown
- Oferta permitida por segmento (teto, de `shared/politica-de-oferta.md` ou de `ofertas-<slug>.md`)
- Dependência de dado e o que destrava
- KPI e meta (premissa ao lado)

### Ordem de ativação

| Mês | Jornadas a ligar | Pré-requisito | Dono |
|---|---|---|---|

No máximo 3 por mês.

## 5. Campanhas de calendário (esqueleto)

| Data | Peso | Por que entra (índice sazonal §7 / ★★★ / não explorada) | Segmentos-alvo | Ângulo | Oferta permitida | Herói candidato (§6, conferido com §8) |
|---|---|---|---|---|---|---|

Detalhe (T-menos, audiências, briefs) em `calendario-<slug>.md`.

## 6. Mix de canal por etapa

Regra geral da loja (email base; WhatsApp alta intenção e alto valor, 1 promocional/semana; SMS última chamada; push reforço se houver app) e as exceções desta loja com o motivo (ex.: 91% da base só tem telefone → WhatsApp é E1 nas boas-vindas).

| Jornada/campanha | E1 | E2 | E3 | E4 | Observação |
|---|---|---|---|---|---|

## 7. Frequência e supressão

- Orçamento por pessoa: <n> toques promocionais/semana contando jornadas e campanhas (premissa do plugin); Campeões 1/semana.
- Prioridade em conflito: carrinho > 2ª compra/reposição > reativação > campanha de calendário > newsletter.
- Supressões obrigatórias + as da loja.
- Sunset: <regra>.

## 8. KPIs e metas por segmento

| Segmento | Clientes (§4) | KPI principal | Baseline | Meta no período | Premissa |
|---|---|---|---|---|---|

KPIs de saúde: bounce < 2%, reclamação < 0,1%, descadastro, % da base com email, % com opt-in de WhatsApp.

## 8b. Dados a coletar e o que destravam (CDP)

| Campo (objeto.campo) | Existe? (preenchimento %) | Como coletar (formulário, momento) | Meta em 90 dias | O que liga quando a meta chega | Skill |
|---|---|---|---|---|---|
| `pet.porte` | não | pós-compra de ração, 4 perguntas | 50% dos tutores ativos | reposição por consumo | adstart-cdp-model → audience-builder → journey-builder |

Fonte: seção 13 do dossiê e `shared/cdp-por-vertical.md`. Jornadas que dependem de campo da CDP entram na seção 4 com status "bloqueada por dado: <campo>" e a meta de coleta como destrava. Sem lacuna relevante, escreva "a CDP já cobre o que o período precisa" ou "Não disponível: vertical sem playbook; método em cdp-por-vertical.md".

## 9. Premissas

Lista numerada: C e sua origem, conversões usadas, canais assumidos, margem (ausente → tetos padrão), período do dossiê, o que foi ignorado e por quê.

## 10. Aprovações pendentes

| Item | Decisão proposta | Quem aprova | Bloqueia o quê |
|---|---|---|---|

Nada da camada produzir começa antes desta tabela estar aprovada.

## 11. Próximos passos

1. `adstart-offer-policy` → `ofertas-<slug>.md` (antes de qualquer peça com desconto).
2. `adstart-campaign-calendar` → `calendario-<slug>.md` e briefs.
3. Após aprovação: `adstart-audience-builder` → peças → `adstart-journey-builder`.
4. Review em <data> com `adstart-campaign-review`.
```
