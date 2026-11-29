# Componentes do builder de email da Adstart

Espelho do `get_email_template_builder_catalog` com orientação de uso. Se o catálogo divergir, o catálogo manda.

## Sumário

1. Contrato do document
2. Estilos comuns a todos os blocos
3. Heading
4. Text
5. Button
6. Image
7. Divider
8. ColumnsContainer
9. Coupon
10. Products
11. SmartProducts
12. Social
13. Menu
14. Html
15. Qual componente para qual finalidade

## 1. Contrato do document

```json
{
  "root": { "type": "EmailLayout", "data": { "childrenIds": ["logo", "title", "body", "cta"] } },
  "logo":  { "type": "Image",   "data": { "props": { "url": "https://...", "alt": "Casa Verde", "linkUrl": "https://...", "width": 140 }, "style": { "padding": { "top": 24, "right": 24, "bottom": 8, "left": 24 }, "textAlign": "center" } } },
  "title": { "type": "Heading", "data": { "props": { "text": "Seu carrinho está te esperando", "level": "h1" }, "style": { "textAlign": "center", "fontSize": 28 } } },
  "body":  { "type": "Text",    "data": { "props": { "text": "Separamos tudo. Falta só você confirmar." }, "style": { "textAlign": "center" } } },
  "cta":   { "type": "Button",  "data": { "props": { "text": "Finalizar compra", "url": "https://loja.com/carrinho", "buttonBackgroundColor": "#0F766E", "buttonTextColor": "#FFFFFF", "buttonStyle": "pill", "size": "large" }, "style": { "textAlign": "center" } } }
}
```

- `root.type` é sempre `EmailLayout`; `root.data.childrenIds` dá a ordem visual dos blocos de primeiro nível.
- Cada bloco é `document[id] = { type, data: { props, style } }`. Ids são strings livres; use nomes legíveis (`hero-img`, `cta-1`, `prod-grid`) para o document ser fácil de revisar e editar depois.
- Todo id citado em qualquer `childrenIds` precisa existir. Blocos órfãos (não citados) são ignorados; remova-os.
- Precisa haver ao menos um bloco de conteúdo além do footer que o backend adiciona.
- O schema aceita propriedades extras em `root.data`; não dependa delas para cor de fundo. Cor de fundo é por bloco (`style.backgroundColor`).

## 2. Estilos comuns

Todos os blocos aceitam em `data.style`:

| Chave | Tipo | Notas |
|---|---|---|
| `padding` | `{ top, right, bottom, left }` em px | Controla o ritmo vertical. Padrão sugerido: 24 nas laterais; 8 a 32 em cima/embaixo conforme a seção. |
| `backgroundColor` | hex | Fundo do bloco. Use para faixas (hero, cupom, rodapé). |
| `color` | hex | Cor do texto (Text, Heading, Coupon). |
| `fontFamily` | string | Aceito, mas prefira o padrão do renderer; fontes custom não carregam na maioria dos clientes de email. |
| `fontSize` | number | px. |
| `fontWeight` | `"bold"`, `400`, `600`, `700` | |
| `lineHeight` | number | Em Text, 1.5 a 1.6 vezes o tamanho da fonte. |
| `letterSpacing` | number | |
| `textAlign` | `left`, `center`, `right`, `justify` | Button só aceita left/center/right. |

E `data.deviceVisibility`: `{ "desktop": true, "mobile": false }` ou o inverso para esconder um bloco em um dos dispositivos (por exemplo, uma grade de 3 colunas no desktop e uma versão em coluna única no celular).

## 3. Heading

Título ou chamada curta. Props: `text` (obrigatória), `level` (`h1`, `h2`, `h3`).

- `h1` uma vez por email (a promessa principal). `h2` abre seções. `h3` para subtítulos de card.
- Tamanhos sugeridos: h1 28 a 32, h2 22 a 24, h3 18. Peso 700 ou 800. O renderer ignora `letterSpacing` em Heading (verificado).
- Não coloque parágrafo em Heading; chamadas de uma linha, no máximo duas.

```json
{ "type": "Heading", "data": { "props": { "text": "Chegou a coleção de verão", "level": "h1" }, "style": { "textAlign": "left", "fontSize": 30, "fontWeight": 800, "color": "#1F2937", "padding": { "top": 24, "right": 24, "bottom": 8, "left": 24 } } } }
```

## 4. Text

Parágrafo. Props: `text` (obrigatória), `markdown` (sinaliza intenção; o renderer atual preserva como texto), `isHtml` (true só para fragmento HTML simples e seguro, como `<strong>` ou `<a>`).

- Nunca `<img>` dentro de Text; use Image.
- Um Text por parágrafo. Parágrafos de 1 a 3 frases.
- Tamanho 15 ou 16, lineHeight 24, cor escura sobre fundo claro.
- Use `isHtml: true` quando precisar de link inline ou negrito: `"text": "Use o cupom até <strong>domingo</strong>. Dúvidas? <a href=\"https://.../ajuda\">Fale com a gente</a>."` Limite-se a `<a>`, `<strong>`, `<em>` e `<br>`; `style` inline em `<a>` é aceito pelo validador, mas o renderer não documenta se preserva, então não dependa dele para a cor do link.

```json
{ "type": "Text", "data": { "props": { "text": "Olá, {{first_name}}. Seu carrinho ainda está esperando por você." }, "style": { "fontSize": 16, "lineHeight": 24, "color": "#374151", "padding": { "top": 8, "right": 24, "bottom": 8, "left": 24 } } } }
```

## 5. Button

CTA. Props: `text`, `url` (obrigatórias), `buttonBackgroundColor`, `buttonTextColor`, `buttonStyle` (`rectangle`, `pill`, `rounded`), `size` (`x-small`, `small`, `medium`, `large`), `fullWidth`. Estilos extras: `borderRadius` (px), `width` (px ou `"100%"`).

- Um botão primário por email: cor primária da marca, texto branco (ou o par de maior contraste do kit), `size: large`, centralizado, `padding` de 16 a 24 em cima/embaixo.
- Texto do botão: verbo + objeto, 2 a 4 palavras ("Finalizar compra", "Ver a coleção", "Usar meu cupom"). Sem markdown, sem "clique aqui".
- `buttonStyle` segue a marca: `pill` para marcas arredondadas/amigáveis, `rounded` como padrão seguro, `rectangle` para marcas sóbrias ou de luxo.
- `fullWidth: true` só no celular-first com layout muito simples; em geral, largura automática centralizada fica mais elegante.
- URL de carrinho: a URL fixa do carrinho da loja (`https://loja.com/carrinho`) com pendência para o link dinâmico no editor; `{{cartLink}}` derruba o backend (verificado em 16 out 2026). Outras URLs: completas, com `https://`. UTMs só se o usuário pedir.

```json
{ "type": "Button", "data": { "props": { "text": "Finalizar compra", "url": "https://loja.com/carrinho", "buttonBackgroundColor": "#0F766E", "buttonTextColor": "#FFFFFF", "buttonStyle": "pill", "size": "large" }, "style": { "textAlign": "center", "padding": { "top": 16, "right": 24, "bottom": 24, "left": 24 } } } }
```

Renderizado (verificado): `<a>` com `display:inline-block`, padding 16/32 em `large`, `border-radius:999px` em `pill`, 8 px em `rounded`.

## 6. Image

Imagem remota, opcionalmente clicável. Props: `url` (obrigatória), `alt`, `linkUrl`, `width` (px nominal; o HTML limita a 100%), `openInNewTab`.

- Só URLs públicas e estáveis (CDN da loja, feed de produto, logo do site). Nunca invente URL de imagem; se não tiver, não ponha imagem.
- Formato PNG ou JPG. **SVG não renderiza no Gmail e em vários clientes**; se o site só tem logo em SVG, procure `/logo.png`, `og:image` ou `apple-touch-icon`, ou peça um PNG. Peso ideal até 200 KB por imagem; avise se o único PNG disponível for muito pesado ou tiver gradiente que a marca não usa em interface.
- Sempre `alt` descritivo: ele é o que aparece com imagens bloqueadas.
- Logo: `width` 120 a 180, `linkUrl` para a home, centralizado ou à esquerda conforme o site.
- Banner/hero: `width` 600 (largura total), proporção 2:1 ou 3:2, com a mensagem principal **também** em Heading/Text abaixo (não só dentro da imagem).
- Foto de produto solta (fora de Products): `width` 280 a 600, com `linkUrl` para a página do produto.

```json
{ "type": "Image", "data": { "props": { "url": "https://cdn.loja.com/logo.png", "alt": "Casa Verde", "linkUrl": "https://loja.com", "width": 140 }, "style": { "textAlign": "center", "padding": { "top": 24, "right": 24, "bottom": 8, "left": 24 } } } }
```

## 7. Divider

Linha horizontal. Props: `lineColor`, `lineHeight` (px).

- Use com parcimônia: espaço em branco separa melhor que linha. Um Divider antes do rodapé e, no máximo, um entre seções grandes.
- Cor neutra clara (`#E5E7EB` ou o neutro do kit), 1 px.

## 8. ColumnsContainer

Duas, três ou quatro colunas. Props: `columnsCount` (2, 3 ou 4), `columns` (array com **sempre 4** itens `{ childrenIds: [] }`), `fixedWidths` (array com **sempre 4** posições; `[50, 50, null, null]` para duas colunas iguais, `[33, 33, 34, null]` para três), `columnsGap` (px), `contentAlignment` (alinhamento vertical do conteúdo; opcional, listado no catálogo sem valores documentados).

- Filhos permitidos nas colunas: Text, Heading, Button, Image, Divider, Html, Menu, Social, Coupon, ColumnsContainer. **Products e SmartProducts não entram em coluna**; eles já têm layout próprio.
- Use para: imagem à esquerda e texto à direita (2 colunas, `[40, 60, null, null]`), três benefícios lado a lado (ícone + texto), dois CTAs secundários.
- No celular as colunas empilham. Texto em 3 ou 4 colunas fica ilegível no desktop se for longo: 1 a 2 linhas por coluna.

```json
{ "type": "ColumnsContainer", "data": { "props": { "columnsCount": 2, "columnsGap": 16, "fixedWidths": [40, 60, null, null], "columns": [ { "childrenIds": ["c1-img"] }, { "childrenIds": ["c2-title", "c2-text"] }, { "childrenIds": [] }, { "childrenIds": [] } ] }, "style": { "padding": { "top": 16, "right": 24, "bottom": 16, "left": 24 } } } }
```

## 9. Coupon

Caixa de destaque para código promocional. Props: `code` (obrigatória), `url`, `openInNewTab`, `showCopyIcon`. Estilos extras: `boxBackgroundColor` (fundo da caixa interna; `backgroundColor` é o fundo do container), `borderStyle` (`solid`, `dashed`, `dotted`, `none`), `color`, `fontSize`, `fontWeight`.

- Todo cupom do email vai em Coupon, não em Text. O componente deixa o código copiável e visualmente inconfundível.
- Caixa interna branca ou neutra clara, borda `dashed` na cor primária (ou `solid` para marcas sóbrias), código em 22 a 28 px, peso 700, `letterSpacing` 2.
- `url` para a página onde o cupom se aplica (carrinho ou coleção). Logo abaixo, um Text pequeno com validade e regras ("Válido até 20 out. Não acumula com outras promoções.").
- Um cupom por email.

```json
{ "type": "Coupon", "data": { "props": { "code": "VOLTE10", "url": "https://loja.com/carrinho", "showCopyIcon": true }, "style": { "textAlign": "center", "backgroundColor": "#F0FDF9", "boxBackgroundColor": "#FFFFFF", "borderStyle": "dashed", "color": "#0F766E", "fontSize": 26, "fontWeight": 700, "letterSpacing": 2, "padding": { "top": 24, "right": 24, "bottom": 24, "left": 24 } } } }
```

## 10. Products

Produtos escolhidos do feed, com snapshots estáticos. Props obrigatórias: `mode: "fixed"`, `layout` (`single-column`, `two-columns`, `three-columns`, `four-grid`), `feedId`, `selectedProductIds`, `selectedProducts` (snapshots completos). Opcionais: `slots`, `template`.

- Snapshots vêm de `list_product_feed_items` ou `get_product_feed_item`; copie os campos `itemId, title, description, imageLink, link, priceAmount, priceCurrency, salePriceAmount, salePriceCurrency, salePriceEffectiveDate`. O renderer não consulta o feed.
- Máximo 4 produtos por bloco. Layout: 1 produto → `single-column`; 2 → `two-columns`; 3 → `three-columns`; 4 → `four-grid` (ou `two-columns` se os títulos forem longos).
- `template` controla o card: `buttonLabel` ("Ver produto", "Comprar"), `cardGap`, `cardPadding`, `imageHeight`, `visibility` (`showImage`, `showTitle`, `showPrice`, `showPriceComparison`, `showButton`), `titleStyle`, `priceStyle`, `buttonStyle`. O catálogo só documenta `buttonLabel` e `visibility`; o shape de `titleStyle`/`priceStyle`/`buttonStyle` não está publicado, então use apenas `buttonLabel` e `visibility` e deixe o resto no padrão do renderer.
- Use um Heading h2 acima ("Separados para você", "Os mais vendidos da semana") e deixe o CTA primário do email fora da grade.

```json
{ "type": "Products", "data": { "props": { "mode": "fixed", "layout": "two-columns", "feedId": "FEED_ID", "selectedProductIds": ["SKU-1", "SKU-2"], "selectedProducts": [ { "itemId": "SKU-1", "title": "Tênis casual azul", "description": "Conforto para o dia a dia.", "imageLink": "https://cdn.loja.com/tenis-azul.png", "link": "https://loja.com/p/tenis-azul", "priceAmount": 199.9, "priceCurrency": "BRL", "salePriceAmount": 149.9, "salePriceCurrency": "BRL" }, { "itemId": "SKU-2", "title": "Meia cano médio", "description": null, "imageLink": "https://cdn.loja.com/meia.png", "link": "https://loja.com/p/meia", "priceAmount": 29.9, "priceCurrency": "BRL", "salePriceAmount": null, "salePriceCurrency": null } ], "template": { "buttonLabel": "Ver produto", "visibility": { "showImage": true, "showTitle": true, "showPrice": true, "showPriceComparison": true, "showButton": true } } }, "style": { "padding": { "top": 8, "right": 24, "bottom": 16, "left": 24 } } } }
```

## 11. SmartProducts

Recomendações resolvidas por cliente no envio. Props obrigatórias: `model`, `fallbackModel`, `placement`, `limit`, `layout` (`single-column`, `two-columns`, `three-columns`). Opcional: `template` (mesmas chaves de Products).

| `model` | Quando usar |
|---|---|
| `abandonedCart` | carrinho abandonado: mostra os itens do carrinho da pessoa |
| `recentlyViewed` | navegou e não comprou; reativação leve |
| `similarToRecentlyViewed` | cross-sell a partir do que ela viu |
| `topSelling` | boas-vindas, newsletter, quando não há sinal individual |
| `offers` | promoção: produtos em oferta |
| `fallbackFeedTop` | último recurso |

- `fallbackModel` (`topSelling`, `offers`, `fallbackFeedTop`) cobre quem não tem o sinal do `model`. Sempre escolha um que faça sentido para o email.
- `placement`: identificador curto e estável do lugar no email (`"cart-items"`, `"recommendations"`); serve para métricas.
- `limit`: 2 a 4. O HTML salvo traz o bloco vazio (verificado); o envio re-renderiza com produtos reais, então avise o usuário que o preview estático não mostra os produtos.
- Prefira SmartProducts a Products quando o email é um fluxo contínuo (carrinho, pós-compra, reativação). Prefira Products em campanhas pontuais com produto escolhido a dedo.

```json
{ "type": "SmartProducts", "data": { "props": { "model": "abandonedCart", "fallbackModel": "topSelling", "placement": "cart-items", "limit": 3, "layout": "three-columns", "template": { "buttonLabel": "Ver produto" } }, "style": { "padding": { "top": 8, "right": 24, "bottom": 16, "left": 24 } } } }
```

## 12. Social

Ícones de redes com links. Props: `items` (`{ network, url, color? }`), `theme`, `iconSize`, `iconSpacing`.

- Temas: `circle`, `circle-black`, `circle-white`, `custom-circle`, `square`, `square-black`, `custom-square`, `round`, `round-black`, `custom-rounded`. Nos `custom-*`, `color` por item (hex) permite usar a cor primária da marca em todos os ícones, o que fica mais limpo que as cores oficiais de cada rede.
- Redes aceitas: facebook, instagram, whatsapp, youtube, twitter, x, linkedin, telegram, tiktok, pinterest, vimeo, snapchat, reddit, messenger, tripadvisor, meetup, producthunt, rss, tinder, tumblr, applemusic, spotify, soundcloud, yelp, medium, skype, flickr, github, googleplus, discord, email.
- Só redes que a loja realmente tem (do kit de marca). 2 a 4 ícones, 28 a 32 px, no rodapé.

```json
{ "type": "Social", "data": { "props": { "theme": "custom-circle", "iconSize": 30, "iconSpacing": 12, "items": [ { "network": "instagram", "url": "https://instagram.com/loja", "color": "#0F766E" }, { "network": "whatsapp", "url": "https://wa.me/5511999999999", "color": "#0F766E" } ] }, "style": { "textAlign": "center", "padding": { "top": 16, "right": 24, "bottom": 8, "left": 24 } } } }
```

## 13. Menu

Lista curta de links. Props: `items` (até 5 `{ label, url }`).

- Rodapé: "Minha conta · Trocas e devoluções · Ajuda". Cabeçalho: 3 a 4 categorias principais, só em newsletters.
- Não use Menu como CTA.

## 14. Html

Fragmento HTML avançado. Props: `contents` (sem `<!DOCTYPE>`, `<html>`, `<head>` ou `<body>`).

- Último recurso: o bloco não é editável no editor visual e pode quebrar em clientes de email. Use só para algo que nenhum componente faz (uma tabela de preços simples, um selo de garantia em texto estilizado) e avise o usuário.
- Só HTML de tabela e inline styles; nada de `<script>`, `<style>` externo, flex ou grid.

## 15. Tipos que aparecem no schema mas não no catálogo

`Countdown` (props `targetDateTime`, `timezone`, `locale`, `showLabels`, `labels`, `imageToken`) existe no `jsonSchema`, mas o catálogo não o lista e `imageToken` não tem capability que o gere. Não use. Se um dia o catálogo o listar com exemplo, ele serve para prazo de promoção; até lá, o prazo vai em Heading/Text.

## 16. Qual componente para qual finalidade

| Finalidade | Componente |
|---|---|
| Logo, banner, foto avulsa | Image |
| Promessa principal, título de seção | Heading |
| Parágrafo, regras, assinatura, endereço | Text |
| A ação do email | Button (um primário) |
| Código promocional | Coupon |
| Produtos escolhidos a dedo | Products |
| Itens do carrinho, recomendações por pessoa | SmartProducts |
| Imagem ao lado de texto, benefícios lado a lado | ColumnsContainer |
| Links do rodapé ou categorias | Menu |
| Redes sociais | Social |
| Separar o rodapé | Divider |
| O que nada acima resolve | Html (avisando) |
