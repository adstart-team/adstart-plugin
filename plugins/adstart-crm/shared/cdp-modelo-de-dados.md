# A CDP da Adstart como modelo de dados

A CDP da Adstart não é uma lista de campos extras no cliente: é um **modelo de dados** (como o de um Attio ou de um CRM B2B), em que a loja cria **entidades** (objetos) com campos tipados, **relacionamentos** entre entidades e **formulários** que preenchem registros, enviados pela própria Adstart (email, WhatsApp, link, popup). Isso muda o que o CRM consegue fazer: em vez de "quem comprou ração nos últimos 30 dias", a loja passa a saber "o Thor, labrador de 32 kg, come o saco de 15 kg em 40 dias", e a jornada passa a falar do Thor.

Este arquivo é o contrato comum: como o modelo funciona, o que o MCP faz e não faz, os padrões de modelagem, como cada peça do plugin consome os dados e as regras de privacidade. O playbook por nicho está em `cdp-por-vertical.md`; a skill que desenha o modelo de uma loja é `adstart-cdp-model`.

## 1. Os blocos

| Bloco | O que é | Exemplo (moda infantil) |
|---|---|---|
| **Objeto (entidade)** | uma tabela com `objectApiName`, rótulo, campo de exibição (`displayField`), propriedade (`business` ou `global`) | `crianca` ("Criança"), exibição `nome` |
| **Campo** | coluna tipada: `text`, `email`, `phone`, `number`, `boolean`, `date`, `datetime`, `enum` (opções com `optionApiName` e rótulo) | `nome` (text), `data_de_nascimento` (date), `genero` (enum), `numeracao_roupa` (enum) |
| **Relacionamento** | ligação entre dois objetos, por `relationshipApiName`, preenchida com o `externalRecordId` do registro relacionado | `responsavel` → cliente (`customer`), com `grau_de_parentesco` (enum: mãe, pai, avó, avô, tio, outro) |
| **Restrição de unicidade** | campos que não podem repetir | `email` em `leads` |
| **Registro** | uma linha: `externalRecordId`, `values{}` por `fieldApiName`, `relationships{}` por `relationshipApiName` | a Maria, filha da cliente Ana |
| **Formulário** | página da Adstart que cria ou atualiza registros de um objeto a partir de respostas; enviada por email, WhatsApp, link ou popup | "Conta pra gente sobre quem vai usar a roupa" |
| **Objeto padrão `customer`** (`standard_customer_object`, global) | o cliente unificado: nome, email, telefone, documento, gênero, data de nascimento, LTV, nº de pedidos, 1ª compra, categoria RFM nativa, opt-ins por canal com origem e data | é a âncora: toda entidade da loja se relaciona com ele |

## 2. O que o MCP faz e não faz (verificado em 10 nov 2026, em conta de teste)

| Precisa | Capability | Observação |
|---|---|---|
| Listar objetos | `list_custom_objects` → `items[]` (`objectApiName`, `objectLabel`, `displayField`, `ownership`, `status`) | inclui o `customer` global |
| Ler o schema | `get_custom_object_schema` (`objectApiName`) → `fields[]` (`fieldApiName`, `fieldLabel`, `scalarFieldType`, `requiredStatus`, `enumOptions[]` com `optionApiName`/`optionLabel`), `relationships[]` (`relationshipApiName`, `targetObjectApiName`, `cardinality` como `oneToOne`/`oneToMany`, `requiredStatus`), `uniqueConstraints[]` (`constraintApiName`, `fieldApiNames[]`) | no objeto `customer` global a chamada falhou ("Falha na chamada ao backend"); os campos dele vêm de `list_custom_object_audience_sources` |
| Ler registros | `query_custom_object_records` (`objectApiName`, `limit` 1 a 200, `cursor`, `sortField`+`sortDirection`, `filters[]` de tipo `field`, `relationship` ou `externalRecordId`; operadores `equals`, `contains`, `gte`, `lte`, `in`) → `items[]`, `totalRecords`, `nextCursor` | `totalRecords` dá a contagem sem paginar; a amostra traz dados pessoais: não copie para arquivo |
| Criar, atualizar, inativar registro | `create_custom_object_record` (`values`, `relationships`, `externalRecordId` opcional), `update_custom_object_record` (**substitui**: envie o estado completo), `delete_custom_object_record` | actions: só a pedido explícito; `update` com campo omitido limpa o campo |
| Audiência por campo da CDP | `list_custom_object_audience_sources` → `sources[].id` (= `customObjectDefinitionId`) e `fields[]`; `preview_audience_customers` e `create_audience` com `source: "custom_object"` e filtros `type: "field"` | verificado para campos; **filtro por relacionamento na audiência não está documentado**: para "clientes com filho de 3 a 5 anos", a audiência nasce no objeto `crianca` (campo `data_de_nascimento`) e a plataforma projeta os clientes relacionados; confirme com preview antes de prometer |
| Decisão no grafo | `add_message_campaign_flow_node` com `filter: "hasCustomObjectRecord"` e `metadata` (`source: custom_object_record`, `objectApiName`, `conditions` AND de grupos OR, `equals` com valor fixo ou do contexto do cliente) | shape em `skills/adstart-journey-builder/references/mcp-workflow.md`; **campo de entrada do `metadata` não documentado: verificar antes de usar**; o caminho seguro é a audiência |
| Variável de personalização | `variables[]` de tipo `cdp` com `metadata.fieldApiName` em email, SMS e push | pelo MCP as `variables` não persistem (16 out 2026); configurar no editor e registrar na `description` |
| **Criar objeto, campo, relacionamento, formulário; enviar formulário** | **não existe no MCP** | é feito na interface da Adstart; a skill desenha a especificação, o usuário cria, a skill confere pelo schema e escreve os `apiName` de volta |

## 3. Dois padrões de modelagem

**A. Atributos do cliente** (um objeto de perfil ligado 1:1 ao `customer`, ou campos num objeto `perfil`): o que descreve a pessoa que compra. Moda fitness: `treinos_por_semana`, `esporte_favorito`, `objetivo`, `tamanho`. Beleza: `tipo_de_pele`, `tipo_de_cabelo`, `preocupacao_principal`. Use quando a informação é da própria pessoa e muda devagar.

**B. Entidade relacionada** (um objeto com vida própria, N:1 ou N:N com o `customer`): quando a loja vende para alguém ou algo que não é o comprador, ou quando há mais de um por cliente. Moda infantil: `crianca` (nome, nascimento, numeração, relação com o responsável). Pet: `pet` (nome, espécie, porte, nascimento, ração atual). Auto: `veiculo`. Óptica: `receita`. Decoração: `projeto` ou `comodo`. Presentes: `pessoa_presenteada` com `data_comemorativa`. Use quando o dado tem data própria (aniversário, validade, troca de fase) ou quando um cliente pode ter vários.

Regra prática: se a frase do email é sobre a pessoa ("seu treino"), padrão A; se é sobre outro alguém ou algo ("a Maria faz 4 anos", "a receita do seu óculos vence"), padrão B. Os dois convivem: o `pet` (B) tem `porte`, e o tutor (A) tem `frequencia_de_compra_de_racao`.

Convenções de nome: `objectApiName` e `fieldApiName` em `snake_case`, sem acento, singular para entidade (`crianca`, `pet`), rótulo humano em português; enum com `optionApiName` estável (`labrador`, não `Labrador`) e rótulo bonito; data sempre `date` (não texto); o que vira filtro de audiência é `enum`, `boolean`, `number` ou `date`, nunca texto livre.

## 4. Como cada skill usa o modelo

| Skill | Usa | Como |
|---|---|---|
| `adstart-business-360` | inventário | seção 13 do dossiê: objetos, registros, preenchimento dos campos-chave, relacionamentos, quem alimenta; lacunas para a vertical (`cdp-por-vertical.md`) |
| `adstart-cdp-model` | desenha | `cdp-<slug>.md`: entidades, campos, relacionamentos, formulários, uso de cada campo, plano de coleta, privacidade; confere pelo schema depois que a loja cria na interface |
| `adstart-crm-strategy` | decide | seção "Dados a coletar e o que destravam": quais campos entram no período, meta de preenchimento, jornadas que dependem deles (aniversário, troca de fase, reposição por consumo) |
| `adstart-audience-explorer` / `adstart-audience-builder` | segmenta | `source: "custom_object"` com `customObjectDefinitionId` e filtro `type: "field"`; nome `<Loja> | <entidade: recorte> | <canal>` ("Casa Verde | Criança 3 a 5 anos | email") |
| `adstart-journey-builder` | ramifica e agenda | audiência da CDP como entrada da jornada (data de aniversário, validade, fase); `hasCustomObjectRecord` só depois de verificado |
| Skills de peça | personalizam | variável `cdp` (`fieldApiName`) no assunto e no corpo; o nome da criança ou do pet no lugar de "seu filho" ou "seu pet"; `fallback` que caiba na frase |
| `adstart-onsite` | coleta | popup que pede 1 campo da vertical junto com o email (o campo mais barato de perguntar e mais caro de não ter) e link para o formulário completo |
| `adstart-knowledge-base-curator` | atende | base "o que a IA pode perguntar e registrar" (ex.: porte do pet) e o que nunca registrar |
| `adstart-campaign-review` | mede | preenchimento por campo, taxa de resposta dos formulários, receita das audiências da CDP contra as de RFM |

## 5. Formulários: regras que fazem a diferença

- **Um momento, uma pergunta principal.** Pós-compra: "quem vai usar?" (entidade). Boas-vindas: 1 pergunta de perfil. WhatsApp: 1 pergunta por mensagem, com botões. Formulário completo (5 a 7 perguntas) só com incentivo e só uma vez.
- **Pergunte o que vai usar em 90 dias.** Cada campo do formulário aponta para uma audiência, uma jornada ou uma variável já planejada; campo sem uso não entra (minimização, LGPD art. 6º).
- **Enum em vez de texto.** "Esporte favorito" com 8 opções e "outro"; texto livre não vira audiência.
- **Diga o porquê e o ganho.** "Com a data de nascimento da Maria, avisamos quando a numeração muda" converte mais que "preencha seu perfil".
- **Consentimento específico quando o dado é de terceiro ou sensível** (seção 6).
- **Mapa pergunta → campo → uso** fica em `cdp-<slug>.md` e é o que a skill de peça lê para escrever o convite.

## 6. Privacidade (LGPD) e bom senso

- **Dados de crianças e adolescentes** (art. 14): coletados **pelo responsável**, com consentimento específico e em destaque, no mínimo necessário (primeiro nome, mês e ano de nascimento bastam para numeração e fase; dia só se a loja for usar aniversário), nunca o contato da criança, nunca mensagem dirigida à criança. O responsável pode pedir exclusão: `delete_custom_object_record` a pedido.
- **Dados sensíveis** (art. 5º II: saúde, origem racial, religião, vida sexual, biometria): o plugin **não propõe** campo sensível. Tipo de pele e de cabelo são atributos de produto, não de saúde; "condição de saúde", "gestante", "alergia a medicamento" ficam fora, salvo pedido explícito do usuário com base legal escrita, e aí com consentimento destacado e finalidade específica. Se a loja já tem um campo assim (ex.: `cor_de_pele`), registre no dossiê como "sensível: confirmar base legal e finalidade" e não use em audiência sem essa confirmação.
- **Finalidade e retenção**: cada campo tem finalidade escrita no `cdp-<slug>.md`; dado que não tem uso em 12 meses é candidato a exclusão.
- **Nada de dado pessoal nos arquivos do plugin**: os `.md` guardam apiNames, contagens e preenchimento, nunca nome, email, telefone ou valores de registros.
- **Transparência**: o formulário diz o que vai acontecer com a resposta; o email que usa o dado não "assusta" (dizer "vimos que o Thor faz 5 anos" só funciona se o tutor contou e lembra que contou).
