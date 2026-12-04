# Email: a peça que converte

Quando ler: sempre que o pedido for criar, escrever, redesenhar, melhorar ou revisar um email, newsletter ou template de email da Adstart, mesmo que pareça só texto ("escreve um email de carrinho abandonado"). Leia o arquivo inteiro antes do primeiro email da conversa, mais o exemplo do arquétipo (seção 11). WhatsApp, SMS e push estão em `whatsapp-sms-push.md`.

Todo email de campanha é enviado **pela loja** para **o cliente dela**: marca da loja, voz da loja, uma ação. Três coisas em todo email: on-brand, otimizado para o objetivo, bonito. Cada bloco usa o componente certo do builder (cupom em `Coupon`, produtos em `Products` ou `SmartProducts`, nunca `Html` improvisado).

Este arquivo produz a peça (o template). Campanha, nós, esperas e decisões estão em `jornadas.md`. Se o email vem de uma jornada ou do calendário, ele chega como brief de mensagem (objetivo, segmento, oferta, prazo, supressões, mensagem central, posição no fluxo): use-o e não reinvente a oferta. Método de copy e voz comuns a todos os canais: `voz-e-copy.md`. Aqui fica só o que é do email.

## 1. Regras duras

- **Kit de marca antes de tudo.** Nenhum document é montado sem o kit mínimo (seção 3) mostrado ao usuário. Logo de placeholder, paleta inventada ou fonte "no padrão" é retrabalho, não rascunho.
- **Criar na Adstart só com pedido explícito.** Sem pedido, entregue a peça na conversa (assunto, preheader, blocos e textos; o document JSON se o usuário quiser) e ofereça criar. Com pedido, confirme nome, assunto e pendências antes da chamada.
- **Tudo nasce rascunho.** Não há capability para publicar nem para apagar template de email: cada criação fica na conta. Nada de "versões para comparar"; correção é `update_...` no mesmo id. O histórico de cada template fica em `list_email_template_versions`: dá para comparar com a versão anterior e restaurar (update com o `json` dela).
- **Nada inventado.** Preço, cupom, prazo, frete, parcelamento, benefício, prova social e URL de imagem só com dado real (usuário, `contexto-da-loja`, site, feed). Desconto acima do teto da seção 5 do contexto só com aprovação.
- **Nunca publicar o email nem ativar campanha**: os dois são na interface, pelo usuário (ver `jornadas.md`).

## 2. Fluxo

0. Catálogo do builder, uma vez por conversa, projetado (seção 6.1). Se o catálogo trouxer componente ou prop que este arquivo não cobre, o catálogo manda.
1. **Brief.** Pergunte só o que bloqueia; decida sozinho tom, estrutura e assunto.
   - Objetivo: arquétipo da seção 5.
   - Uma ação: a URL do CTA. Carrinho: URL fixa do carrinho da loja (`https://loja.com/carrinho`), nunca `{{cartLink}}`. Sem URL dada, use a página real mais específica (coleção, produto, home), registre a pendência na `description` e siga.
   - Audiência e gatilho: quem, quando, fluxo contínuo ou disparo único. Segmento muda o ângulo (5.13).
   - Supressões: registre na `description`; configure na campanha (`audiencias.md`, `jornadas.md`).
   - Oferta e produtos: código, valor, validade, prazo; quais produtos ou se pode escolher do feed (6.4). Código, link e data só o usuário sabe: pergunte.
2. **Kit de marca** (seção 3). Portão.
3. **Estrutura** do arquétipo (seção 5): ponto de partida, adapte à oferta.
4. **Montar o document** (seções 6 a 8), partindo do exemplo mais próximo da seção 11: troque conteúdo, cores, fonte e links pelo kit, mantenha a estrutura e os espaçamentos.
5. **Pré-voo** (seção 9): com sandbox Python, rode `scripts/validate_document.py` com o kit; sem sandbox, o checklist item a item. Para o usuário ver o email antes de criar, o `document` aprovado no pré-voo vira a prévia em `plano-html.md` (seção 3), num plano ou sozinho.
6. **Criar ou atualizar** (seção 10), só com pedido explícito, e relatar.

## 3. Kit de marca

É o kit que faz o email parecer da loja e não "de IA". Ele é montado na conversa, nesta ordem de autoridade (o de cima vence):

1. O que o usuário disse na conversa.
2. `contexto-da-loja`, seção 4 (logo, cores, fonte, botões, fotos, voz), 1 (site, canais), 5 (frete grátis, parcelamento, cupons, teto de desconto), 6 (atendimento, horário, trocas) e 3 (produtos proibidos em campanha).
3. O site, se a conversa tiver acesso à web. É aqui que o kit costuma ficar bom; o contexto em geral tem "verde" onde o email precisa de `#0F766E`:
   - **Logo**: a imagem do cabeçalho do site (o `<img>` dentro do header, com "logo" no `src`, `alt` ou `class`), `/logo.png`, a versão PNG do logo em `/assets` ou no CDN da plataforma. `og:image` costuma ser banner ou foto de produto, não o logo: só use se for de fato o logo. `apple-touch-icon` é o ícone quadrado, último recurso. Confira que a URL devolve imagem (não página, não 404) e se o logo é para fundo claro ou escuro.
   - **Cores**: no CSS, a cor de fundo do botão principal (vira a primária), a dos links, a do texto do corpo e dos títulos, o fundo da página e o das faixas. Hex, não nome de cor.
   - **Fonte**: `font-family` do `body` e dos títulos (`h1`, `h2`), e o peso e a caixa dos títulos.
   - **Forma**: `border-radius` do botão principal (acima de ~20 px é `pill`, de 4 a 20 é `rounded`, 0 a 3 é `rectangle`) e o alinhamento dominante.
   - **Fotos**: fundo branco ou ambientadas, e os links de ajuda, trocas, rastreio e redes que existem.
4. Templates publicados na Adstart (seção 10): referência de assunto e voz. Muitos são padrão da plataforma; quando contrariam contexto ou site, perdem.
5. Fotos do feed (3 a 5 itens reais): fundo branco ou ambientado decide a grade e o fundo dos blocos de produto.

**Mínimo para desenhar (o portão):** (a) URL pública do logo em **PNG ou JPG** (SVG não renderiza no Gmail), conferida; (b) primária, texto e fundo em hex, com o contraste do botão conferido; (c) fonte do site e pilha de reserva da mesma família; (d) home e link ou canal de atendimento.

Faltou algum: **pare e pergunte num bloco só** ("preciso do logo em PNG, da cor principal e da fonte; o contexto e o site não me deram isso"). Nunca troque o logo pelo nome da loja em texto, nunca invente paleta, nunca deixe a fonte "no padrão" sem ter olhado a do site. Se o usuário pedir para seguir sem responder, use o padrão (web-safe da família mais próxima, texto `#1F2937`), diga que é premissa e registre na `description`.

**O kit completo**, escrito na conversa antes do primeiro email (marque `(inferido)` no que deduziu; "não se aplica" no que a loja não tem):

```
Kit de marca: {Loja}
Logo: https://... (PNG, fundo claro) · largura 140 · para fundo escuro: https://... ou não se aplica
Cores: primária #... · destaque #... ou não se aplica · fundo #FFFFFF · fundo suave #... · texto #... · texto secundário #... · linha #...
Contraste: branco sobre a primária __:1 · texto sobre o fundo __:1 · secundário sobre o fundo __:1 (todos ≥ 4,5)
Fonte: títulos "..." / corpo "..." · pilha: ..., Helvetica, Arial, sans-serif · títulos em bold ou extrabold, caixa de frase
Forma: botão pill / rounded / rectangle · alinhamento centralizado ou à esquerda · fotos de fundo branco ou ambientadas → grade two-columns ou three-columns
Links: home · atendimento (WhatsApp ou ajuda) · trocas · minha conta · redes que existem
Rodapé: razão social, CNPJ, endereço, horário (só o que o contexto ou o site informam)
Voz: tratamento, emoji, exclamação, assinatura (seção 4 do contexto)
```

Mostre o kit e espere o ok; nas peças seguintes da conversa, só use. Se o kit trouxe algo que o contexto não tinha (hex, logo em PNG, fonte, forma do botão), ofereça devolver a seção 4 do contexto atualizada, como em `contexto.md`, seção 4: é o que faz o próximo email já sair certo. Com sandbox, salve o kit também como `kit.json` (`logo`, `colors` com todos os hex, `font` com a pilha, `button`) para o pré-voo.

| Papel de cor | Uso no email |
|---|---|
| Primária | botão, borda do cupom, ícones sociais custom, link inline |
| Destaque (opcional) | no máximo um elemento por email |
| Fundo / fundo suave | canvas / faixas de seção e container do cupom (o fundo suave pode ser a primária bem clara) |
| Texto / secundário | títulos e corpo / regras, benefícios, rodapé |
| Linha | Divider |

- **Tipografia**: a pilha vai em `fontFamily` de todo Heading e Text, fonte do site primeiro e web-safe da **mesma família** depois (`Manrope, Helvetica, Arial, sans-serif`; `Playfair Display, Georgia, serif`). Gmail e Outlook caem no fallback; Apple Mail e iOS mostram a da marca. A família decide o fallback: grotesca e geométrica → Helvetica, Arial; humanista → Verdana, Trebuchet MS; serifada → Georgia.
- **Forma**: botão como no site; alinhamento padrão do site.
- **Rodapé**: razão social, CNPJ, endereço e horário só se o contexto ou o site informam. Loja sem endereço ou sem política de troca não tem essas linhas.
- **Voz**: tratamento, emoji, exclamação, palavras, assinatura e voz por canal vêm da seção 4 do contexto, aplicadas como em `voz-e-copy.md`.

## 4. Anatomia de um email de loja que converte

Monte nesta ordem; tire o que não se aplica, nunca inverta:

1. **Cabeçalho**: logo clicável para a home; abaixo, **barra de benefícios** (frete grátis a partir de X, troca em N dias, parcelamento). Menu de 3 a 4 categorias só em catálogo grande.
2. **Hero**: a oferta ou promessa. Em promoção, lançamento e data sazonal, **guiado por imagem** em largura total com o h1 logo abaixo; em fluxo comportamental (carrinho, navegação, pós-compra), texto direto.
3. **CTA primário** na primeira dobra (~500 px: logo, título, um parágrafo, botão). A pessoa decide em 3 segundos.
4. **Vitrine**: 2 a 4 itens, "De/Por" quando há desconto, parcelamento em Text abaixo da grade.
5. **Prova social**: um bloco com dado real, ou nenhum.
6. **Objeções e garantias**: frete, troca, pagamento, atendimento, em Text pequeno.
7. **Rodapé**: Social, Menu, identificação da loja, "Você recebe este email porque comprou ou se cadastrou na [Loja]". O descadastro o backend adiciona.

Só em pós-compra e conteúdo a utilidade vem antes da vitrine.

## 5. Estrutura por objetivo

Formato: objetivo e métrica · assunto e preheader · blocos depois do logo · armadilhas. Assuntos são formatos; o texto final segue a voz da loja.

### 5.1 Carrinho abandonado
Fechar o pedido; clique e pedido em 24h. Assunto: lembrete sem culpa ("Seu carrinho está te esperando"; "Guardamos seus itens por 24h" só se for verdade). Preheader: tira uma objeção ("Frete grátis acima de R$ 199").
Blocos: benefícios → h1 "Seu carrinho ainda está aqui" → Text de 1 a 2 frases, tom de ajuda → SmartProducts `abandonedCart` (fallback `topSelling`), limit 3 → Button "Finalizar compra" para a URL fixa do carrinho → prova social real (do E2 em diante) → Text com objeções reais ou canal de atendimento.
Armadilhas: cupom no E1 ensina a abandonar (só no E2 ou E3, aprovado); "últimas unidades" sem dado.

### 5.2 Boas-vindas
Primeira compra; clique e compra em 7 dias. Assunto: promessa da marca, não "Bem-vindo". Preheader: o que ganha por ter entrado.
Blocos: benefícios → hero (se houver foto boa) → h1 promessa → Text: quem é a loja em 2 frases → Coupon + validade (se houver cupom) → Button "Conhecer a loja" ou "Usar meu cupom" → ColumnsContainer de 3 razões (h3 + Text) em faixa suave → h2 + SmartProducts `topSelling` (fallback `fallbackFeedTop`).
Armadilhas: história da empresa em 5 parágrafos; cupom não confirmado.

### 5.3 Promoção com cupom
Compra no prazo; uso do cupom e receita. Assunto: benefício + prazo ("15% off até domingo"). Preheader: o código ou a regra.
Blocos: benefícios → **hero Image 600** com `linkUrl` na coleção (obrigatório quando a loja tem foto) → h1 com a oferta em números → Text com o prazo real → Coupon → Text de regras (validade, mínimo, exclusões) → Button "Aproveitar a oferta" → h2 + Products (2 a 4) ou SmartProducts `offers` (fallback `topSelling`) + Text de parcelamento → prova social → Button repetido se ficou longo.
Armadilhas: prazo diferente entre assunto, corpo e regras; cor "de promoção" fora do kit; só texto quando há fotos; preço cheio para quem comprou há poucos dias.

### 5.4 Lançamento ou coleção
Visita e primeira venda do novo. Assunto: o novo nomeado ("Chegou: [coleção]"). Preheader: o diferencial em 6 palavras.
Blocos: hero do produto → h1 com o nome → Text: por que existe, 2 frases → Button "Ver a coleção" → Products `three-columns` ou `four-grid` + parcelamento → opcional ColumnsContainer 2 colunas (detalhe + material) → prova social se houver.
Armadilhas: mensagem só dentro do hero; descrição técnica longa; botão depois dos produtos.

### 5.5 Recompra e cross-sell
Nova compra ligada à anterior; pedidos em 14 dias. Assunto: ligado ao que comprou ("Para combinar com o que você já tem"; "Hora de repor" em operação de reposição, com ciclo real).
Blocos: h1 "Pra completar o que você escolheu" → Text que cita o pedido só com variável confiável → SmartProducts `similarToRecentlyViewed` (fallback `topSelling`) → Button "Ver sugestões".
Armadilhas: "você comprou X" sem dado; sugerir o mesmo produto (exceto consumível).

### 5.6 Reativação
Volta de quem sumiu; pedido em 30 dias. Assunto honesto e leve ("Muita coisa mudou por aqui"). Preheader: o incentivo, se houver.
Blocos: h1 "Faz tempo, né?" (na voz da loja) → Text com o que há de novo → Coupon com validade (opcional) → Button "Ver o que mudou" → SmartProducts `recentlyViewed` (fallback `topSelling`).
Armadilhas: culpa; cupom alto sem aprovação; nenhum motivo além do desconto.

### 5.7 Pós-compra
Confiança, uso e próximo passo; cliques e avaliações. Assunto útil, não promocional ("Como cuidar do seu [produto]").
Blocos: h1 com a utilidade → 2 a 3 Text curtos ou passos em colunas → Button de ação única (rastrear, avaliar, ver guia) → opcional h2 "Combina com o seu" + SmartProducts `similarToRecentlyViewed`, limit 2 → rodapé com atendimento em destaque.
Armadilhas: vender antes de ajudar; número ou prazo de pedido que o template não tem.

### 5.8 Newsletter ou conteúdo
Relacionamento e tráfego. Assunto: o tema mais forte; preheader: o segundo.
Blocos: Menu de categorias (opcional) → h1 do tema + Image + Text + Button "Ler mais" → ColumnsContainer 2 colunas com dois temas secundários (Image + h3 + Text com link) → Products ou SmartProducts `topSelling`.
Armadilhas: 6 seções de mesmo peso; botão em cada seção (os secundários são link em Text).

### 5.9 Navegação abandonada
Voltar à página; adição ao carrinho em 48 h. Mais leve que carrinho: sem urgência, sem cupom. Assunto de curiosidade ("Ainda pensando nisso?").
Blocos: benefícios → h1 "O que você viu continua por aqui" → Text de 1 frase → SmartProducts `recentlyViewed` (fallback `topSelling`) → Button "Ver de novo" → opcional h2 + `similarToRecentlyViewed` → Text com canal de dúvida.
Armadilhas: parecer vigilância ("vimos que você olhou"); mais de um por semana.

### 5.10 Outros
- **Volta ao estoque e queda de preço** (só com dado do feed ou da CDP): h1 com o fato → Products `single-column` (`showPriceComparison: true` na queda) → Button "Comprar agora" → garantia. Suprima quem já comprou o item.
- **Aniversário e fidelidade**: h1 de reconhecimento → 2 frases sem bajulação → Coupon com validade → Button "Escolher meu presente" → `similarToRecentlyViewed`. Benefício nunca menor que a última promoção pública; só com o campo preenchido.
- **Datas sazonais**: aquecimento (sem preço), abertura, lembrete, última chamada, um template cada. Hero obrigatório; assunto nomeia data e benefício. Vitrine em até 3 grupos (h2 + Products de 2 a 4). **Prazo de entrega para chegar antes da data** em Text perto do CTA. Suprima quem comprou na abertura. Calendário em `calendario-e-ofertas.md`.

### 5.11 Supressões e frequência
- Promoção: sem quem comprou nos últimos 7 dias e quem tem reclamação ou troca aberta; 7 dias entre promoções para a mesma audiência (`calendario-e-ofertas.md`, seção 10).
- Carrinho e navegação: sai ao comprar (`isCustomerPlacedOrder`) ou ao fechar o carrinho (`customerCartIsOpen`); um fluxo comportamental por pessoa por vez.
- Reativação: um ciclo por trimestre; dois ciclos sem reação, sai da base promocional.
- Total: 2 a 3 emails por pessoa por semana, contando fluxos (ou o que a seção 5 do contexto disser).

### 5.12 Fluxos com mais de um email
Um template por email, nomeado com a posição (`[Loja] | Carrinho abandonado | E3 (72h)`). Os tempos abaixo são o padrão; o tipo de operação e o dado da loja mudam o quando (`estrategia.md`, seção 8.1), e o nome do template segue o tempo real.
- Carrinho: E1 1h lembrete + itens, sem cupom · E2 24h objeções + itens (só sem WhatsApp; com WhatsApp, o 2º toque é ele) · E3 72h objeção + incentivo aprovado + prazo real.
- Navegação: E1 4h o que viu + parecidos · E2 opcional D+2 prova social + objeções, sem cupom (com app, push no lugar).
- Boas-vindas: E1 imediato promessa + prova + entrada (+ cupom, se a captura prometeu) · E2 D+2 mais vendidos + razões para confiar · E3 D+5 incentivo com prazo (se não foi no E1) ou lembrete do cupom.
- Pós-compra: E1 dia seguinte à entrega, como usar · E2 entrega + 7, avaliação + 2 complementos leves, sem oferta.

### 5.13 Ângulo por segmento
Mesmo layout; assunto, primeira frase e oferta mudam (ofertas dentro da seção 5 do contexto).

| Segmento | Ângulo | Oferta | Vitrine |
|---|---|---|---|
| Campeão | reconhecimento, acesso antecipado | benefício exclusivo, não desconto alto | `similarToRecentlyViewed` |
| Fiel | continuidade, complemento | frete, brinde, parcelamento | `similarToRecentlyViewed` |
| Novo | confiança, 1ª recompra | cupom de 2ª compra moderado | `topSelling` |
| Em risco | lembrar o valor, tirar atrito | desconto claro, prazo curto | `recentlyViewed` |
| Hibernando | novidade real | incentivo maior com validade | `offers` |

## 6. O EmailEditorDocument e os componentes

### 6.1 Catálogo

A resposta completa tem ~190 KB e estoura a ferramenta. Projete sempre (no `execute`, ver `mcp.md`):

```js
const c = await tools.call_tool({ capabilityId: "get_email_template_builder_catalog", input: {} });
return { contract: c.documentContract, components: c.components.map(x => ({ type: x.type, required: x.requiredProps, optional: x.optionalProps, notes: x.notes })) };
// detalhe de um tipo: input: { componentType: "Coupon", detailLevel: "full" } e return c.components
```

`componentType` aceita Text, Heading, Button, Image, Divider, ColumnsContainer, Html, Menu, Social, Products, SmartProducts, Coupon. O detalhe de SmartProducts às vezes falha e o de Products pode voltar genérico: use 6.3 (a criação com os dois funciona). O `jsonSchema` lista `Countdown`, mas o catálogo não o documenta e nenhuma capability gera o `imageToken` que ele exige: **não use**; prazo vai em Heading ou Text.

### 6.2 Contrato

- `root` é `{ "type": "EmailLayout", "data": { "childrenIds": [...] } }`; a lista dá a ordem dos blocos de primeiro nível e não pode ser vazia.
- Cada bloco: `document[id] = { type, data: { props, style } }`. Ids legíveis (`hero`, `cta`, `prod-grid`).
- **Todo id citado em `childrenIds` (do root ou de `columns[].childrenIds`) precisa existir**; senão o backend rejeita.
- **Um pai por bloco.** Para repetir um bloco, duplique com outro id. Bloco não citado é órfão e ignorado: remova.
- Ao menos um bloco de conteúdo além do footer do backend. Fundo é por bloco (`style.backgroundColor`), não no root.
- `data.style` de qualquer bloco: `padding` (`{ top, right, bottom, left }` em px), `backgroundColor` e `color` (hex), `fontFamily`, `fontSize`, `fontWeight` (`"bold"`, 400 a 800), `lineHeight`, `letterSpacing`, `textAlign` (Button só left, center, right). `data.deviceVisibility: { "desktop": true, "mobile": false }` esconde num dispositivo; use só se uma grade fica ruim no celular.

| Finalidade | Componente |
|---|---|
| Logo, banner, foto avulsa | Image |
| Promessa, título de seção | Heading |
| Parágrafo, regras, endereço | Text |
| A ação | Button (um primário) |
| Código promocional | Coupon, sempre |
| Produtos escolhidos, campanha pontual | Products |
| Carrinho, recomendação por pessoa, fluxo contínuo | SmartProducts |
| Lado a lado | ColumnsContainer |
| Links de rodapé ou categorias | Menu |
| Redes | Social |
| Separar o rodapé | Divider |
| O que nada resolve | Html, avisando |

### 6.3 Props essenciais

**Heading**: `text` (obrigatória), `level` (`h1`, `h2`, `h3`). Um h1 (a promessa); h2 abre seção; h3 em card. Uma linha, no máximo duas. `letterSpacing` é ignorado.

**Text**: `text` (obrigatória), `isHtml` (true só para fragmento com as tags a, strong, em, br; sem ele, as tags aparecem cruas), `markdown` (o renderer preserva como texto). Um Text por parágrafo. Nunca tag img (use Image). Estilo inline no link é aceito, mas não dependa dele para a cor.

```json
{ "text": "Dúvidas? <a href=\"https://wa.me/5511999999999\">Fale com a gente no WhatsApp</a>.", "isHtml": true }
```

**Button**: `text` e `url` (obrigatórias; `https://`), `buttonBackgroundColor`, `buttonTextColor`, `buttonStyle` (`rectangle`, `pill`, `rounded`), `size` (`x-small`, `small`, `medium`, `large`), `fullWidth`. `fullWidth: true` em email de um CTA (carrinho, promoção); largura automática em conteúdo. `pill` sai com raio 999 px, `rounded` com 8. UTMs só se o usuário pedir.

**Image**: `url` (obrigatória, pública, PNG ou JPG), `alt`, `linkUrl`, `width` (px, até 600), `openInNewTab`. Sem imagem real, não há Image.

**Divider**: `lineColor` (linha do kit), `lineHeight` (1). Antes do rodapé e no máximo um entre seções; espaço separa melhor.

**ColumnsContainer**: `columnsCount` (2, 3, 4), `columns` com **sempre 4 itens**, `fixedWidths` com **sempre 4 posições**, `columnsGap`, `contentAlignment` (opcional, sem valores documentados). Filhos: Text, Heading, Button, Image, Divider, Html, Menu, Social, Coupon, ColumnsContainer; **Products e SmartProducts não entram**. Empilha no celular; em 3 ou 4 colunas, 1 a 2 linhas por coluna.

```json
{ "type": "ColumnsContainer", "data": { "props": { "columnsCount": 3, "columnsGap": 16, "fixedWidths": [33, 33, 34, null], "columns": [ { "childrenIds": ["b1-t", "b1-x"] }, { "childrenIds": ["b2-t", "b2-x"] }, { "childrenIds": ["b3-t", "b3-x"] }, { "childrenIds": [] } ] }, "style": { "backgroundColor": "#F0FDF9", "padding": { "top": 24, "right": 24, "bottom": 24, "left": 24 } } } }
```

Duas colunas: `[50, 50, null, null]`; imagem e texto: `[40, 60, null, null]`.

**Coupon**: `code` (obrigatória, sem espaço), `url` (onde o cupom se aplica), `openInNewTab`, `showCopyIcon`. Estilo: `backgroundColor` (container), `boxBackgroundColor` (caixa), `borderStyle` (`solid`, `dashed`, `dotted`, `none`), `color`, `fontSize`, `fontWeight`, `letterSpacing`. Padrão: caixa branca, borda `dashed` na primária (`solid` em marca sóbria), código 24 a 28 px, 700, `letterSpacing` 2, container no fundo suave, `showCopyIcon: true`. Abaixo, Text 12 a 13 px com validade e regras. Um por email.

**Products**: `mode: "fixed"`, `layout` (`single-column`, `two-columns`, `three-columns`, `four-grid`), `feedId` (real), `selectedProductIds`, `selectedProducts`, todos obrigatórios. `template` opcional, só com `buttonLabel` e `visibility` (`showImage`, `showTitle`, `showPrice`, `showPriceComparison`, `showButton`); `titleStyle`, `priceStyle` e `buttonStyle` não têm shape publicado.
- O renderer não consulta o feed: snapshot com `itemId`, `title`, `imageLink`, `link`, `priceAmount`, `priceCurrency` (mais `description`, `salePriceAmount`, `salePriceCurrency`, `salePriceEffectiveDate`).
- `selectedProductIds` igual, **na mesma ordem**, aos `itemId`.
- Até 4 por bloco (para mais, dois blocos com h2 entre eles). 1 item `single-column`, 2 `two-columns`, 3 `three-columns`, 4 `four-grid` (ou `two-columns` com títulos acima de ~40 caracteres).
- `salePriceAmount` menor que `priceAmount` mostra "De/Por"; `showPriceComparison: false` esconde.

**SmartProducts**: `model`, `fallbackModel`, `placement`, `limit`, `layout` (sem `four-grid`), obrigatórios; `template` opcional.

| `model` | Quando |
|---|---|
| `abandonedCart` | itens do carrinho da pessoa |
| `recentlyViewed` | navegou e não comprou; reativação leve |
| `similarToRecentlyViewed` | cross-sell, pós-compra, Campeão, Fiel |
| `topSelling` | boas-vindas, newsletter, sem sinal individual |
| `offers` | produtos em oferta |
| `fallbackFeedTop` | último recurso |

`fallbackModel` só `topSelling`, `offers` ou `fallbackFeedTop`. `placement`: string curta e estável (`"cart-items"`), usada em métricas. `limit` 2 a 4; padrão `three-columns` com 3, `two-columns` se a amostra do feed tiver títulos longos. O HTML salvo traz o bloco vazio; o envio preenche por pessoa (avise que o preview não mostra). SmartProducts em fluxo contínuo; Products em campanha pontual.

**Social**: `items` (`{ network, url, color? }`), `theme` (`circle`, `circle-black`, `circle-white`, `custom-circle`, `square`, `square-black`, `custom-square`, `round`, `round-black`, `custom-rounded`), `iconSize`, `iconSpacing`. `color` só nos `custom-*` (a primária em todos fica mais limpo). Redes comuns: instagram, facebook, whatsapp, tiktok, youtube, x, linkedin, pinterest, telegram, email (lista completa no catálogo). Só as que a loja tem; 2 a 4 ícones de 28 a 32 px.

**Menu**: `items` (até 5 `{ label, url }`). Rodapé: conta, trocas, ajuda. Cabeçalho: categorias, só em newsletter ou catálogo grande. Nunca como CTA.

**Html**: `contents` sem doctype, html, head, body, script ou style; só tabela e estilo inline. Não é editável no editor visual: último recurso, e avise.

### 6.4 Produtos do feed

Produtos-herói por objetivo e segmento em `catalogo-e-cdp.md`.

```js
const feeds = await tools.call_tool({ capabilityId: "list_product_feeds", input: {} });
const feed = feeds.productFeeds.find(f => f.status === "active");
const page = await tools.call_tool({ capabilityId: "list_product_feed_items", input: { feedId: feed.id, search: "{termo}", page: 1, recordsPerPage: 20 } });
const keep = ["itemId","title","description","imageLink","link","priceAmount","priceCurrency","salePriceAmount","salePriceCurrency","salePriceEffectiveDate"];
return { feedId: feed.id, items: page.items.map(i => Object.fromEntries(keep.map(k => [k, i[k]]))) };
```

- Até 20 itens por chamada, só os campos usados; `get_product_feed_item` traz um. Confira estoque (`list_product_inventory`) e os proibidos da seção 3 do contexto.
- Sem herói definido pelo usuário: os mais vendidos dos últimos 30 dias (`list_product_recommendation_sales_performance`, por unidades) em estoque, achados no feed pelo nome (`catalogo-e-cdp.md`, A1).
- **Feed inutilizável** (vazio, menos de 3 itens reais, ou itens de teste: imagem `placehold.co`, link `example.com`, "E2E" ou "teste" no título): não monte Products com isso. Diga o que o feed tem; use SmartProducts se fizer sentido, ou peça os produtos (nome, link, imagem, preço) e monte Image + Text + link por produto.

### 6.5 Variáveis de personalização

Placeholders em chaves duplas em Text, Heading, `subject` e `preheader`. Shape que a plataforma usa:

```json
[
  { "type": "firstName", "order": 1, "example": "Maria", "fallback": "Oi", "metadata": null },
  { "type": "cdp", "order": 2, "example": "Vestidos", "fallback": "sua categoria favorita", "metadata": { "fieldApiName": "favorite_category" } }
]
```

- `{{first_name}}` corresponde a `firstName`. Outros tipos vistos: `fullName`, `lastName`, `email`; fora disso, copie o shape de um template existente (`list_email_templates` devolve `variables`).
- **Variável `cdp` sem `metadata.fieldApiName` é rejeitada.** Só campo que o usuário confirmou existir e estar preenchido (`catalogo-e-cdp.md`). Use para acertar produto, tamanho e momento, não para "mostrar que sabe".
- `fallback` cabe no lugar do placeholder: "{{first_name}}, separamos tudo" com "Oi" vira "Oi, separamos tudo". Nunca `fallback: null` com o nome no início da frase.
- **Pelo MCP, `variables` não persiste** (seção 12). Escreva emails que funcionam sem o nome. Se usar, só com o usuário aceitando configurar no editor, e registre na `description` quais variáveis.
- Produto vem do componente, não do texto: nada de "o {produto} azul que você deixou" se o template não sabe qual é.

## 7. Design

Um email bonito é calmo: poucas cores, hierarquia clara, muito espaço, um ponto de ação. O feio tem cinco cores, três botões, texto colado na borda e tudo dentro de um banner.

**Grade e ritmo**
- Canvas de 600 px; `padding` lateral 24 em todo bloco (32 em marca editorial; 0 só no hero).
- Ritmo em múltiplos de 8: 8 entre título e parágrafo, 16 até o botão, 24 a 32 entre seções, 40 antes do rodapé. Use o `padding` dos blocos; nunca Text vazio como espaçador.
- Um alinhamento por email: centralizado em curto e promocional; à esquerda em conteúdo e marca sóbria (botão pode ficar centralizado).
- No máximo duas faixas coloridas além do rodapé (hero, cupom, benefícios).

**Tipografia**
- h1 28 a 32, peso 700 a 800; h2 22 a 24, 700; h3 18 (16 em coluna); corpo 15 a 16, `lineHeight` 24; pequeno 12 a 13, `lineHeight` 18, cor secundária.
- Títulos até ~45 caracteres, caixa de frase. Nunca `justify` nem itálico como estilo de bloco.

**Cor**
- Só o kit mais neutros: ~80% neutros, 15% primária (botão, cupom, ícones), 5% destaque. Se tudo é primário, nada é.
- Escuro do kit sobre claro (não preto puro); branco sobre a primária. Fundo escuro no email inteiro só se a marca é assim e as fotos combinam.
- **Contraste ≥ 4,5:1** (3:1 a partir de 24 px) em todo texto sobre fundo, inclusive botão e texto secundário. Fórmula WCAG de luminância relativa; com sandbox Python, calcule. Se falhar, escureça o fundo ou use texto branco.
- Sem gradiente, sombra ou transparência. O renderer força `color-scheme: light only`.

**Botões e cupom**
- Um botão primário: primária + branco, `size: large` (toque ≥ 44 px), `padding` 16 em cima e 24 embaixo, forma do site.
- Repetir só no fim de emails com mais de 3 seções: mesmo texto, cor e URL.
- Ação secundária é link em Text. Se precisar de dois botões ("Ver masculino" e "Ver feminino"), lado a lado em colunas, um na primária e o outro em neutro escuro.

**Imagens**
- Logo PNG ou JPG até 100 KB, `width` 120 a 180, `linkUrl` na home, `padding` 24 em cima e 8 embaixo. Logo claro só em faixa escura.
- Hero 600 px, 2:1 ou 3:2, até 200 KB, foto real da marca; nunca banco genérico, nunca a mensagem só dentro da imagem.
- Produto avulso 280 a 400 px ao lado de texto, 600 sozinho, `linkUrl` no produto. Ícones de benefício 40 a 48 px na primária; sem ícone da marca, só h3 + Text.
- `alt` em todo Image (nome da loja, o que o hero mostra, nome do produto).
- **Promoção e lançamento pedem foto.** Sem imagem pública utilizável, peça antes de montar só com texto.

**Celular e imagens bloqueadas**
- Metade das aberturas é no celular (~360 px). Products com descrição em `two-columns`; `three-columns` só com títulos curtos; `four-grid` só com títulos de até 3 palavras.
- Teste: tire todas as Image. Heading, Text e Button ainda dizem o que o email promete?

**Blocos de loja**
- **Barra de benefícios**: Text 12 a 13 px, secundária, centralizado, itens com " · " ("Frete grátis acima de R$ 199 · Troca em 30 dias · Até 6x sem juros"). Só benefícios reais (seções 5 e 6 do contexto).
- **Preço**: o card é a fonte. Abaixo da grade, Text 12 px com parcelamento e limite de frete. Nunca preço no corpo.
- **Prova social**: h3 "4,8 de 5 em 2.340 avaliações" + 1 frase; ou depoimento em Text 15 px + "Nome S., cidade" em 13 px, em faixa suave; ou 3 depoimentos em colunas; ou h2 "Os mais vendidos do mês" sobre `topSelling`.
- **Selo de confiança**: Text 12 px perto do CTA ("Compra segura · Entrega rastreada"), sem imagem de cadeado.
- **Rodapé**: Divider → Social → Menu (até 4: conta, pedidos, trocas, ajuda) → Text 12 px com razão social, CNPJ, endereço e atendimento (o que existir) → Text 12 px "Você recebe este email porque...". Cinza médio, centralizado. Sem descadastro manual.

**Entregabilidade**
- Nunca só imagem: a mensagem inteira em Heading e Text (pelo menos ~200 caracteres).
- Menos de ~20 destinos de link (um por produto da vitrine). Sem encurtador; domínios só da loja, redes e WhatsApp.
- Preheader preenchido; rodapé com identificação e "por que você recebe".

## 8. Texto do email

Método, voz e lista do que nunca escrever: `voz-e-copy.md`. Onde cada elemento cai:

| Elemento | No email |
|---|---|
| Promessa | assunto e h1 |
| Motivo | preheader e primeiro Text |
| Prova | um bloco, depois da vitrine |
| Ação | um Button na primeira dobra |
| Apoio | Text pequeno após o botão: frete, troca, parcelamento, prazo do cupom, atendimento |

- **Assunto**: até 45 caracteres, um gancho, específico. Sem caixa alta, "!!!", "GRÁTIS", "URGENTE", cifrão repetido; emoji nunca no assunto. `{{first_name}}` funciona em lembrete e reativação; em promoção soa forçado.
- **Preheader**: 40 a 90 caracteres, a segunda informação (código, prazo, objeção). Nunca repete o assunto, nunca "Visualize no navegador", nunca vazio.
- **h1**: a promessa em até 8 palavras, caixa de frase, sem ponto final, nunca "Olá!". Promoção: número + escopo. Carrinho: estado + convite. Lançamento: o nome.
- **Corpo**: 1 a 3 parágrafos curtos antes do CTA, uma ideia cada, frases de até 20 palavras. Por que recebo → o que ganho → o que fazer. Voz ativa, presente. Números, não adjetivos ("entrega em 2 dias para SP"). Assinatura do contexto no fim, se a voz da loja a prevê.
- **CTA**: infinitivo + objeto, 2 a 4 palavras ("Finalizar compra", "Usar meu cupom", "Rastrear pedido"); diz o que acontece ao clicar ("Quero!" não). Mesma ação do assunto.
- **Apoio**: só o que a loja oferece; sem política de troca, use o canal de atendimento.

## 9. Pré-voo: checklist antes de criar ou atualizar

Aplique ao document antes de chamar o MCP e antes de mostrar a peça como pronta. **Bloqueio**: impede a criação ou quebra o email, corrija sempre. **Aviso**: quase sempre erro, corrija ou justifique.

**Com sandbox Python, rode sempre o validador** que vem na skill (só biblioteca padrão), com o document e o kit salvos em arquivo:

```bash
python3 scripts/validate_document.py document.json --brand-kit kit.json
```

Ele confere estrutura, ids, props, limites de cada componente, contraste, imagens placeholder ou SVG, `{{cartLink}}`, descadastro manual, cupom fora do Coupon e, com o kit, se o primeiro bloco é o logo do kit, se toda cor está no kit ou é neutra, se a fonte de Heading e Text é a pilha do kit e se o botão tem a forma do site. Corrija até zerar os erros e diga quantos avisos ficaram e por quê. Depois, os itens "À mão" abaixo, que o script não vê. Sem sandbox, percorra o checklist inteiro, item a item.

**Estrutura (bloqueio)**
- [ ] `root.type` é `EmailLayout`; `root.data.childrenIds` não vazio.
- [ ] Todo id de `childrenIds` e `columns[].childrenIds` existe; nenhum id com dois pais.
- [ ] Todo `type` é um dos 12 do catálogo; nenhum `Countdown`.
- [ ] Props obrigatórias preenchidas (Heading e Text `text`; Button `text`, `url`; Image `url`; Html `contents`; Menu e Social `items`; Coupon `code`; ColumnsContainer `columnsCount`, `columns`, `fixedWidths`; Products e SmartProducts as listadas em 6.3).
- [ ] `style.padding` é objeto `{ top, right, bottom, left }`.

**Componentes (bloqueio)**
- [ ] Heading `level` em h1, h2, h3. Text sem tag img.
- [ ] Button: `url` `https://`; `buttonStyle` e `size` válidos.
- [ ] Image e `linkUrl` `https://` públicas; nenhuma `placehold.co`, `placeholder.com`, `dummyimage`, `picsum.photos`, `example.com` nem `.svg`.
- [ ] ColumnsContainer: `columnsCount` 2 a 4; `columns` e `fixedWidths` com 4 posições; sem Products ou SmartProducts dentro.
- [ ] Html sem doctype, html, head, body, script, style.
- [ ] Menu até 5 itens com `label` e `url`. Social com `theme` e `network` válidos.
- [ ] Coupon com `borderStyle` válido.
- [ ] Products: `mode: "fixed"`, layout válido, até 4 itens, ids na ordem dos `itemId`, snapshots completos, `feedId` real.
- [ ] SmartProducts: `model` e `fallbackModel` válidos, layout sem `four-grid`, `placement` não vazio.
- [ ] **Nenhuma URL com `{{cartLink}}`** (derruba a criação) nem `{{cart_link}}` (substituição não confirmada).
- [ ] Variável `cdp` com `metadata.fieldApiName`.

**Marca (bloqueio)**
- [ ] Primeiro bloco é a Image do logo do kit (mesma URL), não o nome em texto.
- [ ] Toda cor hex está no kit ou é neutra (cinza, branco, preto); ao menos uma cor do kit aparece.
- [ ] Contraste ≥ 4,5:1 (3:1 a partir de 24 px) em Text, Heading e Coupon com `color` sobre `backgroundColor`, e no texto do botão sobre `buttonBackgroundColor`.
- [ ] `fontFamily` de Heading e Text igual à pilha do kit; botões com a forma do site.
- [ ] Ao lado do site, parece a mesma marca. Se não, volte ao kit, não ao document.

**Conversão (aviso)**
- [ ] Um h1. Entre um e dois Button, ambos com a mesma URL e a primária; texto até 4 palavras, sem markdown.
- [ ] No máximo um Coupon; nenhum código de cupom solto em Text.
- [ ] Todo Image com `alt` e `width` até 600.
- [ ] Títulos até ~45 caracteres; Text até ~600 (quebre).
- [ ] Products: `salePriceAmount` menor que `priceAmount`; `single-column` só com 1 item; títulos longos em `two-columns`. SmartProducts `limit` 2 a 4.
- [ ] Social com 2 a 4 ícones; `color` só em `custom-*`.
- [ ] Nenhum Html que um componente resolveria; nenhum bloco órfão.
- [ ] Promoção e lançamento com hero e vitrine com foto.

**Entregabilidade e texto (aviso)**
- [ ] ~200 caracteres de texto ou mais quando há imagens; menos de ~20 destinos de link.
- [ ] "Você recebe este email porque..." no rodapé; nenhum descadastro manual ("descadastrar", "cancelar inscrição").
- [ ] Frete, troca, parcelamento ou entrega mencionados, se a loja os tem.
- [ ] Sem "!!", "clique aqui", "imperdível", "não perca", "urgente", "corra"; sem "lead", "ticket", "oportunidade", "workflow", "régua" no texto ao cliente.
- [ ] HTML em Text só com `isHtml: true`.

**À mão**
- [ ] Assunto ≤ 45, preheader 40 a 90 sem repetir o assunto, h1 ≤ 8 palavras.
- [ ] Todo link existe e leva aonde o texto promete.
- [ ] Prazo, valor e código iguais no assunto, corpo, cupom e regras.
- [ ] Nenhuma afirmação sem dado; urgência só com data.
- [ ] Com `{{first_name}}`, a frase funciona com o fallback e a pendência está na `description`.
- [ ] Tratamento, emoji, exclamação, assinatura e palavras conforme a voz do contexto.
- [ ] Peças da mesma campanha (WhatsApp, SMS, push, popup) com promessa, oferta, prazo, destino, tratamento e assinatura iguais.
- [ ] Supressões e pendências na `description`.

## 10. Criar e atualizar na Adstart

Só com pedido explícito. Antes, veja o que existe (duplicata e referência de voz). Para ler o **corpo** de um email publicado (voz real, estrutura que já converte, blocos a reaproveitar), `get_email_template` traz `html` e `json`: devolva só o texto, sem tags, cortado em ~1.500 caracteres.

```js
const r = await tools.call_tool({ capabilityId: "list_email_templates", input: {} });
const all = r.emailMessageTemplates || [];
const pub = all.filter(t => t.status === "published");
return { total: all.length, published: pub.length, sample: pub.slice(0, 10).map(t => ({ id: t.id, name: t.name, subject: t.subject, preheader: t.preheader, variables: t.variables })) };
```

```js
const document = { /* document que passou no pré-voo */ };
const res = await tools.call_tool({ capabilityId: "create_email_template_from_builder_document", input: {
  name: "{Loja} | Carrinho abandonado | E1 (1h)",
  subject: "Seu carrinho está te esperando",
  preheader: "Frete grátis acima de R$ 199 e troca em 30 dias",
  description: "Objetivo: recuperar carrinho. Audiência: gatilho de carrinho, 1h; sai ao comprar. Pendências: trocar a URL do botão pelo link dinâmico do carrinho no editor.",
  document, locale: "pt-BR"
}});
return { id: res.emailMessageTemplateId, htmlLength: res.html.length, htmlHead: res.html.slice(0, 400) };
```

- Sem `variables` (é ignorado). Nome: `[Loja] | [Objetivo] | [Variante, posição ou data]`.
- `description`: objetivo, audiência, supressões e tudo que depende de validação humana (cupom, URL provisória, variável a configurar, premissas do kit).
- O backend valida, acrescenta o footer de descadastro no `locale`, renderiza e salva json e html. Se o usuário quer ver o email, devolva `res.html` nessa mesma chamada e entregue como arquivo `.html` para baixar. Dentro de um plano, `res.html` vai para o `preview_html` da peça e a página do plano é gerada de novo (`plano-html.md`, seção 4).
- `BACKEND_UNAVAILABLE` dizendo que "ações já iniciadas podem ter sido concluídas": liste os templates filtrando pelo `name` antes de repetir.

Atualizar: document completo (não é patch), sem `variables` (o backend rejeita no update). Template criado pela skill: parta do `json` atual (`get_email_template`), não de memória. Template feito no editor antigo (`json` sem `root`): o update pelo builder troca a estrutura inteira; avise antes. Se `alreadyUsedOnActiveCampaign` for true, o update muda o que a automação manda a partir de agora: diga isso na confirmação.

Restaurar uma versão ("volta o email de ontem"): `list_email_template_versions`, mostre data, assunto e diferença de cada uma, e com o ok faça o update com o `json`, `subject` e `preheader` da escolhida.

```js
return await tools.call_tool({ capabilityId: "update_email_template_from_builder_document", input: { emailMessageTemplateId: "ID", document, subject: "...", preheader: "...", locale: "pt-BR" } });
```

Relato: id, assunto, preheader, blocos em uma linha cada, pendências e decisões do usuário (cupom, data, produto, URL). Diga que nasce rascunho, que a publicação é na interface da Adstart, que SmartProducts aparece vazio no preview e que a campanha é o passo seguinte (`jornadas.md`). Não crie campanha nem nó aqui.

## 11. Exemplos

Comece sempre do exemplo do arquétipo e troque conteúdo, cores, fonte, logo e links pelo kit; a estrutura e os espaçamentos deles já passam no pré-voo. Todos usam a mesma loja fictícia com marcadores (`{Loja}`, `{site}`) e o kit de exemplo abaixo; ids de feed e produto são ilustrativos (troque pelos de `list_product_feeds` e do feed).

| Arquivo | Arquétipo | O que mostra |
|---|---|---|
| este arquivo, abaixo | carrinho abandonado, E1 | SmartProducts `abandonedCart`, botão para a URL fixa do carrinho, objeções com link inline, rodapé completo |
| `references/email-exemplo-promocao.json` | promoção com cupom (serve de base para lançamento e datas) | hero 600, Coupon com regras, Products com snapshots, parcelamento, CTA repetido |
| `references/email-exemplo-boas-vindas.json` | boas-vindas, E1 | hero, ColumnsContainer de 3 razões em faixa suave, SmartProducts `topSelling` |
| `references/email-exemplo-navegacao.json` | navegação abandonada, E1 | SmartProducts `recentlyViewed` e `similarToRecentlyViewed`, sem cupom, tom leve |

Exemplo com marcadores e cores de exemplo (troque tudo pelo kit da seção 3). Kit: primária `#0F766E`, texto `#1F2937`, corpo `#374151`, secundário `#6B7280`, linha `#E5E7EB`, Manrope, botão `pill`. Sem `{{first_name}}`, porque `variables` não persiste. Passa no pré-voo.

```json
{
  "root": { "type": "EmailLayout", "data": { "childrenIds": ["logo", "benefits", "title", "intro", "cart-items", "cta", "objections", "f-divider", "f-social", "f-menu", "f-why"] } },
  "logo": { "type": "Image", "data": { "props": { "url": "https://cdn.{site}/logo.png", "alt": "{Loja}", "linkUrl": "https://{site}", "width": 140 }, "style": { "textAlign": "center", "padding": { "top": 28, "right": 24, "bottom": 8, "left": 24 } } } },
  "benefits": { "type": "Text", "data": { "props": { "text": "Frete grátis acima de R$ 199 · Troca em 30 dias · Até 6x sem juros" }, "style": { "textAlign": "center", "fontFamily": "Manrope, Helvetica, Arial, sans-serif", "fontSize": 12, "lineHeight": 18, "color": "#6B7280", "padding": { "top": 0, "right": 24, "bottom": 8, "left": 24 } } } },
  "title": { "type": "Heading", "data": { "props": { "text": "Seu carrinho ainda está aqui", "level": "h1" }, "style": { "textAlign": "center", "fontFamily": "Manrope, Helvetica, Arial, sans-serif", "fontSize": 30, "fontWeight": 800, "color": "#1F2937", "padding": { "top": 24, "right": 24, "bottom": 8, "left": 24 } } } },
  "intro": { "type": "Text", "data": { "props": { "text": "Separamos tudo o que você escolheu. Falta só confirmar, e a gente cuida do resto." }, "style": { "textAlign": "center", "fontFamily": "Manrope, Helvetica, Arial, sans-serif", "fontSize": 16, "lineHeight": 24, "color": "#374151", "padding": { "top": 8, "right": 32, "bottom": 16, "left": 32 } } } },
  "cart-items": { "type": "SmartProducts", "data": { "props": { "model": "abandonedCart", "fallbackModel": "topSelling", "placement": "cart-items", "limit": 3, "layout": "three-columns", "template": { "buttonLabel": "Ver produto" } }, "style": { "padding": { "top": 8, "right": 24, "bottom": 8, "left": 24 } } } },
  "cta": { "type": "Button", "data": { "props": { "text": "Finalizar compra", "url": "https://{site}/carrinho", "buttonBackgroundColor": "#0F766E", "buttonTextColor": "#FFFFFF", "buttonStyle": "pill", "size": "large", "fullWidth": true }, "style": { "textAlign": "center", "padding": { "top": 16, "right": 24, "bottom": 24, "left": 24 } } } },
  "objections": { "type": "Text", "data": { "props": { "text": "Pagamento seguro e entrega rastreada. Dúvidas? <a href=\"https://wa.me/5511999999999\">Fale com a gente no WhatsApp</a>.", "isHtml": true }, "style": { "textAlign": "center", "fontFamily": "Manrope, Helvetica, Arial, sans-serif", "fontSize": 13, "lineHeight": 20, "color": "#6B7280", "padding": { "top": 0, "right": 32, "bottom": 32, "left": 32 } } } },
  "f-divider": { "type": "Divider", "data": { "props": { "lineColor": "#E5E7EB", "lineHeight": 1 }, "style": { "padding": { "top": 8, "right": 24, "bottom": 8, "left": 24 } } } },
  "f-social": { "type": "Social", "data": { "props": { "theme": "custom-circle", "iconSize": 30, "iconSpacing": 12, "items": [ { "network": "instagram", "url": "https://instagram.com/{loja}", "color": "#0F766E" }, { "network": "whatsapp", "url": "https://wa.me/5511999999999", "color": "#0F766E" } ] }, "style": { "textAlign": "center", "padding": { "top": 16, "right": 24, "bottom": 8, "left": 24 } } } },
  "f-menu": { "type": "Menu", "data": { "props": { "items": [ { "label": "Minha conta", "url": "https://{site}/conta" }, { "label": "Trocas", "url": "https://{site}/trocas" }, { "label": "Ajuda", "url": "https://{site}/ajuda" } ] }, "style": { "textAlign": "center", "padding": { "top": 4, "right": 24, "bottom": 4, "left": 24 } } } },
  "f-why": { "type": "Text", "data": { "props": { "text": "{Loja} · Atendimento de seg. a sex., 9h às 18h. Você recebe este email porque comprou ou se cadastrou na {Loja}." }, "style": { "textAlign": "center", "fontFamily": "Manrope, Helvetica, Arial, sans-serif", "fontSize": 12, "lineHeight": 18, "color": "#6B7280", "padding": { "top": 8, "right": 24, "bottom": 24, "left": 24 } } } }
}
```

Arquétipos sem arquivo próprio partem do mais próximo: **lançamento** e **datas sazonais** da promoção (sem cupom no lançamento); **recompra**, **reativação** e **pós-compra** deste carrinho, trocando a vitrine pelo modelo da seção 5 e o botão pela ação do arquétipo; **newsletter** da boas-vindas (hero + colunas).

## 12. Limitações verificadas do backend

Testadas criando templates reais pelo MCP. Não contorne sem retestar.

- `{{cartLink}}` em qualquer URL (mesmo sendo o exemplo do catálogo) faz a criação falhar com `BACKEND_UNAVAILABLE`, com as leituras funcionando. Use a URL fixa do carrinho e registre na `description` "trocar pelo link dinâmico do carrinho no editor". `{{cart_link}}` passa cru para o `href`; a substituição no envio não foi confirmada.
- `variables` na criação é ignorado (`variables: []`); no update, `BACKEND_REJECTED`. `{{first_name}}` fica cru no HTML. Para retestar: crie um template mínimo com `variables` e confira em `list_email_templates`.
- Renderização confirmada: Heading, Text (com `isHtml` e link), Button, Image, Divider, Social (`custom-circle`), Menu, Coupon, Products (snapshot) e SmartProducts (vazio, preenchido no envio). `letterSpacing` em Heading é ignorado. O footer de descadastro entra sozinho.
- Não há capability para apagar nem publicar template de email. Nó de campanha com template não publicado, ou ativação, pode dar `BACKEND_REJECTED`: a publicação é na interface.

| Sintoma | Causa | Correção |
|---|---|---|
| `BACKEND_UNAVAILABLE` ao criar, leituras ok | `{{cartLink}}` numa URL | URL fixa + pendência |
| `BACKEND_REJECTED` no update | `variables` no input | reenviar sem |
| "Todo childrenId referenciado deve corresponder a um bloco existente" | id sem bloco | conferir estrutura (seção 9) |
| "childrenIds deve conter ao menos um bloco de conteúdo" | só root | acrescentar blocos |
| Entrada inválida em ColumnsContainer | `columns` ou `fixedWidths` sem 4 posições | 4 sempre; vazios `{ "childrenIds": [] }` e `null` |
| Products vazio | snapshot ausente ou ids fora de ordem | copiar itens de `list_product_feed_items` |
| Variável cdp rejeitada | sem `metadata.fieldApiName` | preencher o api name |
| Detalhe de SmartProducts falha no catálogo | instabilidade | usar 6.3; a criação funciona |
