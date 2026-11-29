# Temas, objeções e arquétipos

## Sumário

1. Código: extrair bases, qualidade e sugestões
2. Atendimento ou interna
3. Dicionário de temas
4. Matriz objeção × arquétipo de campanha
5. Como escrever a seção 10

## 1. Extração

```js
const cut = (s, n) => (s || "").toString().slice(0, n);
const r = await tools.call_tool({ capabilityId: "list_knowledge_bases", input: {} });
const bases = (r.knowledgeBases || []).map(k => {
  const h = Array.isArray(k.qualityHistory) && k.qualityHistory.length ? k.qualityHistory[k.qualityHistory.length - 1] : null;
  return { id: k.id, name: k.name, purpose: cut(k.purpose, 200), keywords: k.keywords, content: cut(k.content, 600), mainRules: cut(k.mainRules, 300), exceptions: cut(k.exceptions, 200), example: cut(k.expectedResponseExample, 200),
    quality: h ? { score: h.score, aiScore: h.aiScore, issues: h.issues, suggestions: h.suggestions, dims: h.dimensionScores, missing: h.fieldsMissing, at: h.calculatedAt } : null };
});
const q = await tools.call_tool({ capabilityId: "get_knowledge_base_quality", input: {} });
const root = q.quality || q;
const s = await tools.call_tool({ capabilityId: "list_knowledge_base_suggestions", input: {} });
const suggestions = (s.suggestions || []).map(x => ({ id: x.id, name: x.name, reason: cut(x.reason, 400), content: cut(x.content, 300), knowledgeBaseId: x.knowledgeBaseId, status: x.status, createdAt: x.createdAt }));
return { total: bases.length, overallScore: root.overallScore, pendingCount: root.pendingCount, bases: bases.slice(0, 40), suggestions };
```

Com mais de 40 bases, repita trocando `slice(0, 40)` por `slice(40, 80)`. Grave os dois JSONs em `adstart-crm-workspace/<slug>/voice/`.

## 2. Atendimento ou interna

Uma base é de **atendimento** quando seu `expectedResponseExample` fala com um cliente ("Você pode trocar em até 30 dias…") ou quando `purpose`/`content` descrevem política, produto, pedido, pagamento, entrega, troca, garantia ou institucional. É **interna** quando fala de KPI, roadmap, contrato de dados, CDP, integração, "proposta do plano", "não indica página publicada", instruções para o agente ("não inferir", "encaminhar para consultoria") sem pergunta de cliente por trás, ou quando o nome tem prefixo de projeto ("Projeto 2026 |", "Plano", "Sprint"). Em dúvida, pergunte "um cliente faria essa pergunta no WhatsApp da loja?". Se não, é interna. Registre a contagem das internas numa nota; elas ainda servem para a `adstart-knowledge-base-curator` (podem confundir a IA), só não são voz do cliente.

Sugestões pendentes são sempre sinal de cliente (nascem de não resposta), mesmo quando o tema parece operacional ("mensagens automáticas de fora de horário" diz que o canal recebe mensagens fora do horário: horário de atendimento é uma promessa a comunicar).

## 3. Dicionário de temas

As palavras-chave são as mesmas de `scripts/analyze_store.py` (skill business-360), para que a contagem desta skill e a do dossiê batam; aqui entra o que fazer com cada tema.

| Tema | Palavras-chave (sem acento, minúsculas) | Pergunta típica | Implica para a peça | Implica para produto/atendimento |
|---|---|---|---|---|
| Escolha do produto (tamanho, medida, compatibilidade) | tamanho, medida, caimento, veste, numeracao, serve, tabela de medidas, compativel, voltagem, bivolt, dimens, capacidade, qual modelo | "qual eu peço?", "serve no meu?" | guia de escolha linkado (medidas, compatibilidade), "troca fácil se não servir", foto em modelo com altura | tabela de medidas no PDP; base com medidas por peça |
| Troca e devolução | troca, devolu, arrependimento | "e se não gostar?" | prazo de troca em dias como promessa, logística reversa simples | política de troca legível em uma página |
| Frete e prazo | frete, prazo de entrega, entrega, envio, correios, transportadora | "quanto é o frete? chega quando?" | barra de benefício com a regra real (frete grátis acima de X), prazo por região quando houver | calculadora de frete visível; base por região |
| Pagamento | pagamento, pix, boleto, cartao, parcel, juros | "parcela em quantas vezes?" | "Nx sem juros" e "5% no Pix" só se verdadeiros | base com todas as formas e limites |
| Rastreio e atraso | rastreio, rastrear, atras, nao chegou, extravi, onde esta | "cadê meu pedido?" | jornada pós-compra com link de rastreio; não é promoção | integração de rastreio; base com prazos de postagem |
| Cancelamento e reembolso | cancel, reembolso, estorno | "como cancelo? quando volta o dinheiro?" | prazo de estorno por meio de pagamento, se documentado | base por meio de pagamento |
| Qualidade, defeito e garantia | defeito, encolh, qualidade, rasgou, quebrou, manch, avaria, nao funciona, parou de funcionar, nao liga, vencid, garantia, assistencia | "é bom mesmo?" | garantia e avaliações reais; evitar superlativo | triagem de defeitos; base de garantia |
| Confiança no site | confiavel, segur, golpe, cnpj, site e confi | "esse site existe?" | CNPJ, endereço, selos, nota em avaliações, tempo de mercado | página institucional; Reclame Aqui respondido |
| Promoção e cupom | cupom, desconto, promocao, oferta, cashback, liquida | "tem cupom?" | regras do cupom claras (prazo, mínimo, exclusões); não prometer cupom que não existe | política de cupom única |
| Atendimento e institucional | horario, contato, whatsapp, loja fisica, endereco, institucional, atendimento | "que horas atende?" | horário e canal no rodapé de toda peça | base institucional completa |
| Informação de produto | composicao, material, cor, disponib, estoque, colecao, modelo | "é de algodão? tem na cor X?" | atributos no bloco de produto; "avise-me" para esgotados | atributos no feed/PDP |
| Outros | (sem casamento) | — | ler à mão as bases "outros" com nota baixa | — |

Conte um tema por base (principal: mais ocorrências, nome pesando 3×) e um secundário se tiver pelo menos metade das ocorrências do principal. Ranking final por frequência de bases de atendimento + sugestões pendentes (que valem 2, porque são perguntas sem resposta).

## 4. Matriz objeção × arquétipo

Para cada arquétipo, a objeção que mais pesa, como a peça responde e que prova sustenta. Use só as linhas cujos temas apareceram nos dados; o resto é hipótese e fica fora.

| Arquétipo | Objeção principal | Como responder na peça | Prova que sustenta |
|---|---|---|---|
| Boas-vindas / Lead | "é confiável?" "vale a pena cadastrar?" | institucional em uma linha (anos, CNPJ, avaliações), best-sellers, promessa de frete/troca | nota e nº de avaliações; prazo de troca |
| Carrinho abandonado | "frete caro" "e se não servir" "esperando cupom" | regra de frete grátis real, troca fácil, urgência honesta (estoque/prazo), nunca cupom automático | promessa de frete; prazo de troca; estoque real |
| Checkout abandonado | "pagamento falhou" "boleto/Pix expirou" | lembrete com link de pagamento, formas alternativas, parcelamento | formas de pagamento documentadas |
| Pós-compra / rastreio | "cadê meu pedido?" | prazo de postagem e link de rastreio; quando falar com o atendimento | prazos da base de frete |
| 2ª compra (Novos) | "gostei, mas não sei usar/combinar" | conteúdo de uso, complemento natural, incentivo pequeno com prazo | avaliações do produto comprado; par de afinidade |
| Recompra / reposição (Fiéis) | "ainda tenho" "esqueci" | lembrete no ciclo, assinatura/recorrência se existir, nada de cupom fora de data | ciclo C do dossiê |
| Cross-sell | "preciso disso?" | "quem levou A também levou B" com o número real; uso combinado | confiança e pedidos juntos do dossiê |
| Reativação (Em risco) | "nada mudou" "frete/preço" | o que mudou desde a última compra (lançamentos), prova social recente, benefício médio com prazo | lançamentos; avaliações recentes |
| Oferta única (Hibernando) | "não lembro de vocês" | reapresentação curta, uma oferta forte, prazo curto; depois sunset | promessa de troca/frete |
| VIP (Campeões) | "sou tratado como todo mundo" | acesso antecipado, brinde, pedido de avaliação; sem cupom | histórico dele (nº de pedidos), lançamento |
| Promoção de calendário | "é desconto de verdade?" | preço de referência honesto (menor dos 30 dias), prazo, regras | regra legal (calendário) |
| Lançamento | "é bom mesmo?" | atributos, para quem é, garantia, primeiras avaliações | garantia documentada |
| Aniversário | "é genérico" | benefício pessoal com prazo, sem exigir compra alta | — |

## 5. Como escrever a seção 10

Siga o parágrafo de `formato-dossie.md`: temas por frequência com nota de qualidade, promessas encontradas (com origem), implicações para as peças (objeções a responder) e para o produto (tamanho recorrente = guia de medidas). Acrescente, nesta skill, uma linha "Fontes: N bases de atendimento, M internas (fora da contagem), S sugestões pendentes, avaliações: <n ou não fornecidas>, atendimento: <n ou não fornecido>". Toda afirmação numérica traz a origem; o tema "outros" nunca lidera (se liderar, o dicionário não cobre a loja: leia as bases e proponha um tema novo, registrando que é extensão desta sessão).
