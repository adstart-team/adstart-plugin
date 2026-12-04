# Contexto da loja

Quando ler: no começo de toda conversa em que o contexto da loja não está à vista, quando o usuário pedir para montar, refazer ou corrigir o contexto, e quando ele trouxer material de outra ferramenta (estratégia, manual de marca, planilhas).

O contexto é um único arquivo Word, `contexto-da-loja.docx`, que fica nos arquivos do projeto (Claude ou ChatGPT). Você trabalha com ele como texto, na estrutura da seção 6, e entrega sempre em Word: o usuário abre e corrige no Word, no Google Docs ou no Pages sem precisar saber Markdown. Ele guarda só o que é da marca e muda pouco. O que já foi feito na Adstart (automações, campanhas, audiências, templates, resultados) **nunca** entra nele: consulte pelo MCP a cada conversa. O usuário não precisa manter documento nenhum; corrigir o contexto é opcional.

## 1. Achar o contexto (nesta ordem)

1. **Arquivos do projeto.** Procure um arquivo chamado `contexto-da-loja` (qualquer extensão: `.docx`, ou `.md` das versões antigas) ou cujo texto comece com "Contexto da loja". Achou: use. Ele vale mais que qualquer suposição sua; se o usuário corrigiu o Word à mão, vale o que está nele.
   - **Ler o .docx.** O projeto normalmente já mostra o texto do arquivo. Se você tem só o arquivo (anexado na conversa ou no sandbox), tire o texto na estrutura da seção 6 com `python3 <pasta-da-skill>/scripts/contexto_docx.py --ler contexto-da-loja.docx`.
   - **Versão antiga em `.md`:** use normalmente. Na próxima vez que entregar o contexto (seção 4), entregue em `.docx` e peça para apagar o `.md` do projeto.
   - **O arquivo do projeto é só leitura.** Nunca tente editar, mover ou sobrescrever o arquivo do projeto, nem pelo sandbox de código: mesmo que pareça ter dado certo, não fica salvo. Toda mudança sai como arquivo novo para o usuário trocar (seção 4).
   - **Mais de um arquivo de contexto:** use o de "última correção" mais recente, diga em uma linha qual usou e peça para apagar o outro.
   - **Documento que o usuário escreveu** (não segue a estrutura da seção 6): trate como material da seção 5, monte o contexto e entregue o arquivo para trocar.
2. **Conversas anteriores do projeto.** Se a plataforma oferece busca em conversas anteriores ou memória do projeto, procure "Contexto da loja" e o nome da loja. Achou o texto completo: use e, no fim da resposta, lembre em uma linha que salvar o arquivo no projeto evita refazer. Achou só trechos: use o que tiver e monte o resto (passo 3).
3. **Nada encontrado.** Monte o contexto (seção 3) antes de qualquer outro trabalho, a não ser que o pedido seja curto e não dependa da marca (ex.: "quantos clientes em risco eu tenho?"). Nesse caso, responda e ofereça montar o contexto no fim.

Fora de um projeto (conversa solta): monte o contexto do mesmo jeito, avise que ele vale só para esta conversa e diga em duas linhas como criar o projeto: "crie um Projeto chamado Adstart · nome da loja, cole as instruções e salve este arquivo nele; as próximas conversas no projeto já começam sabendo tudo".

Contexto de outra loja: se o arquivo do projeto é de uma loja e o pedido é de outra, não misture. Diga que este projeto é da loja X e que a loja Y deve ter o projeto dela.

## 2. Qual loja

Chame `list_businesses` (ver `mcp.md`).

- **Erro de autenticação ou conector ausente:** diga em duas linhas como conectar (Claude: Configurações › Conectores › adicionar conector personalizado com `https://mcp.adstart.cloud/mcp`; ChatGPT: Configurações › Aplicativos › Modo desenvolvedor › criar aplicativo com o mesmo endereço). Dá para montar o contexto só com o site; marque `Identificador na Adstart: (conectar a Adstart)`.
- **Lista vazia:** o login não tem loja liberada; o acesso é liberado por quem administra a conta na Adstart. Pare.
- **Uma loja:** é ela. Nenhuma pergunta.
- **De 2 a 10 lojas:** tabela curta (#, loja, site) e no máximo duas perguntas numeradas, numa mensagem só: "1. Este projeto é de qual loja? 2. As lojas são marcas da mesma empresa, clientes que você atende ou lojas sem relação? (se marcas: nome do grupo; se clientes: nome da sua agência)".
- **Mais de 10:** só os nomes numerados, em blocos compactos, e as mesmas perguntas.

Regras: nunca pergunte o que a loja contratou da Adstart (CRM, dash, plano); isso vem do MCP ou fica sem comentário. Não deduza papel nem grupo pelo número de lojas ou por nomes parecidos. O que o usuário já disse ("sou agência", "só trabalho na X") não se pergunta. Um projeto é de uma loja; a seção 8 registra a carteira.

## 3. Montar o contexto sem perguntar antes

Leia tudo o que dá, escreva, e só depois pergunte o mínimo. Não narre cada passo; diga no começo, numa linha, que vai ler o site e a Adstart, e entregue.

### 3a. O site e a internet

Se a plataforma tem busca ou leitura de páginas, leia:

- **Home, Sobre, rodapé:** o que vende, para quem, por que a marca existe, a promessa e o diferencial que ela mesma declara, tom, redes sociais, plataforma da loja (pistas no rodapé e nos endereços: Nuvemshop, VTEX, Shopify, Tray...).
- **Políticas:** trocas e devoluções, frete e prazos, formas de pagamento e parcelamento, garantia, FAQ, canais e horário de atendimento.
- **Faixa de anúncios e popups:** frete grátis acima de X, cupom de primeira compra, parcelamento.
- **Visual:** endereço público do logo em PNG ou JPG (a imagem do cabeçalho do site; `og:image` costuma ser banner, só serve se for o logo), cores em hex tiradas do CSS (botão principal, links, texto, fundos), fonte dos títulos e do corpo, forma dos botões, estilo das fotos. Detalhe de onde achar cada um: `email.md`, seção 3.
- **Redes sociais:** bio e legendas recentes para o tom (emoji, gírias, tratamento).
- **Avaliações** (Google, Reclame Aqui, página de produto): elogios e reclamações recorrentes, com as palavras dos clientes (vão para "O que os melhores clientes falam da marca" e para as objeções).
- **Concorrentes:** só os que a própria marca cita ou que aparecem claramente na busca pela categoria; marque *(a confirmar)*.

Sem ferramenta de internet: pule, diga em uma linha que o contexto saiu só da Adstart, e marque as seções afetadas.

### 3b. A Adstart (uma leitura leve)

Uma chamada de `execute` com o `businessId` escolhido, projetando o retorno. Os formatos de resposta variam entre capabilities; o código abaixo pega a primeira lista de cada resposta e corta o tamanho. Não leia dados pessoais de clientes.

```js
const arr = r => Array.isArray(r) ? r : (Object.values(r || {}).find(Array.isArray) || []);
const safe = async (id, input, proj) => { try { return proj(await tools.call_tool({ capabilityId: id, input })); } catch (e) { return { error: String(e.message || e).slice(0, 200) }; } };
const out = {};
out.emailTemplates = await safe("list_email_templates", {}, r => { const a = arr(r); return { total: a.length, recent: a.slice(0, 12).map(t => ({ name: t.name, subject: t.subject, preheader: t.preheader, status: t.status, publishedAt: t.publishedAt })) }; });
out.whatsapp = await safe("list_whatsapp_templates", {}, r => { const a = arr(r); return { total: a.length, approved: a.filter(t => String(t.templateStatus || t.status).toLowerCase() === "approved").slice(0, 5).map(t => ({ name: t.name, body: String(t.body || t.bodyText || "").slice(0, 400) })) }; });
out.sms = await safe("list_sms_templates", {}, r => arr(r).length);
out.push = await safe("list_push_templates", {}, r => arr(r).length);
out.campaigns = await safe("list_message_campaigns", { statuses: ["active", "paused", "in-edition"] }, r => arr(r).map(c => ({ name: c.name, status: c.status, trigger: c.trigger })));
out.audiences = await safe("list_audiences", {}, r => arr(r).length);
out.popups = await safe("list_onsite_popups", {}, r => arr(r).length);
out.feeds = await safe("list_product_feeds", {}, r => arr(r).map(f => ({ id: f.id, name: f.name, status: f.status })));
out.kbs = await safe("list_knowledge_bases", {}, r => arr(r).map(k => ({ name: k.name, purpose: k.purpose, content: String(k.content || "").slice(0, 300) })));
out.cdp = await safe("list_custom_objects", {}, r => arr(r).map(o => o.objectLabel || o.objectApiName));
out.customers = await safe("preview_audience_customers", { source: "customers", recordsPerPage: 1, filters: [] }, r => r.total);
out.perfil = await safe("get_business_profile", {}, r => ({ setor: r.business.sectorLabel, subsetor: r.business.subSectorLabel, site: r.business.websiteUrl, tags: (r.business.tags || []).map(t => t.label) }));
out.ecommerce = await safe("get_ecommerce_connection", {}, r => r.ecommerce?.platform || null);
out.midia = await safe("list_meta_ad_account_summaries", {}, r => ({ meta: (r.metaAdAccounts || []).length }));
out.google = await safe("list_google_ad_account_summaries", {}, r => (r.googleAdAccounts || []).length);
out.appPush = await safe("list_app_push_templates", {}, r => (r.appPushTemplates || []).length);
out.atendimento = await safe("get_policy_set", {}, r => JSON.stringify(r.policySet ?? null).slice(0, 1200));
out.rfm = await safe("get_latest_rfm_analysis", {}, r => { const a = r.latestDailyRfmAnalysis; return { total: a.totalCustomers, champion: a.champion, loyal: a.loyal, new: a.new, atRisk: a.atRisk, hibernating: a.hibernating }; });
const d = n => new Date(Date.now() - n * 86400000).toISOString();
out.maisVendidos = await safe("list_product_recommendation_sales_performance", { since: d(90), until: d(0), limit: 15 }, r => (r.metrics || []).map(m => ({ id: m.platformProductId, receita: Math.round(m.revenue), un: m.quantity })));
return out;
```

Depois, uma segunda leitura, também projetada: se houver feed ativo, `list_product_feed_items` (primeira página) para nomes, categorias e faixa de preço; os nomes dos 15 mais vendidos por `list_product_inventory` (`search` com o id); e o **corpo** de 2 emails publicados recentes por `get_email_template` (só o texto, sem HTML, ~1.500 caracteres cada), que mostra a voz melhor que assunto e pré-header. Se uma chamada der erro, siga sem ela; erro por flag ausente (atendimento, app push) é "não usa".

O que cada leitura alimenta:

| Leitura | Seção do contexto |
|---|---|
| `list_businesses`, `get_business_profile` | 1: nome, site, identificador, setor e subsetor (pista do tipo de operação; confirme pelo site) |
| `get_ecommerce_connection`, contas da Meta e do Google | 1: plataforma da loja e canais de mídia conectados (sem adivinhar pelo rodapé) |
| mais vendidos (90 dias) | 3: carros-chefe medidos, não estimados ("mais vendidos nos últimos 90 dias, por unidades") |
| `get_latest_rfm_analysis` | 1: porte e base compradora; 3: quanto da base está em risco ou hibernando |
| `get_policy_set` | 6: horário de atendimento e da IA, canais com IA, encerramento automático |
| templates por canal, campanhas | 1: canais disponíveis; 4: voz real da marca (assuntos, textos, WhatsApp aprovados) |
| feed de produtos | 1: o que vende, faixa de preço; 3: carros-chefe e produtos de entrada (a confirmar) |
| bases de conhecimento | 6: políticas e respostas que a IA de atendimento já usa |
| total de clientes, objetos da CDP | 1: porte; 9: dados extras que a loja coleta |

Ticket médio e ciclo de recompra exigem pedidos (exportação, ver `mcp.md`). Não rode exportação só para o contexto: use o preço médio dos mais vendidos (receita ÷ unidades) como piso do ticket, ou a faixa de preço do feed, marque "(estimado, a confirmar)" e siga.

### 3c. O que se deduz, o que é padrão, o que só o usuário sabe

- **Deduzido** (site, redes, Adstart): escreva o valor e marque *(a confirmar)*. Nunca invente o que não viu.
- **Padrão Adstart** (tabela de oferta por segmento, frequência de mensagens): já vem na estrutura (seção 6); deixe a coluna "Na minha loja" vazia.
- **Só o usuário sabe** (margem, desconto máximo, relação com desconto, objetivo do período, metas, onde perde venda, o que já funcionou, quem toca o CRM, como a marca nunca pode soar, quem aprova, produtos proibidos em campanha, quando passar o atendimento para uma pessoa): deixe em branco. Não preencha com chute. Por que a marca existe, promessa e diferencial podem vir do que o site declara, sempre *(a confirmar)*.
- **Tipo de operação** (seção 1): marque pelo catálogo e pela política da loja, com *(a confirmar)*. Muda ciclos, ofertas e calendário (ver `estrategia.md`).

### 3d. Escrever e entregar

Preencha a estrutura da seção 6 inteira, na ordem, sem inventar seções. Linguagem do usuário, não de relatório. Tamanho: até umas 1.500 palavras; corte listas longas para os 5 itens mais fortes. No topo, a data de hoje em "Criado em".

**Entregue como arquivo Word para baixar, com o nome exato `contexto-da-loja.docx`.** Escreva o texto na estrutura da seção 6 num arquivo de trabalho fora da pasta de saída e converta com o script da skill (só biblioteca padrão, sem internet; o script nunca grava na pasta da skill):

```
python3 <pasta-da-skill>/scripts/contexto_docx.py /tmp/contexto.md -o <pasta-de-saida>/contexto-da-loja.docx
```

- **Claude:** `<pasta-de-saida>` é `/mnt/user-data/outputs`; o arquivo aparece para baixar.
- **ChatGPT:** `<pasta-de-saida>` é `/mnt/data`; dê o link `sandbox:/mnt/data/contexto-da-loja.docx`.
- **Claude Code ou Codex:** grave na pasta de trabalho do usuário.
- **Sem sandbox de código** (não há como gerar Word): crie um documento (artifact) chamado `contexto-da-loja` com o mesmo texto; sem isso, mostre o texto num único bloco e diga para colar num documento do Word ou do Google Docs e salvar com esse nome.

Entregue só o `.docx`, nunca o arquivo de trabalho. O Word sai com título, uma seção por tópico, rótulos em negrito, "(a confirmar)" em laranja e a tabela de segmentos; a saída do script conta os "(a confirmar)" e os campos em branco, use o número na mensagem.

Logo abaixo do arquivo, a mensagem de entrega, curta, com o caminho da plataforma em que você está:

```
Pronto: montei o contexto da <Loja> lendo o site e a Adstart. <n> pontos estão marcados "(a confirmar)".

Para eu lembrar disso nas próximas conversas, salve o arquivo no projeto. Pode abrir e corrigir no Word ou no Google Docs quando quiser; se mudar algo, troque o arquivo do projeto pelo corrigido.
- <Claude> No arquivo acima, use "Adicionar ao projeto" se a opção aparecer. Se não, baixe e envie em Arquivos do projeto (+).
- <ChatGPT> No menu desta resposta, use "Salvar no projeto" se a opção aparecer. Se não, baixe e use "Adicionar arquivos" no projeto.

Se quiser, me responda também (pode pular):
1. ...
```

Mostre só a linha da plataforma atual. **Nunca diga que salvou no projeto**: você não consegue; quem salva é o usuário.

### 3e. Perguntas, só depois e no máximo 3

Escolha até 3, todas puláveis, entre as que ficaram em branco e mais pesam no trabalho pedido: (1) o objetivo principal dos próximos meses; (2) margem média, desconto máximo e a relação da marca com desconto; (3) meta do período; (4) quem aprova campanhas antes de sair; (5) produtos que não podem ir em campanha; (6) quando o atendimento passa para uma pessoa (se o pedido é de atendimento). Feche oferecendo, numa linha, aprofundar marca e estratégia (seção 4). Se o usuário responder, aplique na hora e ofereça o arquivo atualizado (mesmo nome).

Se a primeira mensagem já era um pedido de trabalho ("monta a campanha de Natal"), monte o contexto, entregue o arquivo com a mensagem curta e siga no pedido na mesma resposta ou na seguinte, sem menu.

Se a primeira mensagem era só "oi", "o que você faz?" ou "como começo?": monte o contexto e feche com um menu de 3 linhas, cada uma com a frase para digitar e o que entrega. Ex.: "monta meu CRM" (plano do trimestre e a primeira automação em rascunho); "como foi o último mês?" (o que vendeu, o gargalo e 3 ações); "cria um email de carrinho abandonado" (uma peça em rascunho, na marca da loja); para agência ou grupo, troque um deles por "como estão minhas lojas?" (ver `carteira.md`).

## 4. Corrigir e atualizar

- **Guardar o que o usuário decide.** Durante qualquer trabalho, perceba quando o usuário diz algo que vale para as próximas conversas, e não só para esta:
  - **Vale guardar:** regra ("desconto máximo é 15%", "nunca mande WhatsApp no domingo", "não usamos a palavra promoção", "o 2º toque do carrinho sai em 48 h, não 24 h"); decisão de marca ou estratégia ("o foco do trimestre é recompra", "não fazemos Black Friday", "nosso diferencial é o atendimento"); correção de algo do contexto, marcado "(a confirmar)" ou não; quem aprova, produto proibido, quando passar o atendimento para uma pessoa.
  - **Não vale guardar:** o cupom, o prazo ou a audiência desta campanha; ajuste de texto numa peça; preferência do momento ("hoje quero algo mais curto").
  - Na dúvida, pergunte numa frase: "isso vale sempre ou só para esta campanha?".
  - Use na hora, no trabalho em andamento. Não interrompa o trabalho para salvar: junte o que mudou e, **uma vez, no fim da resposta**, entregue o arquivo inteiro atualizado (mesmo nome, `contexto-da-loja.docx`, com "última correção" e a data; parta do texto atual do contexto e gere o Word de novo, como na seção 3d) com esta mensagem: "Atualizei o contexto: <o que mudou, em até 3 itens>. Para valer nas próximas conversas, troque no projeto: apague o arquivo antigo e salve este." mais a linha da plataforma da seção 3d. Se a conversa ainda vai trazer mais decisões (ex.: no meio da entrevista ou de um plano), entregue só no fim.
  - Se o usuário não quiser trocar, não insista e não ofereça de novo pela mesma mudança.
- Contradição entre o contexto e o que você vê na Adstart (ex.: o contexto diz "sem WhatsApp" e há templates aprovados): use o dado da Adstart, diga em uma linha e ofereça corrigir o contexto.
- **Aprofundar marca e estratégia** (o usuário aceitou a oferta da seção 3e, pediu "vamos aprofundar a marca", "minha estratégia" ou "me entrevista"): é a parte do contexto que mais muda a qualidade das campanhas, e só o usuário sabe. Faça uma entrevista curta, em até 3 rodadas de no máximo 5 perguntas, sempre mostrando o que você já deduziu para ele confirmar ou corrigir, nunca uma pergunta em branco: (1) marca: por que existe, promessa, diferencial frente a cada concorrente, para quem não é, como nunca pode soar; (2) estratégia: objetivo dos próximos meses, metas, onde perde venda, produtos para crescer, proteger, lançar e tirar do estoque, relação com desconto; (3) histórico e time: o que já funcionou e o que não, campanhas planejadas e datas que a marca não faz, quem toca o CRM e quanto tempo tem. Ele pode parar a qualquer momento. No fim, entregue o arquivo atualizado (seção 3d). Nunca transforme a entrevista em pré-requisito de outro trabalho.
- "Refaz o contexto": monte de novo (seção 3), mantendo o que o usuário disse ou confirmou (o que não está marcado "(a confirmar)").

## 5. Material de outra ferramenta

Quando o usuário anexar estratégia, planilha, manual de marca, política de desconto ou relatório de outra ferramenta (Klaviyo, RD Station, Mailchimp, ActiveCampaign, Dito, planilhas):

- Leia com o sandbox (docx, xlsx, csv, pdf; para .docx, `contexto_docx.py --ler` já tira o texto) e leve para o contexto só o que é da marca: posicionamento, voz e regras de escrita (seção 4), política de desconto e frequência (seção 5), políticas de atendimento (seção 6), metas e datas (seção 7). Marque a origem: *(do manual de marca)*, *(da planilha de cupons)*.
- **Segmentos próprios** da loja (nomes e regras que o time usa): registre na seção 9 como "Segmentos da loja: nome — regra". As outras áreas usam esses nomes nas entregas e montam a audiência equivalente (ver `audiencias.md`).
- Estratégia, calendário, réguas e resultados antigos **não** entram no contexto: use-os na conversa em que vieram (ponto de partida da estratégia, linha de base externa da análise) e diga isso ao usuário.
- Não refaça o que o usuário já tem só para "padronizar": aproveite e aponte só o que falta ou conflita com a Adstart.

## 6. Estrutura do arquivo

Escreva exatamente nesta estrutura: é o texto de trabalho que o script da seção 3d transforma no Word (`#` vira o título, `##` as seções, `- Rótulo:` um item com o rótulo em negrito, `>` o aviso do topo, `|` tabelas). Itens sem informação ficam com o rótulo e nada depois.

```markdown
# Contexto da loja

> Lido pela IA da Adstart no começo de cada conversa deste projeto. Marcado "(a confirmar)": deduzido pela IA; corrija quando quiser. Automações, campanhas e resultados não entram aqui: a IA consulta na Adstart.

Criado em: dd/mm/aaaa · última correção: dd/mm/aaaa · fontes: site, redes, Adstart

## 1. A loja
- Nome da loja:
- Site e redes sociais:
- Identificador na Adstart:
- Plataforma do e-commerce:
- O que vende, em uma frase:
- Como o cliente costuma comprar: (reposição / sazonal / ticket alto / B2B / assinatura / catálogo curto)
- Ticket médio aproximado:
- Canais disponíveis na Adstart: email · WhatsApp · SMS · push · popup · IA no atendimento

## 2. Quem usa este projeto
- Quem é: (dono ou equipe da marca / grupo de marcas / agência)
- Nome e função:
- Quem aprova campanhas antes de sair:

## 3. Clientes e produtos
- Cliente típico:
- Dúvidas e objeções antes de comprar:
- Carros-chefe:
- Produtos de entrada:
- Produtos que combinam:
- Produtos que NÃO podem aparecer em campanha:

## 4. Marca e voz
- Por que a marca existe:
- O que a marca promete ao cliente:
- Por que o cliente escolhe a marca e não o concorrente:
- Concorrentes e como a marca é diferente de cada um:
- Para quem a marca é, e para quem NÃO é:
- Marcas ou comunicações que admiramos:
- O que os melhores clientes falam da marca:
- Link público do logo (PNG ou JPG; e a versão para fundo escuro, se houver):
- Cores em hex (principal, destaque, fundo, fundo suave, texto, texto secundário):
- Fonte (títulos e corpo, como no site):
- Botões do site (pill, arredondado ou reto):
- Estilo das fotos:
- A marca em três palavras:
- Somos... mas não somos...:
- Como a marca NUNCA pode soar:
- Como chamamos o cliente:
- Emoji:
- Exclamação:
- Palavras que usamos:
- Palavras que NUNCA usamos:
- Como falamos de preço e desconto:
- Como pedimos desculpa:
- Assinatura das mensagens:
- Como muda por canal: email / WhatsApp / SMS e push / atendimento
- Textos que são a cara da marca: (2 ou 3, curtos, copiados de onde vieram)

## 5. Ofertas e regras
- Margem média aproximada:
- Desconto máximo que a loja aceita:
- Relação da marca com desconto:
- Frete grátis:
- Cupons em uso:
- Brindes, cashback, programa de pontos:
- Parcelamento:
- O que NUNCA oferecer:
- Tempos das automações que a loja já decidiu (carrinho, boas-vindas, pós-compra, 2ª compra):

| Segmento | Quem é | Padrão Adstart | Desconto máximo padrão | Na minha loja |
|---|---|---|---|---|
| Campeão | compra muito e gasta mais | acesso antecipado, novidade em primeira mão, brinde surpresa | 0% (no máximo brinde ou frete) | |
| Fiel | compra com frequência | produto que combina, lembrete de reposição, frete grátis acima do ticket médio | 5%, só em data forte | |
| Novo | comprou uma vez, há pouco | dica de uso, produto complementar, incentivo para a 2ª compra com prazo | 10% ou frete grátis (um dos dois) | |
| Em risco | parou de comprar faz tempo | "o que mudou desde a sua última compra", benefício com prazo de 7 dias | 15% ou frete grátis + brinde | |
| Hibernando | sumiu há muito tempo | uma oferta forte e única, depois para de insistir | 20%, uma vez | |
| Nunca comprou | cadastro sem pedido | boas-vindas, mais vendidos, avaliações de clientes | 10% na 1ª compra (opcional) | |

- Quantidade de mensagens (padrão Adstart: email promocional 2 por semana por pessoa, 1 para Campeões; WhatsApp promocional 1 por semana; 7 dias entre promoções para o mesmo público; automações não contam). Na minha loja:
- Horários e dias sem envio:
- Restrições do setor e promessas proibidas:

## 6. Atendimento
- Onde o cliente fala com a loja e em que horário:
- Tempo de resposta prometido:
- Para quem passar quando a IA não resolver:
- Troca e devolução:
- Prazo de entrega:
- Rastreio:
- Pagamento:
- Cancelamento e garantia:
- Perguntas mais frequentes e a resposta certa:
- O que a IA pode prometer:
- O que a IA NÃO pode prometer:
- Sempre passa para uma pessoa quando:

## 7. Estratégia, metas e datas
- Objetivo principal dos próximos 3 a 6 meses:
- Metas e até quando:
- Onde a loja perde venda hoje:
- Produtos e categorias: crescer · proteger margem · lançar · tirar do estoque:
- O que já funcionou e o que não funcionou:
- Campanhas e lançamentos planejados, e datas que a marca NÃO faz:
- Datas que importam para a marca:
- Quem toca o CRM e quanto tempo tem por semana:

## 8. Carteira (só agência ou grupo de marcas)
- Somos: (agência / grupo de marcas) · nome:
- Link público do logo da agência:
- Outras lojas da carteira:
- Como nomeamos campanhas e audiências:
- Como o cliente aprova (agência) ou quem decide entre as marcas (grupo):
- Grupo: quem compra em mais de uma marca recebe mensagem de qual:
- Grupo: política de desconto comum ou por marca:

## 9. Algo mais
- Segmentos da loja:
- Dados extras que a loja coleta (CDP):
- Outras observações:
```
