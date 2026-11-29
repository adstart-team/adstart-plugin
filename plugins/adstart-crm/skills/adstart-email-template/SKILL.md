---
name: adstart-email-template
description: 'Cria, revisa e melhora a peça de email (template) de campanhas na Adstart pelo MCP (create_email_template_from_builder_document) garantindo três coisas em todo email - fica on-brand para a loja que envia, é otimizado para conversão conforme o objetivo (carrinho abandonado, boas-vindas, promoção com cupom, lançamento, recompra/cross-sell, reativação, pós-compra, newsletter) e é visualmente bonito, usando o componente certo do builder para cada finalidade (Heading, Text, Button, Image, Products, SmartProducts, Coupon, ColumnsContainer, Social, Menu, Divider). Use sempre que o usuário pedir para criar, montar, escrever, redesenhar, melhorar ou revisar um email, newsletter ou template de email de uma campanha da Adstart, mesmo que ele não diga "template", "builder" ou "MCP", e mesmo quando o pedido parecer só de texto ("escreve um email de carrinho abandonado"). Produz só a peça; a campanha multicanal (nós, esperas, decisões, outros canais) é da skill adstart-journey-builder. Não use para WhatsApp, SMS ou push.'
---

# Peça de email na Adstart

Todo email que sai de uma campanha da Adstart é enviado **pela loja** para **o cliente dela**. Ele carrega a marca da loja, fala com a voz da loja e tem um único trabalho: levar a pessoa a uma ação. Esta skill existe para que nenhum email saia genérico, feio ou sem CTA claro, e para que cada bloco use o componente certo do builder (um cupom vira `Coupon`, produtos viram `Products`/`SmartProducts`, nunca um `Html` improvisado).

Esta skill produz **a peça**: o template de email. Campanhas na Adstart são multicanal (email, WhatsApp, SMS, push, esperas e decisões no mesmo grafo), e quem monta o grafo é a skill `adstart-journey-builder`, que chama esta para cada nó de email. Quando o pedido vier de uma jornada, ele chega como um **brief de mensagem** (objetivo, segmento, oferta, prazo, supressões, mensagem central, posição no fluxo); use-o como o brief do passo 1 e não reinvente a oferta. Quando o usuário pedir "um email", entregue o template e diga que a campanha é o passo seguinte.

Dentro do plugin `adstart-crm`: se existir `catalogo-<slug>.md` (de `adstart-catalog-intel`) na pasta de trabalho, pegue os produtos-herói e os snapshots de lá; se existir `brief-<slug>-<campanha>.md`, ele é o brief do passo 1 e a oferta, o prazo e a audiência vêm dele; se existir `voz-<slug>.md` (de `adstart-brand-voice`), ele é a voz da loja e vence a seção "Voz" do kit de marca.

Leia uma vez por sessão `../../shared/copywriting.md` (método de copy comum a todos os canais: estrutura, aberturas, prova, urgência, personalização, formatos, consistência entre peças) e `../../shared/brand-voice.md` (formato do guia de voz). `references/copy.md` fica só com o que é específico do email.

## Anatomia de um email de e-commerce que converte

Os clientes da Adstart são lojas. Um email de loja segue uma anatomia que o cliente final já conhece e que concentra o clique onde importa. Monte nesta ordem e tire o que não se aplica, nunca inverta:

1. **Cabeçalho**: logo clicável para a home; abaixo, a **barra de benefícios** (frete grátis a partir de X, troca em N dias, parcelamento) em Text pequeno ou ColumnsContainer de 3; opcionalmente um Menu com 3 a 4 categorias para lojas de catálogo grande.
2. **Hero**: a oferta ou a promessa. Em promoção, lançamento e sazonal, é **guiado por imagem** (foto de produto ou campanha em largura total) com o Heading h1 logo abaixo; em fluxos comportamentais (carrinho, navegação, pós-compra) é texto direto.
3. **CTA primário** na primeira dobra.
4. **Vitrine**: Products ou SmartProducts, 2 a 4 itens, preço com "De/Por" quando há desconto e parcelamento em Text logo abaixo da grade.
5. **Prova social**: um bloco só, com dado real (nota média e número de avaliações, "mais vendido do mês", depoimento curto com nome). Sem dado real, pule.
6. **Objeções e garantias**: frete, troca, pagamento, segurança, atendimento, em Text pequeno.
7. **Rodapé**: Social, Menu (conta, trocas, ajuda), razão social/CNPJ/endereço, e a linha "Você recebe este email porque comprou ou se cadastrou na <Loja>". O descadastro o backend adiciona.

A ordem muda só em pós-compra e conteúdo, onde a utilidade vem antes da vitrine. `references/objectives.md` detalha por objetivo e por segmento.

## Fluxo

Siga os passos na ordem. Não pule o kit de marca nem o pré-voo: são eles que separam um email bonito e que converte de um email "de IA". **Regra dura: nenhum `document` é montado, e nenhum `create_email_template_from_builder_document` é chamado, sem o kit de marca completo no mínimo (passo 2) mostrado ao usuário.** Um email com logo de placeholder, paleta inventada ou fonte genérica não é um rascunho aceitável; é retrabalho.

### 0. Contexto do MCP

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. Na primeira vez na sessão, confira o catálogo (`get_email_template_builder_catalog`) **projetando só o resumo** no `return` (código em `references/mcp-workflow.md`); a resposta completa tem ~190 KB e estoura a tool. Se aparecer componente ou prop que não está em `references/components.md`, o catálogo manda; se aparecer um tipo que o validador não conhece, não o use até confirmar props e exemplo no catálogo.

### 1. Brief

Extraia do pedido (e pergunte só o que faltar e bloquear o trabalho):

- **Objetivo**: qual arquétipo em `references/objectives.md` (carrinho abandonado, boas-vindas, promoção, lançamento, recompra, reativação, pós-compra, newsletter).
- **Uma ação desejada**: a URL do CTA principal. Carrinho → a URL fixa do carrinho da loja (ex.: `https://loja.com/carrinho`), nunca `{{cartLink}}` (ver "Limitações verificadas" abaixo). Se o usuário não deu URL, use a página real mais específica que existir (coleção, produto ou a home de `websiteUrl`), registre como pendência na `description` do template e diga isso no relatório; não trave o trabalho por isso.
- **Audiência e gatilho**: quem recebe, em que momento, se é fluxo contínuo ou disparo único. Se for um segmento (Campeão, Fiel, Novo, Em risco, Hibernando), o ângulo muda: veja a tabela de segmentos em `references/objectives.md`.
- **Supressões**: quem não deve receber (comprou nos últimos N dias, reclamação aberta, já converteu o carrinho). Não é layout, mas um email promocional para quem acabou de comprar queima a base; registre na `description` e configure na campanha.
- **Oferta**: cupom (código, valor, validade), produto(s), prazo. Nunca invente cupom, preço, prazo ou benefício que o usuário não deu.
- **Produtos**: se o email mostra produtos, pergunte quais ou se pode escolher do feed (`list_product_feeds` → `list_product_feed_items`). Feed com menos de 3 itens reais, ou com itens de teste (imagem `placehold.co`, link `example.com`, título com "E2E"/"teste"), conta como feed inutilizável: avise o usuário e use `SmartProducts` ou peça os produtos.

Decida o que dá para decidir sozinho (tom, estrutura, assunto). Pergunte o que só o usuário sabe (código do cupom, link, data).

### 2. Kit de marca da loja

**Este passo é um portão, não uma sugestão.** O mínimo para desenhar é: (a) URL pública do logo em PNG ou JPG, conferida com uma requisição que devolva imagem (não HTML, não 404); (b) cor primária e cor de texto em hex, com contraste conferido; (c) a fonte do site e a pilha de fallback correspondente (seção "Tipografia" do kit); (d) home e link de atendimento. Se qualquer item faltar depois de olhar o que o usuário disse e o site, **pare e pergunte** antes de montar qualquer bloco, num único bloco de perguntas ("preciso do logo em PNG, da cor principal e da fonte que vocês usam; o site não me deu isso"). Nunca invente uma paleta, nunca use logo de placeholder ou o nome da loja em texto no lugar do logo, nunca deixe a fonte "no padrão" sem ter olhado a do site. Dentro do orquestrador, essas perguntas vão junto com as do portão 2, antes de produzir.

Procure um arquivo `adstart-brand-kit-<slug-da-loja>.md` na pasta de trabalho atual. Se existir, confira que os quatro itens mínimos estão preenchidos e use-o. Se não existir, monte um seguindo `assets/brand-kit-template.md`, nesta ordem de autoridade (o de cima vence o de baixo quando divergem):

1. O que o usuário disse sobre a marca (cores, logo, tom).
2. O site da loja (`websiteUrl`, via WebFetch ou browser): URL pública do logo **em PNG ou JPG** (SVG não renderiza no Gmail; procure `/logo.png`, `og:image`, `apple-touch-icon`, ou peça um PNG ao usuário), cor primária, cor de destaque (pode não haver), fundo, tipografia, jeito de falar (formal/informal, "você"/"tu", emoji ou não), redes sociais, links úteis (ajuda, trocas, rastreio, só os que existem).
3. Templates já publicados (`list_email_templates`, projetando só `name/subject/preheader` dos `status: "published"`, no máximo 10): servem de referência de assunto e voz, mas muitos são templates padrão da plataforma; quando contrariam o site (emoji, gírias), o site vence.
4. Fotos do feed (`list_product_feed_items`, 3 a 5 itens reais): fundo branco ou ambientado decide a grade e a cor de fundo dos blocos de produto. Pule se o feed for inutilizável.

Rodapé (CNPJ, endereço, trocas, horário): só o que o site ou o usuário informam. Loja sem endereço físico ou sem política de troca simplesmente não tem essas linhas.

Salve o kit no arquivo e mostre ao usuário em 6 linhas (logo com a URL, cor primária, cor de destaque, fonte e pilha, tom, assinatura) antes de montar o primeiro email da sessão, e espere o ok se houver interação; em execução sem interação, inclua as 6 linhas no relatório e marque o que foi inferido. Nas vezes seguintes, só use. Passe o kit ao validador no pré-voo (`--brand-kit`), que confere se o logo e as cores do document são os do kit.

**Voz.** O kit guarda o visual e os links; a voz completa (três traços, eixos, como fala de preço e erro, vocabulário, frases certas e erradas, emoji, exclamação, tratamento com gênero, assinatura por canal) fica em `voz-<slug>.md`, escrito pela skill `adstart-brand-voice` no formato de `../../shared/brand-voice.md`. Se ele existir, é a fonte da voz e a seção "Voz" do kit só aponta para ele. Se não existir, preencha a seção "Voz" do kit com o mínimo (tratamento, emoji, exclamação, assinatura, palavras da marca) pela mesma ordem de autoridade e diga ao usuário que `adstart-brand-voice` monta o guia completo; dentro do orquestrador ela roda antes das peças, então em geral o arquivo já estará lá.

### 3. Estrutura por objetivo

Abra `references/objectives.md` e siga a estrutura do arquétipo: ordem dos blocos, fórmula de assunto e preheader, CTA, componentes obrigatórios e armadilhas. A estrutura é o ponto de partida; adapte à oferta, não a ignore.

### 4. Montar o document

Monte o `EmailEditorDocument` com as regras de `references/components.md` (contrato, props, exemplos, aninhamento) e o visual de `references/design.md` (hierarquia, cores, espaçamento, mobile). Escreva o texto com o método de `../../shared/copywriting.md` (promessa → motivo → prova → ação, aberturas por arquétipo, prova e urgência com dado), na voz de `voz-<slug>.md`, e com `references/copy.md` para o que é do email (limites de assunto, preheader e h1, botão, texto de apoio, variáveis do builder). Comece a partir do exemplo mais próximo em `assets/examples/` e troque conteúdo, cores e links.

Regras que não se negociam:

- **Um CTA primário** por email, com a cor primária da marca, repetido no máximo uma vez no fim de emails longos. Links secundários vão em texto ou `Menu`, não em outro botão colorido.
- **Componente certo para cada coisa**: cupom → `Coupon`; produtos escolhidos → `Products` com snapshots do feed; recomendação por cliente → `SmartProducts`; redes sociais → `Social`; links de rodapé → `Menu`; lado a lado → `ColumnsContainer`. `Html` só quando nenhum componente resolve, e diga ao usuário que aquele bloco não é editável no editor visual.
- **Logo no topo** como `Image` clicável para a home da loja, largura 120 a 180, seguido da barra de benefícios quando a loja tem frete/troca/parcelamento definidos.
- **Promoção e lançamento pedem foto**: sem hero de produto ou campanha e sem vitrine com fotos do feed, um email promocional de loja não converte; se a loja não tem imagem pública utilizável, peça ao usuário antes de montar só com texto.
- **Sem rodapé de descadastro feito à mão**: o backend adiciona o footer de unsubscribe. Faça o seu rodapé (endereço, redes, links) acima dele, sem duplicar o "cancelar inscrição".
- **Personalização com cautela**: hoje o MCP não persiste `variables` (ver "Limitações verificadas"). Escreva emails que funcionam sem o nome; se usar `{{first_name}}`, a frase precisa continuar correta com o placeholder trocado pelo fallback que o usuário configurar no editor, e isso vai como pendência na `description`.
- **Nada inventado**: preço, cupom, prazo, frete e benefício só com dado real (do usuário ou do feed).

### 5. Pré-voo

Salve o document em arquivo e as variáveis em outro, e rode a partir da pasta da skill:

```bash
python3 scripts/validate_document.py document.json --variables variables.json --brand-kit adstart-brand-kit-<slug>.md
```

O script confere ids, aninhamento, props obrigatórias, limites, contraste, variáveis declaradas e, com `--brand-kit`, se o primeiro bloco é o logo do kit (URL igual), se nenhuma imagem é placeholder e se toda cor hex do document está no kit ou é neutra. Corrija tudo que ele apontar. Depois confira à mão o que script não vê:

- Assunto ≤ 45 caracteres, específico, sem CAIXA ALTA nem "!!!"; preheader complementa (não repete) o assunto.
- Todo link existe e aponta para onde o texto promete. Nenhuma URL contém `{{cartLink}}`.
- O email funciona só com texto (imagens bloqueadas): todo `Image` tem `alt`, e a mensagem principal está em `Heading`/`Text`, não dentro de um banner.
- Lendo no celular: nada depende de três colunas de texto; produtos em `two-columns` no máximo quando há descrição.
- Cores: só as do kit de marca mais neutros. Texto sobre fundo colorido passa contraste 4,5:1.
- Marca: logo do kit no topo (não o nome em texto), `fontFamily` de Heading e Text igual à pilha da seção "Tipografia" do kit, botões com a forma do site (`pill`/`rounded`/`rectangle`), e o email colocado ao lado do site da loja parece da mesma marca. Se não parece, volte ao kit, não ao document.
- Voz da loja, não da Adstart: tratamento, assinatura, emoji, exclamação e vocabulário conforme `voz-<slug>.md`; nenhuma palavra da lista "nunca escrever" de `../../shared/copywriting.md` ("lead", "ticket", "oportunidade", "clique aqui", "imperdível").
- Se a campanha tem outras peças (WhatsApp, SMS, push, popup): promessa, oferta, prazo, destino, tratamento e assinatura iguais às delas (`copywriting.md`, seção 10); o orquestrador confere no portão 3, mas a divergência se corrige aqui.
- Nenhuma afirmação sem dado: objeções (frete, troca, parcelamento) só se existem na loja; para uma loja sem isso, use o canal de atendimento real. Prova social só com número ou depoimento real.
- Entregabilidade: o email não é só imagem (há Heading e Text com a mensagem), tem menos de ~20 destinos de link e nenhum encurtador; a linha "por que você recebe" está no rodapé.
- `{{first_name}}` com `fallback` que caiba no mesmo lugar da frase (ver `references/copy.md`).

### 6. Criar na Adstart

Siga `references/mcp-workflow.md`. Em resumo:

1. `create_email_template_from_builder_document` com `name` (padrão `<Loja> | <Objetivo> | <Variante ou data>`), `subject`, `preheader`, `document`, `variables`, `locale: "pt-BR"` e uma `description` que registre o objetivo, a audiência e o que ainda depende de validação humana.
2. Guarde `emailMessageTemplateId` e o `html` devolvido. Se o usuário quiser ver, salve o HTML em arquivo e abra no browser.
3. Não crie campanha nem nó aqui. Devolva o `emailMessageTemplateId` para quem pediu (a jornada ou o usuário); quem monta o grafo é `adstart-journey-builder`. Se o usuário pedir a campanha e essa skill não estiver disponível, siga a seção 7 de `references/mcp-workflow.md` e nunca ative (`status: active`) sem pedido explícito.
4. Para corrigir um email já criado, use `update_email_template_from_builder_document` com o mesmo id, nunca crie um segundo template igual.

Relate ao usuário: id do template, assunto, preheader, lista dos blocos em uma linha cada, o que ficou como variável e o que precisa de decisão dele (cupom, data, produto). Templates nascem como rascunho; a publicação acontece na interface da Adstart.

## Limitações verificadas (backend, 16 out 2026)

Testadas criando templates reais pelo MCP. Releia `references/mcp-workflow.md` seção 8 antes de contornar.

- `{{cartLink}}` em qualquer URL de `Button` faz `create_email_template_from_builder_document` falhar com `BACKEND_UNAVAILABLE`, mesmo sendo o exemplo do catálogo. Use a URL fixa do carrinho da loja e registre na `description`: "trocar pelo link dinâmico do carrinho no editor". `{{cart_link}}` passa cru para o `href`, mas o envio substituí-lo não foi confirmado; não dependa disso.
- `variables` enviadas na criação são ignoradas (o template fica com `variables: []`); enviadas no `update_*`, o backend rejeita. `{{first_name}}` fica cru no HTML. Declare a personalização como pendência para o usuário configurar no editor, ou escreva sem o nome.
- Renderização confirmada: Heading, Text (inclusive `isHtml` com `<a style>`), Button, Image, Divider, Social (`custom-circle`), Menu, Coupon, Products (snapshot do feed) e SmartProducts (sai como bloco vazio, preenchido no envio). O renderer ignora `letterSpacing` em Heading. O footer de descadastro é adicionado sozinho.
- Não existe capability para apagar template de email nem para publicá-lo; tudo que você cria fica como rascunho na conta.

## Referências

- `references/mcp-workflow.md`: sequência exata de chamadas, formato de `variables`, produtos do feed, erros comuns do backend, e (seção 7, só sem a skill de jornada) campanha e nós.
- `references/components.md`: cada componente do builder com props, estilos, exemplo e quando usar.
- `references/objectives.md`: estrutura, assunto, CTA e armadilhas por tipo de email.
- `references/design.md`: sistema visual do email (grade de 600px, tipografia, cor, espaçamento, mobile, imagens).
- `references/copy.md`: o que é específico do email (onde a estrutura cai, limites de assunto, preheader e h1, botão, texto de apoio, variáveis do builder).
- `../../shared/copywriting.md`: método de copy comum a todos os canais; `../../shared/brand-voice.md`: formato de `voz-<slug>.md`, que `adstart-brand-voice` escreve.
- `assets/brand-kit-template.md`: modelo do kit de marca da loja (visual e links; a voz aponta para `voz-<slug>.md`).
- `assets/examples/`: documents completos e válidos por arquétipo.
- `scripts/validate_document.py`: validador local do document.
