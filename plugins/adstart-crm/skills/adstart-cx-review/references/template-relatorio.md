# Template: `atendimento-<slug>-<periodo>.md` e `bases-propostas-<slug>-<periodo>.md`

Regras de escrita (as mesmas do dossiê): cada número com origem ao lado (`metrics.md`, MCP com data, amostra, usuário); seção sem dado não some, fica "Não disponível: <motivo e o que resolve>"; premissas em itálico ao lado da estimativa; português do Brasil, `R$ 12.345,67`, `12,3%`, `dd/mm/aaaa`; 3 a 6 páginas, o detalhe fica em `metrics.md` e `qa-amostra.md`. Nada que identifique cliente.

## `atendimento-<slug>-<periodo>.md`

```markdown
# Review de atendimento: <Nome da loja> · <mês/aaaa ou dd/mm a dd/mm>

Gerado em <dd/mm/aaaa> por adstart-cx-review · business `<id>` · modo <A: prontidão | B: review completo> · fontes: <MCP (dd/mm) + exportação <ferramenta>, N linhas, dd/mm a dd/mm> · review anterior: <arquivo ou "primeiro">

## 1. Resumo executivo

5 a 8 frases: tamanho do atendimento (contatos, por pedido), os 3 motivos que dominam e quanto deles é evitável, como estão humanos e IA (nota, FRT, CSAT ou "sem exportação"), o maior risco (erro crítico, promoção sem base, transbordo tardio) e as **três decisões** para esta semana, cada uma com o número que a justifica. Quem lê só isto sabe o que fazer primeiro.

## 2. Fontes e cobertura

| Fonte | Status | Período / linhas | Limitação |
|---|---|---|---|
| Bases de conhecimento, qualidade, sugestões (MCP) | ok | N bases, S sugestões, dd/mm | nota recalcula em lote |
| Campanhas, grafos, popups (MCP) | ok | N ativas | forma dos nós: melhor esforço |
| Exportação de atendimento (<ferramenta>) | ok / não fornecida | N tickets, dd/mm a dd/mm | colunas ausentes: <lista do metrics.md> |
| CSAT / NPS | ok / não fornecido | n respostas, taxa de resposta | |
| Pedidos do período | dossiê §3 / exportação / não disponível | N | |
| Conversas de atendimento (MCP) | indisponível | — | o MCP não expõe |

## 3. Painel de indicadores

Modo A: "Não disponível: sem exportação de atendimento. Com a exportação (colunas em `references/fontes-e-extracao.md`), esta seção traz taxa de contato, FRT, TMR, FCR, CSAT, contenção da IA."

| Indicador | Valor | Referência da skill (ou meta da loja) | Leitura |
|---|---|---|---|
| Contatos (sem ruído) · taxa de contato | | | |
| Evitáveis · WISMO · pré-venda · fora do horário · repetidos | | | |
| FRT p50 / p90 por canal (útil) | | | |
| TMR p50 / p90 por motivo principal | | | |
| FCR · reabertura · backlog | | | |
| CSAT (n, taxa de resposta) · por atendente · IA x humano | | | |
| Contenção · transbordo tardio · não resposta · loops | | | |
| Nota de QA média · erros críticos · variância | | | |

Comparação com o review anterior quando existir (↑ ↓ e quanto).

## 4. Motivos de contato

Pareto (tabela: código · motivo · contatos · % · acumulado · evitável · tipo de evitabilidade · base ligada · nota da base). Depois: pré x pós-venda, por canal, por dia e hora (fora do horário), repetidos, ruído, derivações (PE2 → TD2). Modo A: "Motivos prováveis" a partir das sugestões pendentes e das bases existentes ordenadas por nota mais baixa, marcado como inferência (não há sinal de uso por base no MCP).

## 5. Qualidade: atendentes

Tabela por atendente: conversas lidas · nota de QA · FRT p50 · TMR p50 · CSAT (n) · reabertura · pontos fortes (2) · a corrigir (1, com exemplo anonimizado) · erro crítico. Depois, causa predominante (pessoa / processo / informação) e o que isso implica. Nota de calibração: "leitura por IA com a rubrica de `scorecard-qa.md`; calibrar com o supervisor em 10 conversas antes de avaliação formal".

## 6. Qualidade: IA de atendimento

Contenção, transbordo (quando e por quê; cedo x tarde), não resposta, loops, CSAT IA x humano, motivos em que a IA perde. Nota I1 a I7 na amostra. Cruzamento com o MCP: sugestões pendentes (cada uma com data e o motivo de não resposta), bases sem regra de parada, internas misturadas, conflitos. Modo A: só o cruzamento com o MCP, com a lista de falhas previsíveis.

## 7. Prontidão da base de conhecimento

Mapa: motivo (código) · contatos (ou "provável") · base que responde · nota · campos faltando · lacuna · ação (ver §9). Depois: promoções ativas e sua base (campanhas, popups, briefs), promoções encerradas com base vigente, bases internas, conflitos de política (pergunta ao usuário), ausência de horário/canais/SLA documentados, ausência de regra de transbordo.

## 8. Melhorias de processo ranqueadas

Tabela: # · melhoria · evidência (número e origem) · causa raiz · dono · executa (skill ou fora do CRM) · esforço · impacto estimado/mês (R$ e contatos) · *premissas* · como medir. Depois, um card completo (formato de `melhorias-de-processo.md` §3) para cada uma do top 5.

## 9. Itens de base de conhecimento

Tabela: # · ação (criar / atualizar / encerrar / separar / aprovar sugestão / rejeitar) · base (nome e id se existir) · evidência · prioridade · pendência (o que falta o usuário confirmar). O texto de cada base está em `bases-propostas-<slug>-<periodo>.md`. Lembrete: a curadoria executa só com pedido explícito.

## 10. Plano de 30 dias

Semana a semana (template em `melhorias-de-processo.md` §6): o que, quem, como pedir (skill), métrica, data do próximo review.

## 11. Para gravar de volta

- Dossiê §10: temas e notas atualizados; promessas confirmadas ou conflitos.
- Estratégia: jornadas a ligar (status de pedido, pagamento pendente), regras de frequência.
- Briefs: regras de cupom a reforçar na peça; id da base de promoção quando criada.
- `crm-estado-<slug>.md`: decisões, pendências, próximo review.
- `adstart-voice-of-customer`: objeções novas que apareceram nas conversas (sem copiar texto de cliente).

## 12. Fontes, premissas e privacidade

Arquivos lidos (com data), colunas ausentes, mapeamento de tags, dicionário estendido, premissas (evitabilidade, adoção, custo por contato, fuso, horário comercial), limiares usados e sua origem ("referência da skill"), o que foi mascarado e onde ficam os arquivos.
```

## `bases-propostas-<slug>-<periodo>.md`

Uma seção por item do §9, no formato que a `adstart-knowledge-base-curator` cola direto (`../adstart-knowledge-base-curator/references/formato-base.md`). Dado não confirmado fica como `<pendente: perguntar ao usuário>`; a curadoria não escreve base com pendência.

```markdown
# Bases propostas: <loja> · <período>

Origem: atendimento-<slug>-<periodo>.md §9. Executa: adstart-knowledge-base-curator, a pedido. Itens com <pendente> precisam do dado antes de criar.

## 1. <criar | atualizar | encerrar> · <name da base> <(id, se existir)>
Evidência: <motivo e contagem | sugestão <id> de dd/mm | issue da base | promoção <campanha> ativa desde dd/mm>
Prioridade: <alta | média | baixa> · Pendência: <nenhuma | o que falta>

name: <Tema: recorte>
purpose: <quando a IA usa esta base, 1 a 2 frases>
content: |
  <a informação, frases curtas, números e condições, sem sigla interna>
mainRules: |
  <o que a IA nunca faz; o que sempre faz; quando transborda para humano (gatilhos)>
stepByStep: |
  1. ... 2. ... 3. ...
exceptions: |
  <onde a regra não vale; validade; pós-validade>
expectedResponseExample: |
  "<resposta pronta na voz da loja, 3 a 5 frases, com número e próximo passo>"
keywords: <palavras do cliente, com erros comuns, separadas por vírgula>

## 2. ...
```

Para **atualizar**, mostre só os campos que mudam, com "antes" e "depois", e lembre a curadoria de reenviar todos os campos lidos. Para **encerrar** (promoção vencida), a linha a acrescentar em `content` e `exceptions` e o novo `expectedResponseExample`. Para **sugestão pendente**, o id, o `knowledgeBaseId` e o esqueleto preenchido com dado real ou `<pendente>`.
