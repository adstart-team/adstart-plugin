# Formato de `catalogo-<slug>.md`

Arquivo na pasta de trabalho atual, mesmo `slug` do dossiê. As skills de peça leem os blocos da seção 5 e copiam os campos para `selectedProducts`; por isso cada produto traz os campos com os nomes exatos e nada é abreviado ("idem acima" não serve). Preços em `R$ 1.234,56`, datas `dd/mm/aaaa`, todo número com origem.

```markdown
# Catálogo para CRM: <Nome da loja>

Gerado em <dd/mm/aaaa> por adstart-catalog-intel · business `<id>` · site <url> · dossiê `dossie-<slug>.md` de <dd/mm/aaaa> · feed `<feedId>` (<nome>, <n> itens ativos) · estoque <n SKUs | não disponível>

**Veredito do feed: <usável | parcial | inutilizável>.** <1 a 2 frases: quantos itens reais, quantos em estoque, o que impede uso.>

## 1. Fontes e cobertura

| Fonte | Capability | Status | Observação |
|---|---|---|---|
| Feed | list_product_feeds + list_product_feed_items | ok / vazio / erro | <n> itens, <n> reais, <n> em estoque |
| Saúde do feed | product_feed_items (CSV) | ok / não consultado | <n> invalid, <n> missing |
| Estoque | list_product_inventory | ok / não disponível | <n> SKUs; cruzamento: <x%> por SKU, <y%> por produto, <z%> por nome |
| Giro e afinidades | analysis.json (dossiê) | ok / sem dossiê | janela <n> dias |
| Margem | usuário | informada (<geral x%> / CSV <n> itens) / não informada | |
| Lançamentos | usuário | <n> informados / nenhum | |

## 2. Saúde do feed

Itens de teste (<n>): <itemId: motivo>. Itens sem imagem (<n>). Fora de estoque no feed (<n>). Preço divergente do dossiê (> 30%): <itemId: feed R$ x vs pedidos R$ y>. O que corrigir, em ordem.

## 3. Estoque

Rupturas com demanda (top 10): SKU · produto · unid. na janela · última venda · venda perdida 30d. Parados (top 10): SKU · produto · saldo · preço · valor parado (· margem presa). Desconhecidos: <n> SKUs com saldo null. SKUs com `inventoryUpdatedAt` > 7 dias: <n>.

## 4. Giro e afinidades (resumo do dossiê)

Top 5 por pedidos, top 5 por receita, produtos de entrada, produtos de recompra, top 5 pares (A → B, confiança, lift, pedidos juntos). Uma frase por par dizendo a direção da oferta.

## 5. Produtos-herói

Cada bloco: até 4 produtos, todos reais e em estoque. Campos por produto: `itemId` · título · preço (`priceAmount`) · preço promocional (`salePriceAmount`/`salePrice`, se houver) · imagem (`imageLink`) · link · estoque (saldo ou "desconhecido") · motivo.

### 5.1 Por objetivo

#### Entrada (Leads, boas-vindas)
| # | itemId | Título | Preço | Promo | Imagem | Link | Estoque | Motivo |
|---|---|---|---|---|---|---|---|---|

#### Recompra (2ª compra e reposição)
#### Cross-sell (um bloco por âncora: "Quem comprou <A> → ")
#### Queima de estoque (com desconto máximo sugerido e a premissa de margem)
#### Lançamento (conferido no feed)
#### Mais vendidos (fallback para newsletter)

### 5.2 Por segmento

Campeão · Fiel · Novo · Em risco · Hibernando · Lead: uma tabela cada, mesmas colunas, com a regra de `herois-por-objetivo.md` aplicada e a frase "não mostrar: <o quê e por quê>".

## 6. Pendências

- Margem: <informada / pedir>
- Lançamentos: <lista / pedir>
- Itens para corrigir no feed antes de disparar: <lista>
- Rupturas a repor antes da campanha de <objetivo>: <lista>

## 7. Fontes e premissas

Capabilities e horário das chamadas, regra de cruzamento usada e cobertura, janela do dossiê, limiares de afinidade (lift ≥ 1,2; pedidos juntos ≥ 3), margem (informada ou premissa), versão desta skill.
```

Quando o feed é **inutilizável**, as seções 4 a 5 são substituídas por "Não disponível: feed sem itens reais" e a seção 6 lista o que o usuário precisa fazer (publicar feed com imagem e link reais, ligar a integração de estoque) para que as peças possam usar o bloco `Products`; enquanto isso, as peças usam `Image` + `Button` com URLs fornecidas pelo usuário.
