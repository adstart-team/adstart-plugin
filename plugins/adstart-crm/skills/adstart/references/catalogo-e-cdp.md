# Catálogo e CDP

Quando ler: (a) para escolher os produtos de uma peça ou campanha, checar se o feed serve, achar o que está parado ou em ruptura, ou o que vende junto; (b) quando o usuário perguntar o que coletar dos clientes, como usar a CDP, que objeto ou campo criar, ou quiser personalizar por um dado (tamanho, pet, filho, pele, veículo).

## Parte A. Inteligência de catálogo

Uma peça mostra produtos. Produto sem estoque, com imagem placeholder, preço velho ou link quebrado queima a base e sobrecarrega o atendimento. Os pedidos sabem o que gira e o que vende junto, mas não têm imagem nem link; o feed tem imagem, link e preço, mas não sabe o que gira; o estoque sabe o saldo, mas usa outro id. O trabalho é cruzar os três e escolher, por objetivo e por segmento, os poucos produtos de cada peça. Tudo é leitura.

### A1. Fontes

- **Feed**: `list_product_feeds` e `list_product_feed_items` (voltam na conversa; Modo 3).
- **Estoque**: `list_product_inventory` (volta na conversa).
- **Plataforma**: `get_ecommerce_connection` (VTEX, Shopify, Nuvemshop, Magazord...). Diz de onde vêm pedidos e produtos e qual formato de id esperar.
- **Mais vendidos sem CSV**: `list_product_recommendation_sales_performance` (`since`/`until` em UTC com `Z`, `until` exclusivo; até 100) devolve `platformProductId`, `revenue` e `quantity` de pedidos pagos, faturados ou entregues. Não traz nome: junte com `list_product_inventory` (`search` pelo `platformProductId`; o item traz `productName` e os SKUs com saldo) e depois com o feed pelo nome. Ordenado por receita: um item caro com 1 venda pode vir em 2º; para vitrine, reordene por `quantity`. É o "giro" do Modo 3.
- **Retrato rápido do catálogo**: `list_product_feed_preview` (8 itens do primeiro feed, em ordem alfabética): bom para o contexto da loja, não para escolher herói.
- **Giro e afinidades completos**: pedidos e itens de pedido (`ecommerce_orders`, `ecommerce_order_products`) por CSV, Modos 1 ou 2 (`references/mcp.md`; cálculo em `references/analises.md`). Em Modo 3, afinidade e entrada × recompra não existem: use os mais vendidos acima e a seção 3 do `contexto-da-loja` (carros-chefe, produtos de entrada, os que combinam, proibidos em campanha) como premissa declarada, e monte uma "vitrine segura" (reais, em estoque, com imagem).
- **Margem, lançamentos e proibidos**: seção 5 e seção 3 do contexto. O que faltar, pergunte uma vez, sem travar; o que não vier fica como pendência.

### A2. Feed

```js
const out = { feeds: [], items: [] };
const feeds = await tools.call_tool({ capabilityId: "list_product_feeds", input: {} });
for (const fd of feeds.productFeeds || []) {
  out.feeds.push({ id: fd.id, name: fd.name, status: fd.status, currency: fd.currency, updatedAt: fd.updatedAt });
  if (fd.status !== "active") continue;
  let page = 1, total = 0, n = 0;
  do {
    const r = await tools.call_tool({ capabilityId: "list_product_feed_items", input: { feedId: fd.id, page, recordsPerPage: 50 } });
    total = r.pagination.total;
    for (const i of r.items) { n++; out.items.push({ feedId: fd.id, itemId: i.itemId, title: i.title, price: i.priceAmount, salePrice: i.salePriceAmount, image: i.imageLink, link: i.link, availability: i.availability, brand: i.brand, productType: i.productType, status: i.status }); }
    page++;
  } while (n < total && page <= 40);
  out.feeds[out.feeds.length - 1].total = total;
}
return out;
```

Até 2.000 itens cabem numa chamada. Acima, faça faixas de página (1 a 40, 41 a 80) ou busque só o que precisa: `list_product_feed_items` com `{ feedId, search: "nome", recordsPerPage: 10 }` (busca por `itemId`, título, descrição); item exato com `get_product_feed_item` `{ feedId, itemId }` (devolve `item` ou `null`). A query só lista itens ativos; para contar inválidos e ausentes, a exportação `product_feed_items` (`{ feedId }`, CSV via `check_resource`) traz `item_id, title, availability, price_amount, brand, item_status (active, invalid, missing), validation_errors, last_seen_at`, mas **sem imagem nem link**: serve para saúde, não para peça.

### A3. O feed serve? (veredito primeiro)

O veredito vem na primeira linha da entrega, porque muda o que as peças podem fazer.

```js
// no mesmo execute da A2, antes do return (ou em Python no sandbox)
const storeHost = new URL("https://www.loja.com.br").hostname.replace(/^www\./, ""); // site do contexto
const TEST = /e2e|teste|\btest\b|\bqa\b|sample|dummy|lorem/i;
const PH = /placehold\.co|example\.com|via\.placeholder|picsum\.photos|dummyimage|placeholder/i;
const host = u => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return null; } };
const items = out.items.map(it => {
  const why = [];
  if (TEST.test(`${it.title || ""} ${it.brand || ""}`)) why.push("título/marca de teste");
  if (!it.image) why.push("sem imagem"); else if (PH.test(it.image)) why.push("imagem placeholder");
  if (!it.link) why.push("sem link"); else if (PH.test(it.link) || (host(it.link) && !host(it.link).endsWith(storeHost))) why.push("link fora da loja");
  if (!(it.price > 0)) why.push("preço inválido");
  return { ...it, real: why.length === 0, inStock: (it.availability || "").toUpperCase() === "IN_STOCK", why };
});
const real = items.filter(i => i.real), ok = real.filter(i => i.inStock);
const verdict = ok.length >= 3 && (real.length - ok.length) / Math.max(real.length, 1) <= 0.3 ? "usável" : real.length >= 3 ? "parcial" : "inutilizável";
```

- **Usável**: 3 ou mais itens reais, em estoque, com imagem, e no máximo 30% dos reais fora de estoque.
- **Parcial**: há itens reais, mas mais de 30% sem estoque ou sem imagem: vitrine com curadoria manual.
- **Inutilizável**: menos de 3 itens reais (ex.: só "Produto E2E" com imagem em `placehold.co` e link em `example.com`). A entrega vira relatório de prontidão (o que corrigir no feed, ligar integração de estoque) e as peças usam `Image` + `Button` com URLs que o usuário fornecer, não o bloco `Products`.

### A4. Estoque e cruzamento

```js
const inv = []; let page = 1, total = 0;
do {
  const r = await tools.call_tool({ capabilityId: "list_product_inventory", input: { page, recordsPerPage: 50 } });
  total = r.pagination.total;
  for (const i of r.items) inv.push({ sku: i.platformSkuId, product: i.platformProductId, name: i.productName, variant: i.skuName, status: i.skuStatus, qty: i.availableQuantity, updatedAt: i.inventoryUpdatedAt });
  page++;
} while (inv.length < total && page <= 40);
return { total, inv };
```

Para um produto só: `{ search: "nome" }` ou `{ platformSkuId: "sku" }`.

- `pagination.total: 0` = estoque não disponível (o MCP não distingue "sem integração" de "sem SKU").
- Cruze com o feed em três chaves, cada uma só para o que a anterior não casou, e registre a cobertura (casados ÷ itens reais): (1) `sku == itemId` (feed por SKU); (2) `product == itemId` (feed por produto; some o saldo das variações); (3) nome normalizado (sem acento, minúsculas, sem espaços nas pontas).
- Com os pedidos: o `ecommerce_product_id` dos itens de pedido casa com `platformProductId` (e com `itemId` quando o feed é por produto).
- Saldo por produto = soma dos `qty` das variações `ACTIVE`. `qty` null = desconhecido (não prometa; "parcialmente desconhecido" se for só em parte). `qty` ≤ 0 = ruptura: nunca entra numa peça, salvo "avise-me quando chegar". `qty` pode vir negativo. `inventoryUpdatedAt` com mais de 7 dias: avise (o MCP não consulta o ERP em tempo real).
- Cobertura abaixo de 50%: pare e pergunte qual campo do feed corresponde ao `platformSkuId` antes de declarar estoque desconhecido para metade do catálogo.

### A5. Giro, afinidades e margem (quando houver pedidos)

- **Giro**: unidades e receita na janela; produtos de entrada (mais presentes em primeiros pedidos); produtos de recompra (mais em pedidos repetidos).
- **Afinidade**: par com lift ≥ 1,2 e ≥ 3 pedidos juntos entra num bloco "quem comprou também levou"; ≥ 10 pedidos juntos sustenta campanha dedicada. A direção vem da confiança assimétrica: A→B 60% e B→A 10% significa que quem comprou A recebe B, não o contrário. Afinidade fraca (menos de 20% de pedidos com 2+ itens, ou nenhum par com lift ≥ 1,2): sem cross-sell por dados; use categoria complementar por bom senso e marque como premissa.
- **Margem**: percentual geral ou por item. `margem_unitária = preço × margem`; parados: `margem_presa = saldo × margem_unitária`. Sem margem, ranqueie por receita e escreva "sem margem informada: ranking por receita". Nunca estime margem por conta própria.

### A6. Pré-requisitos de qualquer herói

Todos ao mesmo tempo; quem falha em um sai do bloco, por melhor que seja o número:

1. **Real** (passou em A3).
2. **Em estoque**: saldo maior que 0 numa variação ativa; com estoque desconhecido, `availability = IN_STOCK` e a nota "estoque não verificado".
3. **Não está em ruptura com demanda**: o saldo da integração manda sobre o IN_STOCK do feed.
4. **Pode entrar**: fora dos proibidos em campanha (contexto, seção 3).
5. **Preço coerente**: `salePrice` menor que `price`; preço do feed dentro de ±30% do preço médio nos pedidos. Vários itens fora disso: o feed está defasado; pergunte antes de montar blocos com preço.

### A7. Heróis por objetivo

Até 4 produtos por bloco (acima disso a peça vira catálogo); o primeiro aparece no topo do email e na única imagem do WhatsApp.

| Objetivo | Quem recebe | Ranking | Observação |
|---|---|---|---|
| Entrada | boas-vindas, clientes sem compra | presença em primeiros pedidos; desempate por nº de pedidos | ticket acessível que já provou converter; evite o mais caro; margem não muda o ranking |
| Recompra | Novos (2ª compra), Fiéis (reposição) | pedidos repetidos; consumíveis primeiro | para Novos, o complemento do que compraram (par de afinidade) vem antes da reposição |
| Cross-sell | quem comprou A | para cada âncora A, os B com maior confiança A→B, lift ≥ 1,2, ≥ 3 pedidos juntos | um bloco por âncora; entre dois B parecidos (diferença menor que 20%), o de maior margem |
| Queima de estoque | Hibernando, Em risco (oferta única), promoção de data | valor parado (ou margem presa); exclua `qty` null | desconto máximo = margem − margem mínima − custo incremental; acima disso, "não desovar por CRM; avaliar outlet/marketplace". Sem margem, use o teto do segmento (`references/calendario-e-ofertas.md`) como premissa |
| Lançamento | Campeões primeiro, depois Fiéis | ordem do usuário, conferida no feed | não está no feed, não entra; pergunte se será publicado antes do disparo ou se a peça usa imagem e link manuais |
| Mais vendidos (fallback) | newsletter, peça sem objetivo | nº de pedidos, não receita | receita favorece o caro; pedidos, o que o cliente escolhe |

### A8. Heróis por segmento

A política de oferta decide o que oferecer; esta tabela decide o que mostrar. As duas precisam concordar.

| Segmento | Mostre | Não mostre |
|---|---|---|
| Campeão | lançamento, top por receita, complemento do que mais compra | queima, produto de entrada barato |
| Fiel | cross-sell do que já comprou, reposição no ciclo, lançamento (2ª onda) | o que acabou de comprar (salvo consumível) |
| Novo | complemento do produto de entrada, guia de uso | lançamento caro, desova |
| Em risco | top por pedidos, lançamentos desde a última compra ("o que mudou") | o que comprou e não repetiu |
| Hibernando | best-sellers de ticket baixo, queima com desconto forte | lançamento premium |
| Sem compra (cadastro) | entrada, mais vendidos por pedidos, prova social | queima |

### A9. Casos frequentes

- **Catálogo curto** (feed com 3 a 5 itens reais, ou um produto só): os blocos colapsam no mesmo item; faça um bloco "vitrine" e diga que a diferenciação por segmento vem da mensagem.
- **Produto de entrada em ruptura**: maior urgência da entrega; "repor antes de qualquer campanha de aquisição".
- **Feed por SKU com dezenas de variações**: agrupe pelo título base antes de ranquear, senão as 4 vagas viram 4 tamanhos do mesmo produto; use como `itemId` a variação com mais saldo.
- **Preço do feed diferente do site**: a peça mostra o do feed; peça atualização antes de disparar.

### A10. Entrega

Na conversa (arquivo para baixar se longo): veredito do feed; fontes e cobertura (itens reais, em estoque, cobertura do cruzamento por chave, modo da análise de pedidos, margem informada ou não); saúde do feed (teste, sem imagem, fora de estoque, preço divergente; o que corrigir, em ordem); rupturas com demanda e parados (top 10, com valor parado); blocos por objetivo e por segmento; pendências.

Cada produto com os campos completos (nada de "idem acima"): `itemId` · título · preço (`priceAmount`) · promo · imagem (`imageLink`) · link · estoque · motivo com número ("entrou em 312 primeiras compras"; "confiança A→B 41%, lift 2,3, 318 pedidos juntos"). Feche cada bloco com "Não entrou: produto, motivo" quando faltar um produto que o usuário esperaria ver. Preço promocional: a query chama `salePriceAmount`, o bloco `Products` do email chama `salePrice` (ver `references/email.md`); informe os dois. Rupturas com demanda vão para o time de compras, não para uma peça.

### A11. Armadilhas verificadas

- `list_product_feed_items` devolve por item `id` (interno), `itemId`, `title`, `description`, `link`, `imageLink`, `additionalImageLinks`, `availability`, `priceAmount`, `priceCurrency`, `salePriceAmount`, `salePriceEffectiveDate`, `brand`, `condition`, `productType`, `googleProductCategory`, `status`. `productType` e `googleProductCategory` costumam vir `null`: não conte com categoria.
- Paginação: `pagination.page, recordsPerPage, total, totalPages, hasNextPage`; máximo 50 por página.
- Projete o `return`: um feed de 5.000 itens com descrição passa de 5 MB.

## Parte B. A CDP como modelo de dados

A CDP da Adstart é um modelo de dados: a loja cria entidades (objetos) com campos tipados, relacionamentos e formulários que preenchem registros. Em vez de "quem comprou ração em 30 dias", a loja sabe que "o Thor, labrador de porte grande, come o saco de 15 kg em 40 dias", e a automação fala do Thor.

### B1. Blocos

| Bloco | O que é |
|---|---|
| Objeto | tabela com `objectApiName`, rótulo, `displayField`, `ownership` (`business` ou `global`) |
| Campo | `text`, `email`, `phone`, `number`, `boolean`, `date`, `datetime`, `enum` (opções com `optionApiName` e rótulo) |
| Relacionamento | ligação entre objetos por `relationshipApiName`, preenchida com o `externalRecordId` do registro relacionado |
| Unicidade | campos que não podem repetir |
| Registro | `externalRecordId`, `values{}` por campo, `relationships{}` |
| Formulário | página da Adstart que cria ou atualiza registros; enviada por email, WhatsApp, link ou popup |
| `customer` (global) | o cliente unificado: nome, email, telefone, documento, gênero, nascimento, LTV, nº de pedidos, 1ª compra, RFM nativo, opt-ins por canal com origem e data. Toda entidade se relaciona com ele |

### B2. O que o MCP faz e não faz

| Precisa | Capability | Observação |
|---|---|---|
| Listar objetos | `list_custom_objects` → `items[]` | inclui o `customer` |
| Schema | `get_custom_object_schema` `{ objectApiName }` → `fields[]` (`fieldApiName`, `scalarFieldType`, `requiredStatus`, `enumOptions[]`), `relationships[]` (`targetObjectApiName`, `cardinality`), `uniqueConstraints[]` | falha no `customer`; os campos dele vêm de `list_custom_object_audience_sources` |
| Registros | `query_custom_object_records` (`objectApiName`, `limit` 1 a 200, `cursor`, `sortField`/`sortDirection`, `filters[]` de tipo `field`, `relationship` ou `externalRecordId`; operadores `equals`, `contains`, `gte`, `lte`, `in`) → `items[]`, `totalRecords`, `nextCursor` | `totalRecords` conta sem paginar |
| Um registro | `get_custom_object_record` (`objectApiName`, `externalRecordId`) → `values`, `relationships` | leia antes de atualizar ou inativar |
| Criar, atualizar, inativar registro | `create_custom_object_record` (`values`, `relationships`, `externalRecordId` opcional), `update_custom_object_record`, `delete_custom_object_record` | actions: só com pedido explícito. `update` **substitui**: campo omitido é limpo; leia com `get_custom_object_record` e envie o estado completo. Inativar é irreversível na prática |
| Audiência por campo | `list_custom_object_audience_sources` → `sources[].id` (= `customObjectDefinitionId`) e `fields[]`; `preview_audience_customers`/`create_audience` com `source: "custom_object"` e filtro `type: "field"` | só objetos listados como fonte viram audiência; filtro por relacionamento não documentado: a audiência nasce no objeto da entidade e a plataforma projeta os clientes; confirme com preview (`references/audiencias.md`) |
| Decisão no grafo | nó com `filter: "hasCustomObjectRecord"` | formato de entrada não documentado: verificar antes; o caminho seguro é a audiência (`references/jornadas.md`) |
| Variável de personalização | `variables[]` tipo `cdp` com `metadata.fieldApiName` | não persiste pelo MCP: configurar no editor |
| **Criar objeto, campo, relacionamento, formulário; enviar formulário** | **não existe** | a skill entrega a especificação; o usuário cria na interface da Adstart; depois a skill confere pelo schema |

### B3. Padrões de modelagem

- **A. Atributos do cliente**: objeto de perfil 1:1 com `customer`. Para o que descreve quem compra e muda devagar (treinos por semana, tipo de pele, tamanho).
- **B. Entidade relacionada**: N:1 ou N:N com `customer`. Quando a loja vende para alguém ou algo que não é o comprador, quando há vários por cliente, ou quando o dado tem data própria (aniversário, validade, troca de fase): `crianca`, `pet`, `veiculo`, `receita`, `projeto`, `pessoa_presenteada`.
- Regra: se a frase é sobre a pessoa ("seu treino"), A; se é sobre outro alguém ou algo ("a Maria faz 4 anos"), B. Convivem.
- Nomes: `snake_case`, sem acento, entidade no singular, rótulo em português; `optionApiName` estável (`labrador`, não `Labrador`); data sempre `date`. O que vira filtro é `enum`, `boolean`, `number` ou `date`, nunca texto livre.
- Primeira rodada: 1 a 2 entidades, campos ★ primeiro. Um modelo com 4 campos preenchidos vale mais que um com 20 vazios. Se a loja já tem objeto do nicho, acrescente; não duplique, e renomear quebra o que já usa.
- Cada campo leva finalidade em uma frase. Campo sem finalidade não entra.

### B4. Playbook por vertical (★ = coletar primeiro)

| Vertical | Padrão e entidade | Campos ★ | Outros campos | Destrava | Cuidado |
|---|---|---|---|---|---|
| Moda fitness | A `perfil_fitness` | `treinos_por_semana` (`0_1`, `2_3`, `4_5`, `6_mais`), `esporte_favorito`, `tamanho_top`/`tamanho_calca` | `objetivo`, `horario_de_treino` | ciclo de reposição (5×/semana troca 2× mais rápido), vitrine e lançamento por esporte, hora de envio | |
| Moda infantil | B `crianca` via `responsavel` | `nome`, `nascimento_mes_ano` (date dia 01), `numeracao_atual` | `genero` (nunca obrigatório), `grau_de_parentesco`, `usa_uniforme` | **troca de fase** (6 em 6 meses até 2 anos, anual depois), reposição no tamanho, volta às aulas | dado de criança pelo responsável |
| Moda feminina e masculina | A `perfil_moda` | `tamanho_superior`, `tamanho_inferior`, `numeracao_calcado` | `estilo`, `ocasiao_proxima` + `data_ocasiao`, cores que evita | volta ao estoque no tamanho, campanha da ocasião 30 dias antes sem desconto | |
| Calçados | A | `numeracao` (33 a 46) | `largura`, `uso_principal`, `km_por_semana` | reposição de tênis a cada 500 a 800 km | |
| Pet | B `pet` via `tutor` | `nome`, `especie`, `porte` (`mini` a `gigante`) | `nascimento_mes_ano`, `racao_atual` + `tamanho_da_embalagem`, `raca`, `castrado`, `necessidade_especial` | **reposição por consumo** (porte × embalagem, lembrete 5 dias antes), filhote/adulto/sênior, aniversário do pet | opcionais só com uso planejado |
| Beleza | A `perfil_beleza` | `tipo_de_pele`, `preocupacao_principal` | `tipo_de_cabelo` + química, `tom_de_base`, `rotina` | rotina certa, cross-sell por rotina, reposição exata do tom | pele e cabelo são atributo de produto, não saúde |
| Suplementos | A `perfil_suplementos` | `objetivo`, `dose_diaria` | `tamanho_do_pote` (do pedido), `treinos_por_semana`, `restricao_alimentar` | reposição por consumo (pote ÷ doses), cross-sell whey → creatina | restrição é preferência; não pergunte doença |
| Bebê e maternidade | B `bebe` via `responsavel` | `nascimento_mes_ano` ou `data_prevista` | `nome`, `fase_fralda` | automação por idade (gestação, RN, 3, 6, 12 meses), troca de tamanho de fralda | só a data prevista da gravidez; pausar se a cliente pedir |
| Casa e decoração | B `projeto`/`comodo` | `tipo`, `fase` (`planejando` a `pronto`) | `estilo`, `previsao_de_entrega_do_imovel`, `mora_em` | automação por fase, campanha de mudança, cross-sell por cômodo | |
| Óptica | B `receita` | `validade`, `tipo_de_lente` | `tipo_de_descarte` | renovação de receita 30 dias antes (vale 1 ano), reposição de lente por descarte | grau é saúde: não coletar |
| Joias, presentes, flores | B `pessoa_presenteada` via `presenteia` | `nome`, `relacao`, `data_comemorativa` | `estilo` | data pessoal 15 e 5 dias antes, sem desconto, sem repetir o presente; Dia das Mães só para quem tem `mae` | terceiro: "a pessoa não recebe mensagens" |
| Vinhos, cafés, bebidas | A `perfil_degustacao` | `preferencia`, `consumo_semanal` | `intensidade`, `ocasiao` | reposição, clube, curadoria por perfil | `maior_de_18` (boolean com data), não a idade |
| Esporte e outdoor | B `equipamento` + A atleta | `tipo`, `modalidade`, `data_evento` | `marca_modelo`, `ano`, `km_rodados`, `nivel` | peças por quilometragem, campanha da prova do cliente | |
| Auto e moto | B `veiculo` | `tipo`, `modelo`, `ano` | `marca`, `km_atual` + `data_km`, `uso` | compatibilidade (zera devolução), revisão por km | placa e chassi fora |
| Eletrônicos | B `dispositivo` | `tipo`, `marca_modelo` | `ano`, `uso`, `data_compra` | acessório compatível, garantia estendida antes de 12 meses, upgrade aos 3 anos | |
| Livros, papelaria, cursos | A | `ritmo_de_leitura`, `formato` | gêneros, `para_quem` (se filhos, `crianca`) | lançamento por gênero, clube por ritmo | |
| Alimentos, mercado, assinatura | A + produtos | `tamanho_da_familia`, `frequencia_de_compra` | `restricao` (preferência), `itens_recorrentes` | "sua compra de sempre", reposição por frequência | alergia é saúde: não perguntar |
| Farmácia e saúde | A mínimo | `tem_dependentes`, `categorias_de_interesse` | — | reposição só pelo pedido | quase tudo útil é sensível: não propor |

Vertical fora da tabela, cinco perguntas: compra para si ou para alguém/algo (A ou B)? qual data própria existe? qual consumo dá ciclo? qual atributo evita erro? o que muda o tom? Cada campo com uso em 90 dias. Loja com duas verticais: modele a principal; a outra fica para a rodada seguinte.

### B5. Campo → uso

Cada campo aponta para algo:

- **Audiência** (`references/audiencias.md`): "Criança 3 a 5 anos", "Treina 4+ vezes", "Receita vence em 30 dias". Nome: `Loja | entidade: recorte | canal`.
- **Automação** (`references/jornadas.md`): entrada por audiência da CDP: troca de fase, aniversário, validade, reposição por consumo (dias = embalagem ÷ consumo diário), data pessoal.
- **Personalização**: variável `cdp` com `fieldApiName` ("a ração do Thor") e fallback que caiba na frase.
- **Vitrine e supressão**: só o porte, o tamanho, a espécie, o modelo compatível (Parte A).
- **Atendimento** (`references/bases-de-conhecimento.md`): o que a IA pode perguntar e registrar, e o que nunca registra.

Valor estimado quando houver base (clientes com o campo × ciclo × ticket; devoluções evitadas × taxa de troca); sem base, "a estimar após 90 dias de coleta".

### B6. Formulários e coleta

O MCP não cria nem envia formulário: entregue a especificação (perguntas na ordem, tipo de resposta, campo de destino, obrigatória ou não, convite, motivo, incentivo, consentimento, agradecimento, meta).

| Momento | Envio | O que pede | Meta de resposta (premissa) |
|---|---|---|---|
| Pós-compra (D+1 ou entregue) | email + WhatsApp | a entidade, 3 perguntas | 25 a 40% |
| Boas-vindas | email 2; popup com 1 campo (`references/onsite.md`) | 1 pergunta de perfil | 15 a 25% |
| WhatsApp com botões | atendimento com IA ou campanha | 1 pergunta por mensagem | 40 a 60% |
| Quiz com incentivo | campanha pontual ou onsite | até 5 perguntas, resultado que vale por si | 10 a 20% da base |
| Checkout ou cadastro | plataforma, se permitir | tamanho, numeração | pendência |

Regras: um momento, uma pergunta principal; até 5 perguntas por formulário (completo, 5 a 7, só com incentivo e uma vez); enum com "outro" em vez de texto; pergunte só o que vai usar em 90 dias; diga o porquê e o ganho ("a gente avisa quando a numeração da Maria mudar" converte mais que "complete seu perfil"); convite na voz da loja. No email, resposta em um clique: um link por opção, cada um gravando a resposta.

Exemplos: pós-compra pet ("Quer que a gente avise antes de a ração do Thor acabar?": nome, cão ou gato, porte, ração e saco); boas-vindas beleza ("Sua pele é oleosa, mista, seca ou normal?"); WhatsApp ("Pra te indicar o saco certo: o Thor é de porte pequeno, médio ou grande?").

Plano de 90 dias: ordem dos momentos, meta de preenchimento por campo (ex.: `porte` em 50% dos tutores ativos), medição (respostas ÷ envios; preenchimento antes e depois; receita das audiências da CDP contra as de RFM) e a automação que liga quando a meta chega. Meta não atingida em 60 dias: troque o momento ou o incentivo, não acrescente perguntas.

### B7. Inventário sem dado pessoal

```js
const out = [];
const objs = await tools.call_tool({ capabilityId: "list_custom_objects", input: {} });
for (const o of objs.items || []) {
  const row = { api: o.objectApiName, label: o.objectLabel, ownership: o.ownership };
  try {
    const s = await tools.call_tool({ capabilityId: "get_custom_object_schema", input: { objectApiName: o.objectApiName } });
    row.fields = (s.fields || []).map(f => ({ api: f.fieldApiName, type: f.scalarFieldType, enum: (f.enumOptions || []).map(e => e.optionApiName) }));
    row.rels = (s.relationships || []).map(r => r.relationshipApiName + "→" + r.targetObjectApiName + " " + r.cardinality);
  } catch (e) { row.schemaError = String(e).slice(0, 120); }
  try {
    const q = await tools.call_tool({ capabilityId: "query_custom_object_records", input: { objectApiName: o.objectApiName, limit: 200 } });
    const it = q.items || []; row.total = q.totalRecords ?? it.length; row.fillPct = {};
    for (const f of row.fields || []) row.fillPct[f.api] = it.length ? Math.round(100 * it.filter(x => x.values && x.values[f.api] != null && x.values[f.api] !== "").length / it.length) : null;
    row.last = it.map(x => x.updatedAt || x.createdAt).filter(Boolean).sort().slice(-1)[0] || null;
  } catch (e) { row.queryError = String(e).slice(0, 120); }
  out.push(row);
}
const src = await tools.call_tool({ capabilityId: "list_custom_object_audience_sources", input: {} }).catch(() => ({}));
return { objects: out, audienceSources: (src.sources || []).map(x => ({ id: x.id, api: x.apiName || x.objectApiName })) };
```

Leitura: classifique cada objeto como operacional (pedidos de ERP, loja física, tarefas), perfil (A), entidade (B) ou teste (nome "teste", 0 registros). Campo com menos de 30% preenchido na amostra não sustenta audiência: vira meta de coleta. Última atualização há mais de 90 dias: objeto abandonado. Objeto fora de `audienceSources` precisa ser habilitado como fonte na interface. Campo com nome ou opção que sugira saúde, origem racial, religião, vida sexual ou biometria (`cor_de_pele`, `condicao`, `alergia`): marque "sensível: confirmar base legal e finalidade" e não use em audiência até lá. Os valores dos registros nunca saem do `execute`.

### B8. Privacidade (LGPD)

- **Criança e adolescente** (art. 14): coleta pelo responsável, consentimento destacado (checkbox obrigatório: "Sou responsável por esta criança e autorizo a Loja a guardar estes dados para avisar sobre tamanhos e novidades. Posso pedir a exclusão quando quiser."), primeiro nome e mês/ano por padrão (dia só se houver campanha de aniversário), nunca contato nem mensagem para a criança. Exclusão a pedido: `delete_custom_object_record`.
- **Sensíveis** (art. 5º II): não proponha. Se o usuário pedir, explique em duas linhas, ofereça a alternativa de preferência (restrição alimentar em vez de alergia; tipo de pele em vez de condição) e só registre com a base legal que ele escrever, consentimento destacado e finalidade única.
- **Terceiro adulto** (presenteado): "Vou usar só para lembrar você das datas; a pessoa não recebe mensagens nossas."
- **Dado da própria pessoa**: a frase do formulário diz o uso; basta o consentimento de marketing já existente.
- **Minimização e retenção**: finalidade escrita por campo; sem uso em 12 meses, candidato a exclusão.
- **Na conversa**: só apiNames, contagens e percentuais; nunca nomes, emails, telefones ou valores de registros.
- **Transparência**: "vimos que o Thor faz 5 anos" só funciona se o tutor contou e lembra que contou.

### B9. Entrega e segunda passagem

Entrega na conversa (arquivo para baixar se longa): o que a loja já tem (objeto, tipo, registros, preenchimento por campo, fonte de audiência ou não); a especificação de cada entidade (apiName, rótulo, `displayField`, campos com tipo, opções `optionApiName: rótulo`, obrigatório, exemplo, finalidade; relacionamentos com `customer` e entre entidades; unicidade); campo → uso; formulários; plano de 90 dias; privacidade; e **"Você cria na interface da Adstart"**: objeto, campos, relacionamentos, formulário ligado ao objeto e a habilitação como fonte de audiência, com os apiNames exatamente como especificados. Pendência comum: `hasCustomObjectRecord` não verificado; até lá, ramificar por audiência.

Depois que o usuário avisar que criou: rode o inventário, compare schema e especificação, aponte o que a interface mudou (apiName, opções) e o que faltou, meça o preenchimento inicial e passe para medir as audiências da CDP (`references/audiencias.md`).

Importação de planilha já coletada (tamanhos, pets do balcão): só com pedido explícito. Mapeie colunas → campos, use a unicidade para não duplicar, crie com `create_custom_object_record` em lotes pequenos e relacione ao cliente pelo campo de email ou telefone que o formulário usa (o `customer` não se consulta por `query_custom_object_records`; sem esse campo, peça o mapeamento ao usuário). Relate contagens e erros, nunca valores.

### B10. Armadilhas

- Modelar tudo no primeiro dia, texto livre onde deveria ser enum, campo sem finalidade (passivo de LGPD, não ativo).
- Criar registros ou "limpar" a CDP sem pedido.
- Prometer "personalização na hora": `variables` não persistem pelo MCP e `hasCustomObjectRecord` não está verificado; o caminho seguro é audiência + variável configurada no editor.
- Ignorar o que já existe: um objeto de perfil com um campo preenchido vale mais que um objeto novo bonito.
