---
name: adstart-knowledge-base-curator
description: 'Cura as bases de conhecimento do atendimento com IA de uma loja na Adstart pelo MCP - lê as bases existentes, a nota de qualidade por base e por dimensão e as sugestões pendentes geradas pela própria IA, transforma objeções e dúvidas da voz do cliente, aprendizados do review de campanhas e toda promoção ou cupom ativo em bases no formato que a IA responde bem (uma regra por base, passo a passo, exceções, exemplo de resposta na voz da loja, palavras-chave do cliente) e, só com pedido explícito, cria ou atualiza bases e aprova ou rejeita sugestões no fluxo obrigatório. Use sempre que o usuário falar de base de conhecimento, FAQ da IA, "a IA está respondendo errado", "a IA não sabe do cupom", treinar ou ensinar o atendimento, nota ou qualidade das bases, sugestões pendentes, política de frete/troca/pagamento/rastreio no atendimento, ou quando uma campanha com cupom for criada e o atendimento precisar saber dela, mesmo que não diga "knowledge base" nem "MCP". Não cria campanhas nem peças.'
---

# Curadoria das bases de conhecimento (adstart-knowledge-base-curator)

A IA de atendimento da Adstart responde o cliente com o que está nas **bases de conhecimento** da loja. Quando o CRM lança um cupom e a base não sabe dele, a IA nega o desconto que o email acabou de prometer; quando a objeção mais frequente (frete, troca, tamanho) não tem base, a IA inventa ou se cala. Esta skill fecha esse ciclo: pega o que o dossiê (voz do cliente), o review de campanhas e as sugestões da própria IA apontam, e transforma em bases no formato que a IA usa bem.

Camada 4 do plugin `adstart-crm`. **Ler é livre; criar, atualizar e mudar status só com pedido explícito** ("cria", "atualiza", "aprova", "rejeita"). Antes de qualquer escrita, mostre ao usuário o texto completo da base e espere o ok: a base vai direto para o atendimento, sem rascunho nem revisão na plataforma.

## Antes de começar

Leia uma vez por sessão: `../../shared/mcp-fontes.md` (Code Mode, projeção do `return`, quirk do `get_knowledge_base_quality`), `../../shared/formato-dossie.md` (seção 10, voz do cliente), `../../shared/copywriting.md` (seção "Atendimento com IA": como o exemplo de resposta é escrito) e `voz-<slug>.md` na pasta de trabalho quando existir (a voz da loja, formato em `../../shared/brand-voice.md`: tratamento, assinatura da IA, como a marca pede desculpa, palavras do cliente para as keywords; sem ele, a seção "Voz" do kit de marca). Depois `references/mcp-workflow.md` (campos reais, código de cada chamada, fluxo de sugestões) e `references/formato-base.md` (anatomia de uma boa base, bases mínimas de e-commerce, modelo de base de promoção).

## Fluxo

### 1. Business e inventário

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. Uma chamada de `execute` (código na seção 1 da referência) que lê `list_knowledge_bases` **projetado** (id, nome, propósito, palavras-chave, 300 caracteres de conteúdo, campos vazios), `get_knowledge_base_quality` (nota geral, pendentes, nota por base; leia `r.quality || r`, porque o backend devolve na raiz) e `list_knowledge_base_suggestions` (id, nome, motivo, `knowledgeBaseId`, status). Uma loja pode ter dezenas ou centenas de bases e cada `content` tem milhares de caracteres: sem projeção a resposta estoura.
3. Monte o **mapa de cobertura**: classifique cada base por tema (frete e prazo, troca e devolução, pagamento e parcelamento, rastreio e atraso, cupom e promoção, escolha do produto (tamanho, medida, compatibilidade), garantia e defeito, cancelamento e reembolso, atendimento e horário, institucional) e anote nota, campos faltando (`fieldsMissing`) e as `issues` do `qualityHistory`. Temas sem base ou com nota < 6 são a fila de trabalho.

### 2. Entradas: de onde vêm as bases

- **Voz do cliente** (dossiê seção 10): objeções e promessas da loja (frete grátis acima de X, troca em N dias). Cada objeção recorrente sem base vira uma base nova; cada promessa vira regra numa base existente.
- **Review de campanhas** (`review-<slug>-<periodo>.md`, seção 10): cupom que gerou dúvida, link que não funcionou, pergunta que apareceu no WhatsApp.
- **Review de atendimento** (`atendimento-<slug>-<periodo>.md` seção 9 e `bases-propostas-<slug>-<periodo>.md`, da `adstart-cx-review`): itens já redigidos no formato desta skill (criar, atualizar, encerrar, separar interna, aprovar ou rejeitar sugestão), cada um com a evidência (motivo de contato e contagem, sugestão, issue, promoção ativa) e a prioridade. Resolva todo `<pendente: perguntar ao usuário>` antes de escrever: o cx-review não inventa prazo nem política, e esta skill também não.
- **Campanhas e popups ativos** (`list_message_campaigns` com `statuses: ["active"]`, `list_onsite_popups` com `status: "published"`, briefs da pasta): **toda promoção ativa precisa de uma base** com código, valor, validade, mínimo, exclusões, cumulatividade e o que responder quando o cupom não funciona. Sem isso a IA nega o cupom. Quando a promoção acaba, a base é atualizada para "encerrada em dd/mm; não aplicar", não apagada: o cliente pergunta depois.
- **Sugestões da IA** (`list_knowledge_base_suggestions`): a plataforma gera sugestões a partir das perguntas que a IA não soube responder (`reason` diz qual). O `content` vem como esqueleto entre colchetes ("[Descreva aqui se a loja realiza envios…]"): é um pedido de informação, não um texto pronto. Preencha com dado real da loja ou pergunte ao usuário; nunca aprove o esqueleto.
- **Lacunas das bases mínimas** (`references/formato-base.md`, seção 2): se uma loja não tem base de frete, troca, pagamento, rastreio, cupom ou tamanho, proponha-as antes de refinar as outras.

### 2b. Bases de coleta pela IA (CDP)

Quando `cdp-<slug>.md` existe, uma base diz à IA **o que perguntar e onde registrar** (ex.: "para indicar o saco de ração, pergunte o porte do pet: mini, pequeno, médio, grande, gigante; registre em `pet.porte`") e **o que nunca registrar** (dado sensível, dado de criança sem o responsável). Formato em `references/formato-base.md`; a pergunta vem de `../adstart-cdp-model/references/formularios.md`, seção 3.

### 3. Escrever a base

Siga `references/formato-base.md`. O que faz diferença:

- **Uma regra por base** (`name` diz qual: "Frete: prazos e frete grátis", "Cupom BEMVINDO10: regras e validade"). Base que fala de tudo tira nota baixa em clareza e a IA mistura respostas.
- `content`: a informação em frases curtas, com números, datas e condições; sem siglas internas (CDP, SKU, D7) nem abreviações coladas; a nota de qualidade penaliza exatamente isso (verificado nas `issues` da conta).
- `mainRules`: o que a IA **nunca** pode fazer (prometer prazo não confirmado, criar cupom, aceitar troca fora do prazo) e o que sempre deve fazer (pedir número do pedido, encaminhar para humano quando).
- `stepByStep`: o roteiro da conversa, numerado.
- `exceptions`: os casos que fogem da regra (produto em promoção não troca; Norte/Nordeste tem prazo maior; cupom não vale em marketplace).
- `expectedResponseExample`: uma resposta pronta **na voz da loja** (tratamento, assinatura da IA e tom de `voz-<slug>.md`, seção 8 e 9; para erro e atraso, o jeito de pedir desculpa da seção 4), do tamanho que a IA deve responder: responde a pergunta na primeira frase, dá o número ou a regra, diz o próximo passo, assina (`../../shared/copywriting.md`, "Atendimento com IA").
- `keywords`: as palavras que o **cliente** digita, com erros e gírias ("frete", "quanto demora", "chega quando", "cupom não funciona", "desconto", "trocar", "tamanho errado"), separadas por vírgula; é uma string, não lista. A lista "Palavras do cliente" de `voz-<slug>.md` (seção 5) e a voz do cliente são a fonte.
- Nada inventado: prazo, valor, política e código só do dossiê, do site, do brief ou do usuário. Dúvida vira pergunta, não texto.

### 4. Escrever na Adstart (só com pedido explícito)

Código na seção 3 da referência.

- **Base nova**: `create_knowledge_base` com `businessId` **no input** (o schema exige, ao contrário do domínio onsite), `name`, `content` e os campos opcionais; devolve `knowledgeBaseId`. Antes, confira em `list_knowledge_bases` que não existe base do mesmo tema: duplicata confunde a IA, e atualizar é melhor que criar.
- **Base existente**: `get_knowledge_base` primeiro, depois `update_knowledge_base` enviando **todos** os campos (`name` e `content` são obrigatórios; não está documentado se um opcional omitido é preservado ou apagado, então reenvie o que leu, alterado só onde precisa). Confira com `get_knowledge_base` depois.
- **Sugestão**: fluxo obrigatório do backend. Sem `knowledgeBaseId` → `create_knowledge_base` com os dados preenchidos → `update_knowledge_base_suggestion_status` `approved`. Com `knowledgeBaseId` → `get_knowledge_base` → `update_knowledge_base` aplicando a melhoria → `approved`. **Marcar `approved` sem criar/atualizar só muda o status e perde a sugestão.** Rejeitar = só `rejected`, com o motivo dito ao usuário.
- Depois de escrever, releia `get_knowledge_base_quality`: a nota de uma base nova pode levar horas (`calculatedAt`); diga que a nota vem depois e qual foi a nota anterior.

### 5. Prioridade quando há mais trabalho que tempo

| Sinal | Ação | Por quê primeiro |
|---|---|---|
| Promoção ativa sem base | criar a base de promoção hoje | a IA está negando o cupom agora, em todas as conversas |
| Tema mínimo (frete, troca, pagamento, rastreio, cupom, tamanho) sem base | criar com dado do site/dossiê; perguntar o que faltar | são as perguntas mais frequentes de qualquer loja |
| Base de tema mínimo com nota < 6 | reescrever campo a campo pelas `issues` | a IA responde mal justamente onde mais é perguntada |
| Sugestão pendente com `reason` de alta frequência | preencher o esqueleto e aprovar no fluxo obrigatório | a própria IA já mediu a lacuna |
| Promoção encerrada com base ainda "vigente" | atualizar para encerrada | a IA promete desconto que não existe |
| Base com siglas internas ou texto colado | limpar a redação | custo baixo, nota sobe em clareza |

### 6. Entregar

Relate: mapa de cobertura (tema → base, nota, lacuna), bases criadas/atualizadas com id e tema, sugestões aprovadas/rejeitadas, promoções ativas cobertas e descobertas, e as perguntas que ficaram para o usuário (políticas que ninguém confirmou). Grave no dossiê (seção 10) os temas novos e, no brief da campanha, o id da base do cupom.

## Limitações verificadas (backend, 16 out 2026, em conta de teste)

- `get_knowledge_base_quality` devolve `{ overallScore, pendingCount, bases: [{ knowledgeBaseId, name, score, calculatedAt }] }` na raiz; o schema fala em `quality`. Leia `r.quality || r`.
- `list_knowledge_bases` devolve todos os campos de cada base **mais** `qualityHistory` (array com `score`, `aiScore`, `issues`, `suggestions`, `dimensionScores` {clarity, consistency, completeness, actionability, examplesQuality}, `fieldsFilled`, `fieldsMissing`, `calculatedAt`); `get_knowledge_base` devolve o mesmo para uma base. Sem paginação.
- `keywords` é string (vírgulas), não array. `purpose`, `mainRules`, `stepByStep`, `exceptions`, `expectedResponseExample` são opcionais na escrita, mas a nota de completude cai quando faltam.
- Sugestões trazem `reason`, `status` (`pending`), `knowledgeBaseId` (pode vir preenchido mesmo em sugestão "nova": siga o campo, não o nome), `usageTokens` e `content` com placeholders entre colchetes.
- Não há capability de conversas do atendimento; a única pista do que o cliente pergunta são as sugestões (`reason`) e a voz do cliente do dossiê. `delete_knowledge_base` existe, mas esta skill não apaga: encerra promoções por atualização.

## Referências

- `references/mcp-workflow.md`: campos reais, código de leitura projetada, criação, atualização e fluxo de sugestões.
- `references/formato-base.md`: anatomia de uma boa base, as bases mínimas de um e-commerce e o modelo de base de promoção sincronizada com campanha.
- `evals/evals.json`: prompts de teste.
