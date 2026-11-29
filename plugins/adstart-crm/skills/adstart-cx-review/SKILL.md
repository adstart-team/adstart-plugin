---
name: adstart-cx-review
description: 'Analisa o atendimento ao cliente de uma loja da Adstart com o olhar de um líder de CX - lê pelo MCP o que existe hoje (bases de conhecimento com nota, sugestões pendentes da IA, promoções ativas, jornadas pós-compra) e, quando o usuário fornece a exportação do helpdesk, da inbox ou do WhatsApp, roda `scripts/analyze_tickets.py` para calcular volume, motivos de contato, tempos de resposta, FCR, CSAT e contenção da IA, aplica o scorecard de QA numa amostra de conversas e entrega `atendimento-{loja}-{período}.md` com melhorias de processo ranqueadas por impacto e itens de base de conhecimento prontos. Use sempre que o usuário perguntar como está o atendimento, se os atendentes ou a IA estão respondendo bem, pedir auditoria, QA, monitoria, motivos de contato, tempo de resposta, CSAT, tickets, Reclame Aqui, "o que melhorar no atendimento", ou trouxer uma exportação de tickets ou conversas, mesmo sem dizer "CX" nem "MCP". Só leitura; criar ou atualizar base é da adstart-knowledge-base-curator.'
---

# Review de atendimento (adstart-cx-review)

Um líder de CX de um e-commerce líder de mercado não lê conversas para "ver se foi legal". Lê para achar o processo quebrado que gerou o contato, o ponto em que o atendente ou a IA perderam o cliente, e a informação que faltava na base. Cada contato é um defeito de processo até prova em contrário: "cadê meu pedido?" é falha de comunicação proativa, "o cupom não funciona" é falha de sincronização entre CRM e atendimento, "a IA repetiu a mesma resposta três vezes" é falha de regra de transbordo. Esta skill coloca esse olhar nas mãos de quem não tem um líder de CX: mede o que pode ser medido, lê uma amostra com um scorecard e devolve melhorias de processo ranqueadas e itens de base de conhecimento prontos.

Camada 4 do plugin `adstart-crm` (aprender): **só leitura**. Nenhuma action do MCP roda aqui. Base nova ou atualizada é da `adstart-knowledge-base-curator` (a pedido explícito do usuário); mudança de jornada é da `adstart-journey-builder`. Esta skill entrega o que elas vão executar, com a evidência ao lado.

## Três modos, porque o MCP ainda não tem conversas

O MCP da Adstart **não expõe conversas, tickets, CSAT nem atendentes** (verificado em 22 out 2026: 66 capabilities, nenhuma de inbox; `hasOpenTicket` existe só como decisão de campanha, `chatTagId` só como nó de tag, e o catálogo de audiências não tem filtro de ticket). A skill trabalha em três modos e diz no relatório qual usou.

| Modo | Quando | Fontes | O que sai |
|---|---|---|---|
| **A. Prontidão** (só MCP) | sem exportação do usuário | bases de conhecimento (nota, issues, dimensões, campos faltando), sugestões pendentes (= motivos de não resposta da IA), promoções e popups ativos, jornadas pós-compra ligadas, grafos com ou sem `hasOpenTicket`, templates de WhatsApp, tags | diagnóstico de prontidão: onde a IA vai falhar amanhã, lacunas de processo visíveis sem ler conversa, backlog de bases, jornadas a ligar |
| **B. Review completo** (MCP + exportação) | o usuário fornece a exportação do helpdesk, da inbox ou do WhatsApp | tudo do modo A + `scripts/analyze_tickets.py` sobre a exportação + leitura de amostra com scorecard | indicadores, Pareto de motivos, qualidade por atendente e da IA, causas raiz, melhorias ranqueadas, bases propostas |
| **C. Nativo** (futuro) | quando o MCP expuser conversas | o mesmo script sobre o CSV exportado pelo MCP | igual ao B, sem depender de arquivo do usuário (ver "Quando o MCP expuser conversas") |

Sem exportação, não finja o modo B. O modo A já entrega decisões (bases a criar, jornadas a ligar, regras de transbordo a escrever) e diz, em uma linha, o que a exportação acrescentaria.

## Antes de começar

Leia uma vez por sessão (todos os caminhos, aqui e nas referências, são relativos a esta pasta): `../../shared/mcp-fontes.md` (Code Mode, projeção do `return`, quirks das bases) e `../../shared/formato-dossie.md` (seção 10, que esta skill realimenta). Depois, conforme o passo:

- `references/fontes-e-extracao.md`: código do modo A, formatos aceitos e normalização do modo B, contrato do modo C, privacidade.
- `references/taxonomia-motivos.md`: árvore de motivos de contato de e-commerce, evitabilidade, dono da causa raiz, base ligada, SLA de referência.
- `references/indicadores.md`: fórmulas, cortes e limiares de referência.
- `references/scorecard-qa.md`: amostragem, scorecard humano e da IA, erros críticos, como ler uma conversa, devolutiva.
- `references/melhorias-de-processo.md`: causa raiz, playbook sintoma → melhoria, card de melhoria, impacto, plano de 30 dias.
- `references/template-relatorio.md`: o arquivo final e o arquivo de bases propostas.

## Fluxo

### 1. Escopo e fontes

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. Período: padrão últimos 30 dias fechados; para o ritual mensal, o mês anterior inteiro. Datas em UTC com `Z` quando precisar de exportação de pedidos.
3. Pasta de trabalho: `adstart-crm-workspace/<slug>/cx/<periodo>/` (ex.: `2026-10`). Leia o que já existe na pasta atual: `dossie-<slug>.md` (seções 3, 9 e 10), `voz-do-cliente-<slug>.md`, `review-<slug>-*.md`, briefs com cupom vigente, `atendimento-<slug>-*.md` anteriores (para dizer o que mudou), `crm-estado-<slug>.md`.
4. Pergunte **uma vez, sem travar**: exportação do helpdesk ou da inbox (Zendesk, Octadesk, Freshdesk, HubSpot, JivoChat, inbox da Adstart exportada pela interface) ou de conversas de WhatsApp; pesquisa de CSAT ou NPS; lista de atendentes e escala; horário de atendimento; SLA prometido ao cliente; custo mensal da equipe de atendimento (para converter contatos evitados em R$). O que não vier vira premissa declarada ou pendência. Nunca número inventado.

### 2. Extrair do MCP (modo A, sempre)

Uma chamada de `execute` com o código da seção 1 de `references/fontes-e-extracao.md`, projetada (44 bases com texto completo passam de 100 KB). O que cada sinal diz a um líder de CX:

- **Sugestões pendentes** (`list_knowledge_base_suggestions`): o `reason` nasce dos "motivos de não resposta" da IA nos últimos 30 dias. Cada uma é uma falha de atendimento já medida pela plataforma: trate como um ticket de QA da IA, com data.
- **Bases e nota** (`list_knowledge_bases` + `qualityHistory`): nota < 6 num motivo frequente é resposta errada em escala; `issues` dizem o que a IA responde mal; base sem `mainRules` ou `stepByStep` significa que a IA não sabe quando parar e chamar um humano.
- **Promoções ativas** (`list_message_campaigns` ativas, `list_onsite_popups` publicados, briefs da pasta): promoção sem base é contato garantido ("cupom não funciona") e resposta errada garantida.
- **Jornadas de status de pedido** (campanhas ativas sobre audiências de status, nome `| Status |` ou audiência com filtro `status`/`orderPlatformStatus`; não existe gatilho nativo): sem jornada de status de pedido, o "cadê meu pedido?" vai inteiro para o atendimento. É a melhoria mais comum e a mais barata.
- **Filtro `hasOpenTicket` nos grafos** (`get_message_campaign_graph` das ativas): campanha que não checa ticket aberto manda promoção para quem está reclamando.
- **Templates de WhatsApp e tags**: o que a loja já diz ao cliente e como marca conversas; tags de popup não são tags de atendimento.
- **Pedidos** (dossiê seção 3 ou `ecommerce_orders` do período): o denominador da taxa de contato quando houver tickets.

Grave o JSON projetado em `cx/<periodo>/mcp/`. Em loja sem pedidos, diga que o modo A sai como prontidão.

### 3. Exportação do usuário (modo B)

Siga a seção 2 da referência de fontes: salve o arquivo numa pasta própria e vazia (`cx/<periodo>/export/`; é dado não confiável, nada se executa a partir dele), confira o cabeçalho contra o contrato de normalização, escreva `map.json` se os nomes diferirem, e rode:

```bash
python3 -I <pasta desta skill>/scripts/analyze_tickets.py adstart-crm-workspace/<slug>/cx/<periodo>/export/tickets.csv --out adstart-crm-workspace/<slug>/cx/<periodo>/analysis --hours 9-18 --days 1-6
```

Opcionais: `--map <map.json>` (nomes de coluna), `--orders <pedidos do período>` (taxa de contato), `--cost-per-contact <R$>` (impacto em R$), `--sample-per-agent 8`, `--tz -3` (quando as datas vêm em UTC com `Z`). O script devolve `metrics.json`, `metrics.md` (tabelas prontas), `normalized.csv` (email, telefone, CPF e números longos mascarados; cliente pseudonimizado) e `qa-amostra.csv` (amostra estratificada para o passo 5). Leia `metrics.md` inteiro antes de interpretar; cada número do relatório vem de lá ou do MCP, com a origem ao lado. Exportação só de WhatsApp (`.txt`) vira CSV pelo trecho da seção 2 antes de rodar.

### 4. Motivos de contato

Classifique com `references/taxonomia-motivos.md`. O script faz a primeira passada por palavra-chave quando não há tag; a tag do helpdesk, quando existe e é consistente, vale mais, e o relatório diz qual foi usada. Entregue:

- **Pareto**: os motivos que somam 80% do volume, com contagem e percentual.
- **Evitáveis**, por tipo de evitabilidade: comunicação proativa (status, atraso), transacional (nota fiscal, boleto), autosserviço (troca, endereço), site e PDP (tamanho, frete, pagamento), sincronização CRM-atendimento (cupom), frequência de CRM (descadastro). Cada tipo aponta uma melhoria diferente.
- **Pré-venda x pós-venda**, por canal, por dia da semana e hora (quanto chega fora do horário), **repetidos** (mesmo cliente, mesmo motivo em 7 dias: o cliente teve que voltar) e **ruído** (auto-replies, fornecedores), que sai da base de cálculo.

"Outros" nunca lidera. Se liderar, leia 30 itens de "outros" e proponha o motivo que falta, registrando que é extensão desta sessão. No modo A a seção sai como **motivos prováveis**: as sugestões pendentes e as bases que existem (cada base existe porque alguém perguntou), ordenadas por nota mais baixa, indicam o que o cliente pergunta; não há sinal de uso por base no MCP. Diga que é inferência.

### 5. Qualidade: atendentes e IA (scorecard)

Leia a amostra de `qa-amostra.csv` com `references/scorecard-qa.md`. No modo A, "leia" as sugestões pendentes e os `expectedResponseExample` das bases como conversas simuladas: o exemplo é o que a IA vai responder.

- **Humano**: resolução, precisão contra a política da base, processo (dados pedidos antes de responder, motivo registrado), tempo, tom e voz da loja, propriedade do caso até o fim, oportunidade comercial na pré-venda, conformidade (LGPD, CDC, autorização de desconto). Erros críticos zeram a conversa.
- **IA**: entendimento da intenção, resposta ancorada na base (sem inventar), **transbordo certo** (nem cedo demais, nem tarde demais), loops e respostas a mensagens automáticas, tamanho e tom, coleta de dados antes de responder, fechamento com porta aberta para humano.

Por atendente: conversas lidas, nota, dois pontos fortes, um a corrigir com exemplo anonimizado, erro crítico se houver. Nunca ranking público nem nome de cliente: a devolutiva é para o supervisor. Diga que a leitura foi feita por IA com rubrica e recomende calibrar com o supervisor em 10 conversas antes de usar a nota em avaliação de pessoas.

### 6. A IA de atendimento

Com exportação: contenção (resolvidos sem humano ÷ atendidos pela IA), transbordo (quantos, em que motivo, depois de quantas mensagens), não resposta, loops, CSAT da IA x humano, motivos em que a IA perde mais. Sem exportação: sugestões pendentes (motivos de não resposta), bases sem `mainRules` ou `stepByStep` (sem regra de parada), bases internas misturadas às de atendimento (a IA responde com documento de planejamento), conflitos de política entre bases (troca em 7 e em 30 dias), ausência de base de horário, canais e mensagens automáticas. Cruze os dois: cada falha da IA tem uma base a criar ou corrigir, ou uma regra de transbordo a escrever.

### 7. Prontidão da base de conhecimento

Monte o mapa **motivo de contato → base → nota → lacuna** com a taxonomia: motivo frequente sem base, base com nota < 6, promoção sem base, promoção encerrada com base "vigente", bases internas, conflitos, ausência de horário, canal e SLA documentados, ausência de regra de transbordo. É a ponte entre o que o cliente pergunta e o que a IA sabe.

### 8. Causa raiz e melhorias de processo

Para cada motivo do Pareto e cada falha de qualidade: sintoma → causa raiz (5 porquês, confirmados com dado, não com palpite) → melhoria do playbook de `references/melhorias-de-processo.md` → dono → esforço → impacto estimado com premissa → como medir → quem executa (skill do plugin ou time fora do CRM). Ranqueie por impacto ÷ esforço, quick wins primeiro. Impacto em R$ só com custo por contato informado ou com a premissa padrão da referência, escrita ao lado.

### 9. Itens de base de conhecimento

Para cada lacuna do passo 7 e cada falha do passo 6, um item com ação (**criar**, **atualizar**, **encerrar**), base, evidência (motivo e contagem, sugestão, issue) e prioridade. Redija as bases novas e as alterações no formato da curadoria (`../adstart-knowledge-base-curator/references/formato-base.md`: `name`, `purpose`, `content`, `mainRules`, `stepByStep`, `exceptions`, `expectedResponseExample`, `keywords`) em `bases-propostas-<slug>-<periodo>.md`, com dado real da loja ou `<pendente: perguntar>` onde ninguém confirmou. A curadoria só escreve com pedido explícito do usuário; esta skill nunca chama `create_knowledge_base`, `update_knowledge_base` nem `update_knowledge_base_suggestion_status`.

### 10. Escrever e entregar

`atendimento-<slug>-<periodo>.md` pelo template de `references/template-relatorio.md`: resumo executivo com três decisões, fontes e modo, painel de indicadores (modo B) ou "não disponível: sem exportação" (modo A), motivos, qualidade por atendente, IA, prontidão da base, melhorias ranqueadas, itens de base, plano de 30 dias, o que gravar de volta (dossiê seção 10, estratégia, briefs, `crm-estado-<slug>.md`), fontes e premissas. Mostre no chat: as três decisões, o top 5 de motivos, a nota por atendente e da IA, as cinco melhorias com impacto, e as pendências.

## Regras do líder de CX

- **Contato é defeito de processo até prova em contrário.** A pergunta não é "respondemos bem?", e sim "por que o cliente precisou perguntar?". Um atendimento excelente de "cadê meu pedido?" ainda custou um contato que uma mensagem proativa evitava.
- **O cliente não repete.** Ticket reaberto, segundo contato pelo mesmo motivo, cliente que explica tudo de novo depois do transbordo: cada um é falha de processo, não de educação.
- **A IA precisa saber parar.** Transbordar tarde (cliente irritado, pedido explícito de humano, reclamação, caso fora da base) custa mais que transbordar cedo; transbordar cedo demais devolve ao time o volume que a IA deveria segurar. A regra de parada mora em `mainRules` das bases, e esta skill cobra isso.
- **Política antes de empatia.** Tom bom com informação errada é o pior cenário, porque o cliente acredita. No scorecard, precisão contra a base pesa mais que simpatia.
- **Medir o que se quer mudar.** Toda melhoria sai com o indicador que vai provar que funcionou e a data do próximo review.
- **Nada inventado.** Prazo, política, valor e custo vêm do MCP, do site, do arquivo ou do usuário. Limiar de referência é declarado como referência da skill, nunca como dado da loja.
- **Privacidade.** Nenhum nome, email, telefone, CPF, endereço ou número de pedido de cliente entra no relatório; o script mascara e a leitura humana cita anonimizado e curto. Nome de atendente só no relatório interno, para o supervisor.

## Quando parar e perguntar

- Duas fontes divergem sobre uma política (a base diz 30 dias, o atendente prometeu 7): não escolha; registre o conflito e pergunte qual vale.
- A exportação não tem data de primeira resposta nem de resolução: diga que velocidade e tempo de resolução saem como "não disponível", peça a exportação com esses campos e siga com o resto.
- O usuário quer nota por atendente para avaliação de desempenho: entregue, e diga que a leitura por IA precisa de calibração humana e de amostra mínima (na scorecard) antes de virar avaliação.
- Pedido para "já criar as bases" ou "já ligar a jornada": aponte a `adstart-knowledge-base-curator` e a `adstart-journey-builder`; esta skill não executa.

## Limitações verificadas (22 out 2026, em conta de teste)

- Nenhuma capability de conversas, tickets, atendentes ou CSAT entre as 66 do MCP. `hasOpenTicket` existe só como filtro de decisão em nós de campanha; `chatTagId` só como nó de tag; o catálogo de audiências (`customer`, `engagement`, `lifecycle`, `events`) não tem filtro de ticket. "Clientes com ticket aberto" não é contável.
- `list_knowledge_base_suggestions` é o sinal mais próximo de conversa: `reason` cita "motivos de não resposta" dos últimos 30 dias e às vezes a numeração interna desses motivos ("motivos 1-6"), que não é consultável pelo MCP.
- `get_knowledge_base_quality` devolve na raiz (`r.quality || r`). `pendingCount` pode vir 0 com sugestões na listagem: use a listagem.
- `list_customer_tags` pode trazer só tags de popup. `list_whatsapp_templates` devolve a lista em `whatsappMessageTemplates`: confira ali os transacionais aprovados (pedido aprovado, enviado, em transporte, entregue) e os que têm número de pedido ou telefone fixo no corpo. A primeira versão do código lia a chave errada e reportava 0, corrigido em 24 out 2026 depois dos testes. `list_message_campaigns` só é confiável com `statuses` explícitos.
- `usageTokens` de cada base é o custo da avaliação de qualidade (modelo, tokens, preço), não quantas vezes a IA consultou a base: não existe sinal de uso por base.
- Sinais comuns numa conta ainda sem curadoria: bases sem regras principais, nota abaixo de 6, nenhuma regra de transbordo em campo algum e sugestão pendente sobre mensagens automáticas fora de horário (um loop que a plataforma já mede).
- `benchmark_snapshots` não tem métrica de atendimento: todo limiar vem de `references/indicadores.md` e é declarado como referência da skill.
- Testes de 24 out 2026 (3 prompts, com e sem skill): o modo A rodou em todas as execuções; as execuções sem skill usaram ainda `message_campaign_events` (leituras de WhatsApp por hora) como proxy de atividade fora do horário e leram `list_email_templates` (171) à procura de placeholders. Ambos entraram como sinais opcionais em `references/fontes-e-extracao.md`.
- A forma dos nós devolvidos por `get_message_campaign_graph` (campo do tipo do nó) não foi verificada nesta skill; o código do modo A lê `booleanDecisionFilter` e `chatTagId` (verificados pelo journey-builder) e trata o resto como melhor esforço.

## Quando o MCP expuser conversas (modo C)

Quando aparecer uma capability de atendimento (nomes prováveis: `support_conversations`, `tickets`, `chat_messages`, `conversation_metrics`), faça nesta ordem e registre aqui a data e os campos reais: (1) `get_schema` com `detail: "full"`; (2) uma exportação projetada do período para `cx/<periodo>/export/`, no contrato mínimo da seção 3 de `references/fontes-e-extracao.md` (id, canal, abertura, primeira resposta, resolução, atendente ou IA, motivo ou tag, mensagens, CSAT, reaberto, transbordado); (3) o mesmo `scripts/analyze_tickets.py`, ajustando `map.json`; (4) os passos 4 a 10 sem mudança. O que muda é só a origem do CSV; a análise e o scorecard são os mesmos.

## Arquivos

- `references/fontes-e-extracao.md`: código do modo A, formatos e normalização do modo B, contrato do modo C, privacidade.
- `references/taxonomia-motivos.md`: árvore de motivos de contato, evitabilidade, dono, base ligada, SLA de referência.
- `references/indicadores.md`: fórmulas, cortes e limiares de referência.
- `references/scorecard-qa.md`: amostragem, scorecard humano e da IA, erros críticos, leitura de conversa, devolutiva.
- `references/melhorias-de-processo.md`: causa raiz, playbook sintoma → melhoria, card, impacto, plano de 30 dias.
- `references/template-relatorio.md`: `atendimento-<slug>-<periodo>.md` e `bases-propostas-<slug>-<periodo>.md`.
- `scripts/analyze_tickets.py`: indicadores, Pareto, amostra de QA e mascaramento a partir da exportação; `scripts/test_analyze_tickets.py` testa com dados sintéticos.
- `evals/evals.json`: prompts de teste.
