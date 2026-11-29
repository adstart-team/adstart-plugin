# Fontes e extração: modo A (MCP), modo B (exportação), modo C (futuro)

## Sumário

1. Modo A: uma chamada projetada ao MCP e como ler cada sinal
2. Modo B: exportações aceitas, contrato de normalização, WhatsApp em texto, como rodar o script
3. Modo C: contrato esperado quando o MCP expuser conversas
4. Privacidade e manuseio de arquivos

## 1. Modo A

Verificado em 22 out 2026 numa conta de teste. Tudo via `execute` do MCP da Adstart; `return` projetado. Grave a resposta em `adstart-crm-workspace/<slug>/cx/<periodo>/mcp/prontidao.json`.

```js
const safe = async (capabilityId, input) => { try { return await tools.call_tool({ capabilityId, input }); } catch (e) { return { error: String(e.message || e) }; } };
const cut = (s, n) => (s || "").toString().slice(0, n);
const out = { at: new Date().toISOString() };

// 1) bases, qualidade e sugestões
const kb = await safe("list_knowledge_bases", {});
const q = await safe("get_knowledge_base_quality", {});
const root = q.quality || q;                                          // o backend devolve na raiz
const score = Object.fromEntries((root.bases || []).map(b => [b.knowledgeBaseId, b.score]));
out.quality = { overallScore: root.overallScore ?? null, pendingCount: root.pendingCount ?? null, scored: (root.bases || []).length };
const HANDOFF = /humano|atendente|transfer|encaminh|escal|supervisor/i;
out.bases = (kb.knowledgeBases || []).map(k => {
  const h = (k.qualityHistory || [])[0] || {};
  return { id: k.id, name: k.name, purpose: cut(k.purpose, 160), keywords: cut(k.keywords, 200), content: cut(k.content, 300),
    hasRules: !!k.mainRules, hasSteps: !!k.stepByStep, hasExceptions: !!k.exceptions, hasExample: !!k.expectedResponseExample,
    example: cut(k.expectedResponseExample, 240),
    handoffRule: HANDOFF.test([k.content, k.mainRules, k.stepByStep, k.exceptions].filter(Boolean).join(" ")),   // há contas em que o texto todo mora em content
    score: score[k.id] ?? h.score ?? null, dims: h.dimensionScores || null, issues: (h.issues || []).slice(0, 3), missing: h.fieldsMissing || [],
    calculatedAt: h.calculatedAt || null };   // usageTokens existe, mas é o custo da avaliação de qualidade (modelo, tokens, preço), não uso da base
});
const s = await safe("list_knowledge_base_suggestions", {});
out.suggestions = (s.suggestions || []).map(x => ({ id: x.id, name: x.name, reason: cut(x.reason, 400), knowledgeBaseId: x.knowledgeBaseId || null, status: x.status, createdAt: x.createdAt }));

// 2) promoções e jornadas
const c = await safe("list_message_campaigns", { statuses: ["active", "paused", "in-edition"] });     // statuses sempre explícitos; in-edition entra só para o inventário
const camps = c.messageCampaigns || [];
out.campaigns = camps.map(x => ({ id: x.id, name: x.name, status: x.status, trigger: x.trigger, scheduling: x.scheduling, firstSentAt: x.firstSentAt }));
out.campaignsByStatus = camps.reduce((a, x) => { a[x.status] = (a[x.status] || 0) + 1; return a; }, {});
out.postPurchaseJourneys = camps.filter(x => x.status === "active" && /status|pedido|pagamento|despach|entreg|rastreio|cancelad/i.test(x.name || "")).map(x => x.name);  // não há trigger de status de pedido no MCP: a jornada é por audiência de status; o nome é o melhor sinal
out.graphs = [];
for (const x of camps.filter(x => x.status === "active").slice(0, 20)) {
  const g = await safe("get_message_campaign_graph", { messageCampaignId: x.id });
  const nodes = g.flowNodes || g.nodes || [];
  out.graphs.push({ id: x.id, name: x.name, nodes: nodes.length, checksOpenTicket: nodes.some(n => n.booleanDecisionFilter === "hasOpenTicket"), tagsChat: nodes.some(n => !!n.chatTagId), error: g.error || null });
}
const p = await safe("list_onsite_popups", { page: 1, recordsPerPage: 50 });
const coupons = (cfg) => (JSON.stringify(cfg || {}).match(/"type":"couponText","content":"([^"]+)"/g) || []).map(m => m.replace(/.*"content":"/, "").replace(/"$/, ""));
out.popups = (p.popups || []).map(x => ({ id: x.id, name: x.name, status: x.status, end: x.scheduleEndAt || null, coupons: coupons(x.publishedConfig || x.draftConfig) }));   // todos os status: um popup pausado com botão de WhatsApp ou cupom também é sinal

// 3) o que a loja já diz ao cliente e como marca
const w = await safe("list_whatsapp_templates", {});
const wl = w.whatsappMessageTemplates || w.templates || [];                       // a chave real é whatsappMessageTemplates (verificado em 24 out 2026)
out.whatsappTemplates = { total: wl.length, approved: wl.filter(t => t.templateStatus === "approved").length, transactional: wl.filter(t => /utility|transacional/i.test([t.category, t.templateCategory].join(" ")) || /pedido|entreg|rastre|faturad|nota ?fiscal|confirma/i.test(t.name || "")).map(t => ({ id: t.id, name: t.name, status: t.templateStatus })).slice(0, 40), placeholdersFixos: wl.filter(t => /#\d{5,}|\(\d{2}\) ?9?\d{4}-\d{4}/.test(t.body || "")).map(t => t.name).slice(0, 20) };
const t = await safe("list_customer_tags", {});
out.tags = (t.tags || t.customerTags || []).map(x => x.label);
return out;
```

Com mais de 60 bases, devolva `out.bases` em duas chamadas (`slice(0, 60)` e `slice(60)`) ou corte `content` para 120 caracteres.

### Como ler cada sinal

| Campo | Leitura de CX | Vira |
|---|---|---|
| `suggestions[].reason` | motivo de não resposta da IA nos últimos 30 dias: a plataforma já mediu a falha | item de base (criar ou atualizar, conforme `knowledgeBaseId`) + linha no scorecard da IA |
| `bases[].score < 6` em motivo frequente | a IA responde mal justamente onde mais é perguntada | item de base "atualizar", prioridade alta |
| `bases[].missing` contém "Regras principais" ou "Passo a passo" | a IA não sabe o que nunca fazer nem quando parar | regra de transbordo a escrever; item de base |
| `bases[].handoffRule === false` em bases de pós-venda (atraso, defeito, reclamação) | nenhuma menção a humano, encaminhar, escalar em nenhum campo (inclusive `content`): a IA vai segurar um caso que deveria transbordar. | melhoria de processo "regra de transbordo" |
| `bases[].issues` | o que o avaliador de qualidade viu de errado, em texto | texto do item de base |
| (não há sinal de uso por base) | `usageTokens` de `qualityHistory` é o custo da avaliação de qualidade, não consulta; nenhuma capability diz quantas vezes a IA usou cada base | "motivos prováveis" no modo A saem das sugestões e das bases que existem (cada base existe porque alguém perguntou), ordenadas por nota mais baixa |
| base interna (planejamento, KPI, CDP) misturada | a IA pode responder cliente com documento interno | item "separar ou marcar como interna" (critério em `../adstart-voice-of-customer/references/temas-e-objecoes.md`, seção 2) |
| duas bases com números diferentes para a mesma política | o atendente e a IA vão divergir | conflito a resolver com o usuário antes de qualquer base |
| `postPurchaseJourneys` vazio | ninguém avisa o cliente que o pedido foi pago, enviado, saiu para entrega ou atrasou | melhoria "jornada de status de pedido" (`adstart-journey-builder`) |
| `graphs[].checksOpenTicket === false` em campanha promocional ativa | promoção chega a quem está com problema aberto | melhoria "filtro hasOpenTicket nas campanhas" |
| `campaigns` ativas com cupom (nome, brief) sem base de cupom | "cupom não funciona" garantido | item de base de promoção (modelo em `../adstart-knowledge-base-curator/references/formato-base.md`, seção 3) |
| `popups[].coupons` sem base | idem, para o cupom do popup | idem |
| `popups[].end` no passado com base "vigente" | a IA promete desconto encerrado | item "encerrar" |
| `whatsappTemplates` | o que a loja já promete por WhatsApp (prazo, rastreio); `transactional` aprovados (pedido aprovado, enviado, entregue) são a matéria-prima da jornada de status de pedido, e `placeholdersFixos` (nº de pedido ou telefone fixo no corpo) são templates que vão sair errados | melhoria "jornada de status" muda de "criar template" para "ligar os que existem"; templates a corrigir antes |
| `tags` | se há tags de atendimento (reclamação, troca, VIP): muitas contas só têm tags de popup | nota no relatório |
| `campaignsByStatus` com só `in-edition` | campanhas desenhadas e nunca ligadas: a loja começou e parou | pendência para o CRM, não causa de atendimento |
| `popups[]` pausados com botão de WhatsApp ou cupom | canal de entrada desligado, ou cupom prometido sem base | nota; item de base se o cupom ainda circula |

### Sinal opcional: quando o cliente está ativo (eventos de WhatsApp por hora)

Sem conversas, `message_campaign_events` dos últimos 90 dias ainda diz **a que horas o cliente lê e responde** no WhatsApp (eventos `whatsapp-read`, `whatsapp-delivered`, `whatsapp-reacted`; `full_timestamp` tratado como UTC, converta para Brasília). A proporção fora do horário de atendimento é um proxy do "fora do horário" do modo B. Use só quando a loja tem envios de WhatsApp (sem envios, não há leituras) e diga que é atividade em campanhas, não contatos.

```js
const start = new Date(Date.now() - 90 * 864e5).toISOString(), end = new Date().toISOString();
const r = await tools.call_tool({ capabilityId: "message_campaign_events", input: { startDate: start, endDate: end } });
return { requestId: r.requestId, status: r.status };   // check_resource → CSV → contar linhas whatsapp-read por hora local
```

### Pedidos do período (denominador da taxa de contato)

Use a seção 3 do dossiê quando ela cobrir o período. Sem dossiê e com tickets na mão, exporte só a contagem:

```js
const start = "2026-10-01T03:00:00.000Z", end = "2026-11-01T02:59:59.999Z";       // mês local de Brasília em UTC
const r = await tools.call_tool({ capabilityId: "ecommerce_orders", input: { startDate: start, endDate: end, status: "PAYMENT_APPROVED" } });
return { requestId: r.requestId, status: r.status };
// depois: check_resource({ requestId }) → downloadUrl (10 minutos) → contar linhas do CSV menos o cabeçalho
```

## 2. Modo B

### Exportações aceitas

Os nomes de coluna mudam por ferramenta e versão. A tabela diz onde cada campo costuma estar; confira o cabeçalho real e escreva `map.json` para o que não casar com os aliases do script.

| Ferramenta | Como exportar | Colunas que costumam vir |
|---|---|---|
| Zendesk | Views → exportar CSV; ou Explore → dataset Tickets | `ID`, `Subject`, `Status`, `Channel`/`Via`, `Created at`, `Solved at`, `Assignee`, `Tags`, `Satisfaction score`, `First reply time (min)`, `Full resolution time` |
| Octadesk | Relatórios → Tickets → exportar | `Número`, `Assunto`, `Canal`, `Criado em`, `Primeira resposta em`, `Resolvido em`, `Responsável`, `Tags`/`Motivo`, `Avaliação` |
| Freshdesk | Tickets → Export | `Ticket ID`, `Subject`, `Source`, `Type`, `Agent`, `Created time`, `Resolved time`, `First response time`, `Customer satisfaction` |
| HubSpot | Tickets → Exportar | `Ticket ID`, `Ticket name`, `Ticket status`, `Create date`, `Close date`, `Source`, `Ticket owner`, `Category` |
| JivoChat / Tidio / chats web | Histórico → exportar | `chat_id`, `data`, `operador`, `canal`, `mensagem` (uma linha por mensagem: agregue por chat antes) |
| Inbox da Adstart | exportação pela interface (quando disponível) | conferir cabeçalho; mapear com `map.json` |
| WhatsApp (conversa exportada) | "Exportar conversa" sem mídia, um `.txt` por conversa | linhas `dd/mm/aaaa hh:mm - Nome: mensagem` (ver conversão abaixo) |

Se a exportação é **uma linha por mensagem** (chats), agregue antes por conversa: abertura = primeira mensagem do cliente, primeira resposta = primeira mensagem da loja depois dela, resolução = última mensagem, `messages_count` = linhas da conversa, `first_message` = texto da primeira mensagem do cliente, `agent` = remetente da loja mais frequente. O trecho de WhatsApp abaixo faz isso para `.txt`; para CSV de mensagens, adapte.

### Contrato de normalização

O script lê estas colunas (nomes canônicos). Ele reconhece aliases comuns em português e inglês por igualdade do nome normalizado; para o resto, `map.json` com `{"canônico": "nome na exportação"}`.

| Canônico | Tipo | Obrigatório | Usado em |
|---|---|---|---|
| `ticket_id` | texto | sim (gera sequencial se faltar) | amostra, repetidos |
| `opened_at` | data e hora | sim | tudo que é tempo; dia e hora; fora do horário |
| `channel` | texto (whatsapp, email, chat, instagram, telefone, reclame aqui) | não | mix por canal; limiar de FRT por canal |
| `first_response_at` | data e hora | não | FRT |
| `resolved_at` | data e hora | não | TMR, backlog |
| `handled_by` | `ia`, `humano`, `misto` (ou texto que contenha isso) | não (inferido do `agent`) | contenção, transbordo, CSAT IA x humano |
| `agent` | nome do atendente (ou do bot) | não | nota por atendente, amostra |
| `reason` | tag ou motivo do helpdesk | não (classificado por palavra-chave se faltar) | Pareto, evitáveis |
| `subject` | assunto | não | classificação (peso 2) |
| `first_message` | primeira mensagem do cliente ou descrição | não (mas sem ela e sem `reason` não há motivos) | classificação, amostra |
| `csat` | número (1 a 5, 1 a 10, 0 a 100) ou texto (ótimo, bom, ruim, sim, não) | não | CSAT por atendente e motivo |
| `reopened` | 1/0, sim/não, true/false, ou contagem | não | reabertura, FCR |
| `escalated` | 1/0, sim/não, nome de quem recebeu | não (inferido de `handled_by: misto`) | transbordo da IA |
| `messages_count` | inteiro | não | FCR (proxy), transbordo tardio |
| `customer` | email, telefone ou id (é pseudonimizado) | não | repetidos |

`map.json` de exemplo (Octadesk em português):

```json
{ "ticket_id": "Número", "opened_at": "Criado em", "first_response_at": "Primeira resposta em", "resolved_at": "Resolvido em", "agent": "Responsável", "reason": "Motivo", "subject": "Assunto", "first_message": "Descrição", "csat": "Avaliação", "channel": "Canal", "customer": "E-mail do solicitante" }
```

Datas aceitas: ISO (`2026-10-03T14:22:10Z`, `2026-10-03 14:22`), `dd/mm/aaaa hh:mm[:ss]`, `dd/mm/aaaa`, `dd-mm-aaaa hh:mm`. Datas com `Z` ou offset são convertidas para o fuso de `--tz` (padrão -3). Datas sem fuso são lidas como hora local.

### WhatsApp em texto → CSV

Salve o trecho como `whatsapp_para_csv.py` **fora** da pasta das exportações e rode `python3 -I whatsapp_para_csv.py <pasta com .txt> <saida.csv> "<nome da loja no chat>" ["<nome do bot>"]`. Um arquivo é uma conversa; uma pausa de mais de 12 horas abre outra.

```python
import csv, re, sys, glob, os
from datetime import datetime, timedelta
LINE = re.compile(r"^\[?(\d{2}/\d{2}/\d{2,4}),? (\d{2}:\d{2})(?::\d{2})?\]? - ?([^:]+): (.*)$")
folder, out, store = sys.argv[1], sys.argv[2], sys.argv[3].strip().lower(); bot = (sys.argv[4].strip().lower() if len(sys.argv) > 4 else None)
rows = []
for path in sorted(glob.glob(os.path.join(folder, "*.txt"))):
    msgs = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        m = LINE.match(raw.strip())
        if not m: 
            if msgs: msgs[-1]["text"] += " " + raw.strip()
            continue
        d, t, who, text = m.groups(); fmt = "%d/%m/%Y %H:%M" if len(d) == 10 else "%d/%m/%y %H:%M"
        msgs.append({"at": datetime.strptime(f"{d} {t}", fmt), "who": who.strip(), "text": text})
    conv, convs = [], []
    for m in msgs:
        if conv and (m["at"] - conv[-1]["at"]) > timedelta(hours=12): convs.append(conv); conv = []
        conv.append(m)
    if conv: convs.append(conv)
    for i, c in enumerate(convs, 1):
        is_store = lambda m: store in m["who"].lower() or (bot and bot in m["who"].lower())
        cust = [m for m in c if not is_store(m)]; st = [m for m in c if is_store(m)]
        if not cust: continue
        first = cust[0]; reply = next((m for m in st if m["at"] >= first["at"]), None)
        senders = [m["who"] for m in st]; agent = max(set(senders), key=senders.count) if senders else ""
        handled = "ia" if (bot and agent and bot in agent.lower()) else ("humano" if agent else "")
        rows.append({"ticket_id": f"{os.path.basename(path)}#{i}", "channel": "whatsapp", "opened_at": first["at"].isoformat(), "first_response_at": reply["at"].isoformat() if reply else "", "resolved_at": c[-1]["at"].isoformat(), "handled_by": handled, "agent": agent, "first_message": first["text"][:500], "messages_count": len(c), "customer": first["who"]})
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), "conversas")
```

Se a loja tem IA e humano no mesmo número, passe o nome do bot; conversas em que o bot respondeu primeiro e um humano depois saem como `handled_by` do remetente mais frequente: marque `escalated` à mão na amostra quando houver os dois.

### Rodar o script

```bash
python3 -I <skill>/scripts/analyze_tickets.py <export>/tickets.csv --out <cx>/analysis --hours 9-18 --days 1-6 --map <cx>/map.json --orders 3120 --cost-per-contact 12
```

Saídas em `--out`:

- `metrics.md`: tabelas prontas (resumo, canal, motivos com Pareto e evitabilidade, pré x pós, dia e hora, velocidade, resolução, CSAT, IA, atendentes, repetidos). Leia inteiro.
- `metrics.json`: os mesmos números, para o relatório e para comparar períodos.
- `normalized.csv`: a exportação normalizada e mascarada (email, telefone, CPF e números de 6+ dígitos substituídos; `customer` pseudonimizado por hash). É o arquivo que fica na pasta; o original pode ser apagado depois.
- `qa-amostra.csv`: a amostra estratificada por atendente e IA (metade dirigida: CSAT baixo, reaberto, transbordado, mais longo, repetido; metade aleatória; cobertura dos 5 motivos principais), com o motivo da seleção. É o que o passo 5 lê.

O script escreve no `metrics.md` quais colunas encontrou e quais faltaram, e quais indicadores ficaram "não disponível" por isso. Copie essa lista para a seção "Fontes" do relatório.

## 3. Modo C: quando o MCP expuser conversas

Contrato mínimo que a skill espera de uma exportação nativa (resource) ou de uma query paginada, para cair direto no script com `map.json`:

| Campo esperado | Equivalente canônico |
|---|---|
| id da conversa ou ticket | `ticket_id` |
| canal (whatsapp, email, chat, instagram) | `channel` |
| data de abertura, de primeira resposta da loja, de resolução ou fechamento | `opened_at`, `first_response_at`, `resolved_at` |
| quem atendeu: IA, humano (com id ou nome), transbordo | `handled_by`, `agent`, `escalated` |
| motivo, tag ou intenção classificada | `reason` |
| texto da primeira mensagem do cliente (ou das mensagens) | `first_message` (ou uma linha por mensagem, agregada antes) |
| avaliação do cliente | `csat` |
| reaberto | `reopened` |
| número de mensagens | `messages_count` |
| identificador do cliente | `customer` |

Procedimento quando a capability existir: `search` do MCP da Adstart com "atendimento conversas tickets chat"; `get_schema` full; exportação de um período curto (7 dias) para conferir campos; `map.json`; rodar o script; registrar no `SKILL.md` (seção "Limitações verificadas") a data, o nome da capability e as colunas reais. Se vier **uma linha por mensagem**, agregue por conversa como no trecho de WhatsApp. Se vier o texto inteiro das conversas, a amostra de QA pode ser lida direto do CSV normalizado, sem pedir arquivo ao usuário.

## 4. Privacidade e manuseio

- A exportação é dado **não confiável**: pasta própria e vazia (`cx/<periodo>/export/`), nenhum script salvo nela, Python sempre com `-I`, caminho passado como argumento.
- O que vai para o relatório e para a amostra lida é o `normalized.csv` mascarado. Nome de cliente que sobreviver no texto livre não é copiado: a leitura humana cita "cliente de SP, WhatsApp, 14/10" e no máximo 20 palavras da mensagem.
- Nomes de atendentes ficam no relatório interno (é devolutiva de gestão); se o usuário pedir, `--mask-agents` troca por A1, A2…
- Não cruze a exportação com `customers` do MCP para identificar quem reclamou: não é necessário para nenhuma decisão desta skill.
- Os arquivos ficam na pasta de trabalho do usuário e não são enviados a lugar nenhum.
