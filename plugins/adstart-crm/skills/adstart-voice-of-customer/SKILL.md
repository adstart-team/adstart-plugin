---
name: adstart-voice-of-customer
description: 'Extrai a voz do cliente de uma loja da Adstart a partir do que o MCP expõe (as bases de conhecimento do atendimento com IA, sua nota de qualidade e as sugestões pendentes) e do que o usuário fornecer (avaliações, exportações de atendimento, FAQ do site), classifica objeções e dúvidas por tema (escolha do produto, troca, frete/prazo, pagamento, rastreio, cancelamento, qualidade, confiança, cupom), extrai as promessas que a loja pode afirmar (frete grátis acima de X, prazo de troca, parcelamento) e devolve a seção 10 do dossiê, uma lista de objeções a responder por arquétipo de campanha e frases de prova social, sem inventar número nenhum. Use sempre que o usuário perguntar "o que os clientes mais reclamam ou perguntam", "quais objeções responder no email", "o que a loja promete de frete e troca", "tem prova social para usar", "analisa as avaliações", mesmo sem dizer "voz do cliente", "dossiê" nem "MCP". Só leitura - nunca cria, atualiza ou aprova base ou sugestão (isso é da adstart-knowledge-base-curator).'
---

# Voz do cliente (adstart-voice-of-customer)

Uma peça converte quando responde a objeção certa antes de o cliente formulá-la ("e se não servir?", "chega antes do Natal?", "esse site é confiável?") e quando promete só o que a loja cumpre. O MCP da Adstart **não tem conversas de atendimento**: nenhuma inbox, ticket ou transcrição. O que tem são três sinais indiretos: as bases de conhecimento (o que a loja precisou documentar para a IA responder; cada base existe porque alguém perguntou), a nota de qualidade de cada base (onde a IA responde pior) e as sugestões pendentes, geradas a partir dos "motivos de não resposta" (perguntas que a IA não soube responder nos últimos 30 dias). Lidos juntos, dizem o que o cliente pergunta, o que a loja promete e onde ela falha. Com avaliações e exportações de atendimento do usuário, o retrato fica completo.

Tudo é **leitura**. Nenhuma action (`create_knowledge_base`, `update_*`, `update_knowledge_base_suggestion_status`) roda aqui; o que merece virar base vai como entrada para `adstart-knowledge-base-curator`. Qualidade do atendimento (atendentes, IA, tempos, motivos de contato, melhorias de processo) é da `adstart-cx-review`; esta skill fica com objeções, promessas e prova social para as peças.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/formato-dossie.md`: a seção 10 e quem a lê (estratégia, oferta, peças).
- `../../shared/message-brief.md`: os campos "Prova" e "Objeção a responder" que esta skill alimenta.
- `../../shared/mcp-fontes.md`: quirks gerais do MCP.
- `references/temas-e-objecoes.md`: dicionário de temas, critério "atendimento vs. interna" e a matriz objeção × arquétipo.
- `references/promessas-e-prova-social.md`: padrões para extrair promessas e regras das frases de prova social.
- `references/fontes-externas.md`: como ler avaliações e exportações de atendimento fornecidas pelo usuário.

## Fluxo

### 1. Business, dossiê e fontes do usuário

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Use o `businessId` e o `slug` dela.
2. Se `dossie-<slug>.md` existir, leia a seção 10 e, em `adstart-crm-workspace/<slug>/analysis.json`, `voice.themes`, `voice.weakest_bases` e `voice.promises`: o script do dossiê já classificou por palavra-chave. Esta skill vai além (lê o conteúdo, as sugestões e os problemas de qualidade) e acrescenta as fontes do usuário.
3. Pergunte uma vez, sem travar: exportação de avaliações (Trustvox, Reclame Aqui, Google, app de reviews da plataforma), exportação de atendimento (Zendesk, Octadesk, Freshdesk, conversas de WhatsApp) e a URL da FAQ ou da página de trocas. O que não vier fica como pendência; o que vier segue `references/fontes-externas.md`.

### 2. Extrair do MCP

Uma chamada de `execute` que lê as três fontes projetadas (código na seção 1 de `references/temas-e-objecoes.md`): bases com `id, name, purpose, keywords`, `content` cortado em 600 caracteres, `mainRules` em 300, `exceptions` e `expectedResponseExample` em 200, e a última entrada de `qualityHistory` (`score, aiScore, issues, suggestions, dimensionScores, fieldsMissing`); a qualidade geral (`overallScore, pendingCount`, lida em `r.quality || r`); e as sugestões com `id, name, reason, knowledgeBaseId, status, createdAt` e `content` em 300. Acima de 40 bases, duas chamadas com `slice`: 44 bases com texto completo passam de 200 KB. Grave o resultado em `adstart-crm-workspace/<slug>/voice/` para rastreabilidade.

### 3. Separar atendimento de interna

Nem toda base fala com o cliente. Bases com nome de projeto, como "Projeto 2026 | Operação, KPIs, metas e calibração", são documentos de planejamento, com "proposta do plano" e instruções para a IA, não respostas a clientes. Classifique cada base como **atendimento** (responde a uma pergunta de cliente: política, produto, pedido, pagamento) ou **interna** (processo, KPI, contrato de dados, instrução operacional) pelo critério da referência. Só as de atendimento contam como voz do cliente; as internas vão para uma nota de rodapé com a contagem. Uma base interna classificada como objeção produz um email respondendo a uma pergunta que ninguém fez.

### 4. Classificar por tema

Use o dicionário da referência (os 11 temas do script mais "outros"); uma base pode carregar um tema principal e um secundário. Conte bases por tema, nota média por tema e as 5 bases mais fracas. Trate as sugestões pendentes como o sinal mais forte: cada uma é uma pergunta sem resposta; classifique pelo `name` e pelo `reason` (o `content` costuma ser um modelo entre colchetes). Os `issues` do `qualityHistory` dizem o que falta na resposta ("não detalha como comprovar a garantia") e viram objeção a responder na peça ou tarefa para o produto.

### 5. Extrair promessas

Padrões na referência de promessas (frete grátis acima de R$ X, N dias para troca, Nx sem juros, entrega em D dias, garantia, cupom de 1ª compra, horário de atendimento, cashback). Cada promessa sai com a base de origem (id e nome) e a frase original. Regra que evita o erro mais caro: promessa só vale se vier de base de **atendimento**, do site ou do usuário; uma base interna que diz "frete grátis + 5% cashback, proposta do plano, não regra vigente" não é promessa, e o padrão de regex sozinho não vê isso. Leia a frase. Promessa não encontrada entra como "não encontrada: pedir ao usuário", e as peças não podem afirmá-la.

### 6. Fontes do usuário

Siga `references/fontes-externas.md`: contagem por tema com o trecho Python (rode com `python3 -I`), leitura manual de 30 a 50 itens do tema mais frequente e das avaliações 5 estrelas (de onde saem as frases de prova social), nota média por tema quando houver. Nunca copie nome, email ou telefone de cliente para o arquivo; cite anonimizado ("cliente de SP, 5 estrelas, out/2026").

### 7. Escrever

Salve `voz-do-cliente-<slug>.md` na pasta atual com quatro partes. (a) A **seção 10 do dossiê**, pronta para colar, no formato de `formato-dossie.md`: temas por frequência com nota, promessas encontradas, o que implica para as peças e para o produto; se o dossiê existir, substitua a seção 10 dele no lugar, acrescentando "atualizada por adstart-voice-of-customer em dd/mm/aaaa". (b) **Objeções a responder por arquétipo**: tabela `arquétipo · objeção · como responder na peça (uma linha) · prova ou promessa que sustenta · fonte`, usando a matriz da referência e só objeções que apareceram nos dados. (c) **Frases de prova social utilizáveis**: cada uma com a fonte real (contagem e nota das avaliações, promessa de base, posição de best-seller do dossiê, recompra das coortes); o que depende de dado que falta fica com `<placeholder>` e vai para as pendências. (d) **Para o produto e o atendimento**: o que não é tarefa de CRM (guia de medidas, política de troca ilegível) e a entrada para `adstart-knowledge-base-curator` (bases mais fracas, sugestões pendentes, temas sem base). Mostre no chat os 3 temas principais, as promessas encontradas, os 5 pares objeção/resposta mais fortes e as pendências.

## Exemplo de saída (parte b)

Loja de moda com 31 bases de atendimento, 6 internas, 4 sugestões pendentes e 1.840 avaliações fornecidas (nota média 4,7):

| Arquétipo | Objeção | Como responder na peça | Prova ou promessa | Fonte |
|---|---|---|---|---|
| Carrinho abandonado | "e se o tamanho não servir?" (tema 1: 9 bases, nota 6,1; 22% das avaliações 1 a 3 estrelas) | linha "Não serviu? Troca grátis em 30 dias" + link do guia de medidas acima do botão | prazo de troca: 30 dias (base `Trocas e devoluções`, id k0g4…) | bases + avaliações |
| Reativação | "frete caro" (tema 2: 7 bases, nota 7,4) | barra "Frete grátis acima de R$ 249" na primeira dobra; sem cupom no 1º toque | promessa confirmada (base `Frete e prazos`) | bases |
| Boas-vindas | "é confiável?" (sugestão pendente `Política de entregas internacionais`, 1 base com nota 5,2) | "desde 2016, 4,7 de 5 em 1.840 avaliações" | avaliações fornecidas (contagem e média calculadas) | usuário |

Cada linha nasce de um dado contado; uma objeção que "faz sentido para moda" mas não apareceu nas bases nem nas avaliações não entra, porque a peça tem espaço para duas ou três respostas e elas precisam ser as certas.

## Quando parar e perguntar

- Duas bases prometem valores diferentes para a mesma coisa (troca em 7 e em 30 dias): não escolha; registre o conflito e pergunte qual vale.
- Nenhuma base de atendimento e nenhuma fonte externa: o arquivo sai só com as sugestões pendentes e a pendência "fornecer avaliações ou FAQ"; diga que as peças não podem prometer frete, troca nem parcelamento até isso chegar.
- A exportação do usuário tem dados pessoais em colunas que não são de texto: avise que só a coluna de texto e a nota serão lidas e que nada identificável vai para o arquivo.

## Armadilhas verificadas (16 out 2026, em conta de teste)

- Não existe capability de conversas; o `reason` das sugestões ("baseado no motivo de não resposta da IA sobre entregas internacionais") é o que mais se aproxima de uma transcrição.
- `get_knowledge_base_quality` devolve `{ overallScore, pendingCount, bases[] }` na raiz, não em `quality` como o schema diz: leia `r.quality || r`. O `overallScore` (5,3) ficou bem abaixo das notas individuais (7 a 8): provavelmente pondera bases vazias; reporte os dois sem recalcular.
- Cada base traz `qualityHistory[]` (`score, aiScore, issues[], suggestions[], dimensionScores {clarity, consistency, completeness, actionability, examplesQuality}, fieldsFilled, fieldsMissing, calculatedAt`), mais rico que o endpoint de qualidade; use a última entrada.
- Campos da base: `id, name, content, purpose, mainRules, stepByStep, exceptions, expectedResponseExample, keywords` (string separada por vírgula), `businessId`.
- Sugestões: `content` quase sempre é um modelo entre colchetes ("[Descreva aqui…]"); o sinal está em `name` e `reason`. `knowledgeBaseId` null = tema sem base; preenchido = base existente incompleta.
- `list_knowledge_bases` não pagina; 44 bases com texto completo estouram a resposta: projete e corte.
- `keywords` enganam: uma base de planejamento com "cashback" não é objeção de cliente. A classificação lê `name`, `purpose` e o começo do `content`, não só as keywords.

## Arquivos

- `references/temas-e-objecoes.md`: código de extração, dicionário de temas, critério atendimento/interna e matriz objeção × arquétipo.
- `references/promessas-e-prova-social.md`: padrões de promessa, validação e regras das frases de prova social.
- `references/fontes-externas.md`: formatos aceitos, trecho Python de classificação, amostragem e privacidade.
- `evals/evals.json`: prompts de teste da skill.
