# Bases de conhecimento pelo MCP: campos e código

Verificado em 16 out 2026 numa conta de teste com `get_schema` full e leituras reais. Tudo via `execute` do MCP da Adstart; projete o `return`.

## Sumário

1. Leitura projetada (bases, qualidade, sugestões)
2. Campos reais de uma base e de uma sugestão
3. Escrita: criar, atualizar, aprovar/rejeitar sugestão
4. Erros e comportamentos conhecidos

## 1. Leitura projetada

```js
const THEMES = [["frete", /frete|entrega|prazo|envio|transportadora|cep/i], ["troca", /troca|devolu|arrependimento|defeito|garantia/i], ["pagamento", /pagamento|parcel|pix|boleto|cart[aã]o|reembolso|estorno/i], ["rastreio", /rastre|atraso|extravio|correios|onde est/i], ["cupom", /cupom|promo|desconto|black|oferta|cashback|frete gr/i], ["tamanho", /tamanho|caimento|medida|numera|veste/i], ["cancelamento", /cancel/i], ["atendimento", /hor[aá]rio|whatsapp|sac|fora de hor/i]];
const theme = (k) => { const s = [k.name, k.purpose, k.keywords].filter(Boolean).join(" "); const t = THEMES.find(([, re]) => re.test(s)); return t ? t[0] : "outro"; };
const r = await tools.call_tool({ capabilityId: "list_knowledge_bases", input: {} });
const q = await tools.call_tool({ capabilityId: "get_knowledge_base_quality", input: {} });
const root = q.quality || q;                                   // backend devolve na raiz
const score = Object.fromEntries((root.bases || []).map(b => [b.knowledgeBaseId, b.score]));
const s = await tools.call_tool({ capabilityId: "list_knowledge_base_suggestions", input: {} });
const bases = (r.knowledgeBases || []).map(k => { const h = (k.qualityHistory || [])[0] || {}; return { id: k.id, name: k.name, theme: theme(k), score: score[k.id] ?? h.score ?? null, dims: h.dimensionScores || null, missing: h.fieldsMissing || [], issues: (h.issues || []).slice(0, 3), purpose: (k.purpose || "").slice(0, 160), keywords: k.keywords || "", content: (k.content || "").slice(0, 300), empty: ["purpose", "mainRules", "stepByStep", "exceptions", "expectedResponseExample", "keywords"].filter(f => !k[f]) }; });
return {
  overallScore: root.overallScore, pendingCount: root.pendingCount, total: bases.length,
  byTheme: bases.reduce((a, b) => { (a[b.theme] = a[b.theme] || []).push(b.id); return a; }, {}),
  bases: bases.sort((a, b) => (a.score ?? 99) - (b.score ?? 99)),
  suggestions: (s.suggestions || []).map(x => ({ id: x.id, name: x.name, status: x.status, knowledgeBaseId: x.knowledgeBaseId || null, reason: (x.reason || "").slice(0, 300), content: (x.content || "").slice(0, 300), createdAt: x.createdAt }))
};
```

Lojas com centenas de bases: devolva `bases` em fatias (`slice(0, 80)`, `slice(80)`) ou corte `content` para 120 caracteres. Para ler uma base inteira (antes de atualizar ou para avaliar):

```js
const g = await tools.call_tool({ capabilityId: "get_knowledge_base", input: { knowledgeBaseId: "..." } });
const k = g.knowledgeBase || g;                                   // veio na raiz no teste
const h = (k.qualityHistory || [])[0] || {};
return { id: k.id, name: k.name, purpose: k.purpose, content: k.content, mainRules: k.mainRules, stepByStep: k.stepByStep, exceptions: k.exceptions, expectedResponseExample: k.expectedResponseExample, keywords: k.keywords, quality: { score: h.score, aiScore: h.aiScore, dims: h.dimensionScores, issues: h.issues, suggestions: h.suggestions, missing: h.fieldsMissing, calculatedAt: h.calculatedAt } };
```

Promoções ativas que precisam de base (leitura):

```js
const c = await tools.call_tool({ capabilityId: "list_message_campaigns", input: { statuses: ["active"] } });
const p = await tools.call_tool({ capabilityId: "list_onsite_popups", input: { page: 1, recordsPerPage: 50 } });
const coupons = (cfg) => JSON.stringify(cfg || {}).match(/"type":"couponText","content":"([^"]+)"/g) || [];
return { campaigns: (c.messageCampaigns || []).map(x => ({ id: x.id, name: x.name, trigger: x.trigger, scheduling: x.scheduling, firstSentAt: x.firstSentAt })), popups: (p.popups || []).filter(x => x.status === "published").map(x => ({ id: x.id, name: x.name, end: x.scheduleEndAt, coupons: coupons(x.publishedConfig) })) };
```

Os cupons dos emails não aparecem na listagem de campanhas (ficam no template); use os briefs da pasta de trabalho ou pergunte.

## 2. Campos reais

**Base** (`list_knowledge_bases[]` e `get_knowledge_base`): `id`, `businessId`, `name`, `content`, `purpose`, `mainRules`, `stepByStep`, `exceptions`, `expectedResponseExample`, `keywords` (string com vírgulas), `qualityHistory[]` com `score` (0 a 10), `aiScore`, `issues[]` (texto), `suggestions[]` (texto), `penalty { rate, pendingImprovement }`, `dimensionScores { clarity, consistency, completeness, actionability, examplesQuality }`, `completenessScore`, `fieldsFilled[]`, `fieldsMissing[]` (nomes em português: "Nome", "Informação extra" = `content`, "Propósito", "Regras principais", "Passo a passo", "Exceções", "Exemplo de resposta esperada", "Palavras-chave"), `usageTokens`, `calculatedAt`.

**Qualidade** (`get_knowledge_base_quality`): `overallScore` (média da conta; 5,3 no teste), `pendingCount`, `bases[] { knowledgeBaseId, name, score, calculatedAt }`. Bases sem nota ainda não aparecem.

**Sugestão** (`list_knowledge_base_suggestions[]`): `id`, `name`, `content` (esqueleto com placeholders entre colchetes), `reason` (por que a IA sugeriu: tema que não soube responder, frequência), `purpose`, `mainRules`, `stepByStep`, `exceptions`, `expectedResponseExample`, `keywords` (vieram `null`), `status` (`pending`; depois `approved`/`rejected`), `businessId`, `knowledgeBaseId` (null = base nova; preenchido = melhoria de base existente), `usageTokens`, `createdAt`.

## 3. Escrita (só com pedido explícito, depois de mostrar o texto ao usuário)

```js
// criar: businessId é obrigatório NO INPUT (schema: "enviado no body por compatibilidade")
const base = { businessId: "<businessId>", name: "Cupom BEMVINDO10: regras e validade", purpose: "...", content: "...", mainRules: "...", stepByStep: "...", exceptions: "...", expectedResponseExample: "...", keywords: "cupom, desconto, bemvindo10, cupom não funciona, primeira compra" };
const dup = (await tools.call_tool({ capabilityId: "list_knowledge_bases", input: {} })).knowledgeBases.filter(k => /bemvindo10/i.test(k.name + " " + k.keywords)).map(k => ({ id: k.id, name: k.name }));
if (dup.length) return { skipped: "já existe base do tema; use update_knowledge_base", dup };
const c = await tools.call_tool({ capabilityId: "create_knowledge_base", input: base });
const g = await tools.call_tool({ capabilityId: "get_knowledge_base", input: { knowledgeBaseId: c.knowledgeBaseId } });
const k = g.knowledgeBase || g;
return { knowledgeBaseId: c.knowledgeBaseId, name: k.name, contentLength: (k.content || "").length, filled: ["purpose", "mainRules", "stepByStep", "exceptions", "expectedResponseExample", "keywords"].filter(f => k[f]) };
```

```js
// atualizar: leia, altere só o necessário, reenvie TODOS os campos (não está documentado se omitido = preservado)
const id = "...";
const g = await tools.call_tool({ capabilityId: "get_knowledge_base", input: { knowledgeBaseId: id } });
const k = g.knowledgeBase || g;
const input = { knowledgeBaseId: id, name: k.name, content: k.content, purpose: k.purpose || "", mainRules: k.mainRules || "", stepByStep: k.stepByStep || "", exceptions: k.exceptions || "", expectedResponseExample: k.expectedResponseExample || "", keywords: k.keywords || "" };
input.exceptions = (input.exceptions ? input.exceptions + "\n" : "") + "Cupom encerrado em 30/11/2026: não aplicar; oferecer as condições vigentes.";
await tools.call_tool({ capabilityId: "update_knowledge_base", input });
const after = (await tools.call_tool({ capabilityId: "get_knowledge_base", input: { knowledgeBaseId: id } }));
const a = after.knowledgeBase || after;
return { id, exceptionsApplied: (a.exceptions || "").includes("encerrado em 30/11/2026"), preserved: ["purpose", "mainRules", "stepByStep", "expectedResponseExample", "keywords"].map(f => [f, !!a[f]]) };
```

```js
// sugestão: criar/atualizar ANTES de approved (approved sozinho só muda o status)
const sug = { id: "...", knowledgeBaseId: null /* ou id */ };
let knowledgeBaseId = sug.knowledgeBaseId;
if (!knowledgeBaseId) {
  const c = await tools.call_tool({ capabilityId: "create_knowledge_base", input: { businessId: "<businessId>", name: "...", content: "...", purpose: "...", mainRules: "...", stepByStep: "...", exceptions: "...", expectedResponseExample: "...", keywords: "..." } });
  knowledgeBaseId = c.knowledgeBaseId;
} else {
  await tools.call_tool({ capabilityId: "update_knowledge_base", input: { knowledgeBaseId, name: "...", content: "...", /* todos os campos, lidos antes */ } });
}
await tools.call_tool({ capabilityId: "update_knowledge_base_suggestion_status", input: { id: sug.id, status: "approved" } });
const s = await tools.call_tool({ capabilityId: "list_knowledge_base_suggestions", input: {} });
return { knowledgeBaseId, stillPending: (s.suggestions || []).some(x => x.id === sug.id) };
// rejeitar: só update_knowledge_base_suggestion_status { id, status: "rejected" }
```

## 4. Erros e comportamentos conhecidos

- `create_knowledge_base` sem `businessId` no input: o schema o marca obrigatório. Use o mesmo `businessId` do `execute`.
- `update_knowledge_base` exige `name` e `content` mesmo para mudar só `keywords`.
- `get_knowledge_base_quality` na raiz (não em `quality`); `get_knowledge_base` idem (sem envelope `knowledgeBase` no teste). Os códigos acima aceitam os dois.
- Nota de qualidade recalcula em lote (todas as `calculatedAt` do teste foram às 02:00 UTC): base nova ou atualizada só muda de nota depois; diga isso.
- Sugestões aprovadas/rejeitadas saem de `list_knowledge_base_suggestions` ("pendentes"); não há como listar o histórico.
- Não há paginação; sem projeção, 44 bases já passam de 100 KB.
- `delete_knowledge_base` existe; esta skill não a usa.
