---
name: adstart-catalog-intel
description: 'Monta a inteligência de catálogo de uma loja da Adstart para as campanhas de CRM - lê o feed de produtos (`list_product_feeds`, `list_product_feed_items`), o estoque por SKU (`list_product_inventory`), o giro e as afinidades do dossiê e a margem quando o usuário informa, cruza tudo e entrega `catalogo-{loja}.md` com os produtos-herói por objetivo (entrada, recompra, cross-sell, queima de estoque, lançamento) e por segmento (Campeão, Fiel, Novo, Em risco, Hibernando, Lead), prontos para as skills de peça. Sinaliza feed inutilizável (itens de teste, imagens de placeholder, menos de 3 itens reais) e SKUs em ruptura antes que entrem numa peça. Use sempre que o usuário pedir "quais produtos colocar no email", "produtos para a campanha de", "o que vende junto com", "best-sellers para a vitrine", "o que está parado no estoque", "o feed está ok?", "o que mostrar para quem comprou X", mesmo sem dizer "catálogo", "feed" nem "MCP". Só leitura - nunca executa actions do MCP.'
---

# Inteligência de catálogo (adstart-catalog-intel)

Uma peça de CRM mostra produtos. Se o produto estiver sem estoque, com imagem placeholder, preço velho ou link quebrado, a campanha queima a base e o atendimento paga a conta. O dossiê sabe o que gira, o que entra na 1ª compra e o que vende junto, mas não tem imagem, link nem saldo; o feed tem imagem, link e preço, mas não sabe o que gira; o estoque sabe o saldo, mas usa outro id. Esta skill faz o cruzamento e escolhe, por objetivo e por segmento, os poucos produtos que cada peça deve mostrar, com todos os campos que o bloco `Products` do builder precisa.

Tudo é **leitura**. Nenhuma action (`create_*`, `update_*`, `delete_*`) roda aqui.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/formato-dossie.md`: seções 6 (produtos e afinidades) e 8 (estoque), o que o dossiê já entrega.
- `../../shared/politica-de-oferta.md`: qual produto cabe em qual segmento (Campeão recebe novidade, não desova; Hibernando recebe oferta forte, não lançamento).
- `../../shared/mcp-fontes.md`: quirks gerais do MCP.
- `references/extracao-catalogo.md`: código de feed, estoque, cruzamento e teste de usabilidade.
- `references/herois-por-objetivo.md`: regras de escolha por objetivo e por segmento, e como a margem muda o ranking.
- `references/formato-catalogo.md`: template de `catalogo-<slug>.md`.

## Fluxo

### 1. Business, dossiê e o que só o usuário sabe

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `websiteUrl` (serve para checar se os links do feed apontam para a loja) e `slug`.
2. Abra `dossie-<slug>.md` e `adstart-crm-workspace/<slug>/analysis.json`: `categories.top_products_by_revenue`, `top_products_by_orders`, `entry_products`, `repurchase_products`, `affinity.pairs` (a, a_name, b, b_name, orders_together, confidence_a_to_b, confidence_b_to_a, lift), `inventory.stockout_with_demand`, `inventory.idle_stock`, `inventory.feed`, `rfm.segments`. Sem dossiê dá para montar uma "vitrine segura" (ativos, em estoque, com imagem real), mas não heróis por giro: diga isso e recomende `adstart-business-360`.
3. Pergunte uma vez, sem travar: margem bruta (um percentual geral ou um CSV `item_id,margem_pct`), lançamentos (ids ou nomes e data) e produtos que não podem entrar em promoção. O que não vier vira pendência no arquivo.

### 2. Feed

Uma chamada de `execute` (seção 1 da referência de extração): `list_product_feeds` e, para cada feed ativo, `list_product_feed_items` paginado (50 por página), projetando `itemId, title, priceAmount, salePriceAmount, imageLink, link, availability, brand, productType, googleProductCategory, status`. Até 2.000 itens cabem numa chamada; acima disso, use `search` por termo para os produtos do dossiê ou a exportação `product_feed_items` (CSV, assíncrona), que traz `item_status` e `validation_errors` mas não traz imagem nem link. A query só lista itens ativos; quando a saúde do feed importa (quantos inválidos?), o CSV é a fonte.

### 3. Usabilidade do feed

O veredito vai na primeira linha do arquivo, porque muda o que as skills de peça podem fazer. Item de teste: título ou marca com `e2e|teste|test|qa|sample|dummy`, imagem em `placehold.co`, `example.com`, `via.placeholder`, `picsum`, ou link fora do domínio da loja. Item inválido: sem imagem, preço ≤ 0, sem link. Fora de estoque: `availability` ≠ `IN_STOCK`. Veredito: **usável** (3 ou mais itens reais, em estoque e com imagem), **parcial** (itens reais, mas mais de 30% sem imagem ou fora de estoque: vitrine com curadoria manual) ou **inutilizável** (menos de 3 itens reais). Inutilizável transforma o arquivo em relatório de prontidão: o que corrigir no feed, e as peças usam blocos `Image` + `Button` com URLs que o usuário fornecer. Função pronta na seção 2 da referência.

### 4. Estoque

`list_product_inventory` paginado (50 por página; seção 3 da referência). `pagination.total: 0` = estoque indisponível (o MCP não distingue "sem integração" de "sem SKU"). Cruze com o feed em três passos, registrando a cobertura de cada um: `platformSkuId = itemId`, depois `platformProductId = itemId`, depois nome normalizado (sem acento, minúsculas). Cruze com o dossiê por `ecommerce_product_id` / `ecommerce_product_sku_id` (`product_id` dos produtos do `analysis.json`). `availableQuantity` null é desconhecido (não prometa), ≤ 0 é ruptura (nunca entra numa peça, salvo "avise-me quando chegar"), e `inventoryUpdatedAt` com mais de 7 dias merece aviso: o MCP não consulta o ERP em tempo real.

### 5. Giro, afinidades e margem

Giro vem do dossiê (unidades e receita na janela, produtos de entrada e de recompra). Afinidade: lift ≥ 1,2 e `orders_together` ≥ 3 para um bloco "quem comprou também levou"; ≥ 10 para uma campanha dedicada; a direção vem da confiança assimétrica (A→B 60%, B→A 10%: quem comprou A recebe B). Margem: percentual geral aplica a todos; CSV aplica por item; calcule `margem_unitária = preço × margem` e, para parados, `margem_presa = saldo × margem_unitária`. Sem margem, ranqueie por receita e escreva "sem margem informada: ranking por receita" no arquivo. A margem muda a escolha em dois lugares: na queima de estoque (o desconto máximo é margem − margem mínima, conforme a política) e no cross-sell (entre dois B com lift parecido, o de maior margem).

### 6. Heróis por objetivo e por segmento

Regras em `references/herois-por-objetivo.md`. Cada bloco tem até 4 produtos, todos em estoque (saldo > 0, ou `availability = IN_STOCK` quando o estoque é desconhecido), com imagem real e link ativo, e cada produto leva `itemId, título, preço (e preço promocional se houver), imagem, link, estoque, motivo` (uma frase com o número: "entrou em 312 primeiras compras"). Objetivos: entrada (boas-vindas e Leads), recompra (reposição no ciclo), cross-sell (por produto-âncora A → lista B), queima de estoque (parados com valor e margem), lançamento (lista do usuário, conferida no feed). Segmentos: Campeão (lançamento e top por receita), Fiel (cross-sell e recompra), Novo (complemento do produto de entrada), Em risco (best-sellers por pedidos e "o que mudou" = lançamentos), Hibernando (best-sellers de ticket baixo e queima), Lead (entrada). Um produto em ruptura nunca entra; um produto de queima nunca vai para Campeão.

### 7. Escrever `catalogo-<slug>.md`

Siga `references/formato-catalogo.md`. Salve na pasta atual e mostre no chat: veredito do feed, cobertura do cruzamento com o estoque, os 5 blocos mais usados (entrada, recompra, melhor par de cross-sell, queima, lançamento) e as pendências (margem, lançamentos, itens sem imagem). Próximo passo: a skill de peça que o brief pedir (`adstart-email-template` em geral); rupturas com demanda vão para o time de compras, não para uma peça.

## Exemplo de bloco

Loja de pet com dossiê de 12 meses, estoque cruzado por `platformProductId` (cobertura 84%), margem geral de 38% informada:

```markdown
#### Cross-sell · Quem comprou "Ração Premium Adulto 10kg" →
| # | itemId | Título | Preço | Promo | Imagem | Link | Estoque | Motivo |
|---|---|---|---|---|---|---|---|---|
| 1 | PET-0412 | Petisco Dental 150g | R$ 24,90 | — | https://loja.com.br/img/pet-0412.jpg | https://loja.com.br/p/petisco-dental | 212 | confiança A→B 41%, lift 2,3, 318 pedidos juntos; margem 38% |
| 2 | PET-0098 | Comedouro Lento Inox | R$ 59,90 | R$ 49,90 | https://loja.com.br/img/pet-0098.jpg | https://loja.com.br/p/comedouro-lento | 37 | confiança 18%, lift 1,9, 140 pedidos juntos |
Não entrou: PET-0501 (Tapete Higiênico), lift 2,1 mas em ruptura com demanda (saldo 0, 96 unid. em 90 dias).
```

O "Motivo" leva o número que justifica a escolha e o "Não entrou" explica a ausência de um produto que o usuário esperaria ver; isso evita a pergunta "por que não colocou o tapete?" na revisão da peça.

## Quando parar e perguntar

- O preço do feed difere em mais de 30% do preço médio dos pedidos em vários itens: o feed está defasado; pergunte antes de montar blocos com preço.
- O usuário cita um lançamento que não está no feed: pergunte se ele será publicado antes do disparo ou se a peça usa imagem e link manuais.
- Cobertura do cruzamento com o estoque abaixo de 50%: pergunte qual campo do feed corresponde ao `platformSkuId` da integração antes de declarar estoque desconhecido para metade do catálogo.

## Armadilhas verificadas (16 out 2026, em conta de teste)

- `list_product_feed_items` devolve por item: `id` (interno), `itemId` (do feed), `title`, `description`, `link`, `imageLink`, `additionalImageLinks`, `availability`, `priceAmount`, `priceCurrency`, `salePriceAmount`, `salePriceCurrency`, `salePriceEffectiveDate`, `brand`, `condition`, `productType`, `googleProductCategory`, `status`. `productType` e `googleProductCategory` vieram `null`; use quando existirem, mas não conte com categoria.
- O bloco `Products` do builder (`adstart-email-template`) recebe `data.props.selectedProducts` com `itemId, title, description, imageLink, link, priceAmount, priceCurrency, salePrice`; o nome do preço promocional difere entre a query (`salePriceAmount`) e o builder (`salePrice`). Mantenha os dois no arquivo.
- A exportação `product_feed_items` (CSV) não tem imagem nem link; tem `item_status` (active, invalid, missing), `validation_errors`, `availability`, `price_amount`, `brand`.
- `list_product_inventory` pode devolver `total: 0` mesmo com integração; `availableQuantity` pode ser negativo; `platformSkuId` não é garantidamente o `itemId` do feed. Registre a cobertura do cruzamento sempre.
- Feed só com item de teste ("Produto E2E", imagem em `placehold.co`, link em `example.com`): inutilizável por construção.
- Paginação das queries: `pagination.page, recordsPerPage, total, totalPages, hasNextPage`; o backend limita a 50 por página.

## Arquivos

- `references/extracao-catalogo.md`: código de feed, estoque, cruzamento e usabilidade.
- `references/herois-por-objetivo.md`: regras de escolha e uso da margem.
- `references/formato-catalogo.md`: template do arquivo de saída.
- `evals/evals.json`: prompts de teste da skill.
