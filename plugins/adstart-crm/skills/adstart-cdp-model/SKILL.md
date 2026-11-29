---
name: adstart-cdp-model
description: 'Desenha o modelo de dados da CDP da Adstart para o nicho de uma loja - entidades com campos tipados (criança, pet, veículo, perfil fitness), relacionamentos com o cliente, formulários de coleta e o uso de cada campo em audiência, jornada, personalização e vitrine - a partir do playbook por vertical (`shared/cdp-por-vertical.md`) e do que a loja já tem na CDP (`list_custom_objects`). Entrega `cdp-{slug}.md` com a especificação pronta para criar na interface da Adstart (o MCP não cria objeto, campo nem formulário), o plano de coleta por momento e as regras de privacidade. Use sempre que o usuário perguntar "o que coletar dos clientes", "como usar a CDP", "que entidade/objeto/campo criar", "quero saber o tamanho / o pet / o filho / a pele do cliente", "monta o formulário de perfil", "personaliza por X", ou quando a estratégia ou o dossiê apontarem lacuna de dado, mesmo que não diga "CDP" nem "MCP". Só lê a CDP; cria ou atualiza registros apenas com pedido explícito e nunca cria definições.'
---

# Modelo de dados da CDP por nicho (adstart-cdp-model)

Um CRM de e-commerce que só conhece pedidos fala com todo mundo do mesmo jeito. A CDP da Adstart permite entidades, relacionamentos e formulários, então uma loja de moda infantil pode saber que a cliente Ana é mãe da Maria, que a Maria nasceu em março de 2023 e veste 4; uma pet shop pode saber que o Thor, labrador de porte grande, come o saco de 15 kg em 40 dias. Esta skill desenha esse modelo para o nicho da loja, do jeito que um arquiteto de dados de CRM faria: só o que tem uso, com o nome certo, com o formulário que coleta sem atrito e com a privacidade resolvida antes.

O que ela **não** faz: criar objeto, campo, relacionamento ou formulário (o MCP não expõe isso; a loja cria na interface da Adstart a partir da especificação) e criar registros por conta própria (só importação a pedido explícito). Audiências são do `adstart-audience-builder`; jornadas, do `adstart-journey-builder`; peças, das skills de canal.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/cdp-modelo-de-dados.md`: blocos da CDP, o que o MCP faz e não faz, padrões A (atributos) e B (entidade), como cada skill consome, regras de formulário e privacidade.
- `../../shared/cdp-por-vertical.md`: o playbook por nicho; abra a seção da vertical da loja (campo "vertical" do dossiê, seção 3) e, se não houver, a seção "Quando a vertical não está aqui".
- `references/inventario.md`: código de `execute` para listar objetos, schemas, contagens e preenchimento sem trazer dado pessoal.
- `references/formularios.md`: modelos de formulário por momento, textos de convite e de consentimento, e como medir resposta.
- `references/template-cdp.md`: o formato de `cdp-<slug>.md`.

Se existir `dossie-<slug>.md`, use a vertical, os produtos de recompra, os segmentos e a seção 13 (CDP) dele; se existir `estrategia-<slug>.md`, as jornadas planejadas dizem que dados importam primeiro; se existir `voz-<slug>.md`, os convites dos formulários seguem a voz.

## Fluxo

### 1. Business, vertical e o que a loja já tem

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Use o `businessId` e o `slug` dela.
2. Vertical: do dossiê (seção 3), do site ou do usuário. Com mais de uma (moda + pet), modele a principal e diga que a segunda vem na rodada seguinte.
3. Inventário da CDP (código em `references/inventario.md`): objetos, campos com tipo e enum, relacionamentos, restrições, `totalRecords` por objeto e preenchimento dos campos numa amostra de até 200 registros (percentual de nulos por campo). Nada de valor de registro vai para arquivo. Classifique cada objeto: **operacional** (pedidos de ERP, loja física, tarefas), **perfil** (padrão A), **entidade** (padrão B), **teste** (nome "teste", 0 registros). Marque campos que parecem sensíveis para a seção de privacidade.
4. Se a loja já tem um objeto do nicho (ex.: `perfil_do_cliente` com `tipo_de_pele`), o modelo parte dele: acrescente, não duplique; proponha renomear só se o apiName for inutilizável, e diga que renomear quebra o que já usa.

### 2. Escolher o padrão e as entidades

Pela seção da vertical em `cdp-por-vertical.md` e pelo método de "Quando a vertical não está aqui": o que o cliente compra para si ou para alguém/algo (A ou B); qual data própria existe; qual consumo dá ciclo; qual atributo evita erro; o que muda o tom. Resultado: 1 a 2 entidades no máximo na primeira rodada (uma de perfil e, se couber, uma relacionada), com os campos ★ do playbook primeiro. Resista a modelar tudo: um modelo com 4 campos preenchidos vale mais que um com 20 vazios.

Para cada entidade, defina: `objectApiName`, rótulo, `displayField`, campos (apiName, tipo, opções de enum com `optionApiName` e rótulo, obrigatório ou não, exemplo), relacionamentos (com `customer` sempre; entre entidades quando houver: `pet` → `racao_atual` produto), restrições de unicidade, e **a finalidade de cada campo em uma frase** ("tamanho: não anunciar o que não existe no tamanho; reposição"). Campo sem finalidade não entra.

### 3. Mapear uso: cada campo aponta para algo

Tabela "Campo → uso" em `cdp-<slug>.md`, com o que a skill dona vai fazer:

- **Audiência** (`adstart-audience-builder`, `source: "custom_object"`, filtro `type: "field"`): "Criança 3 a 5 anos", "Treina 4+ vezes", "Pele oleosa", "Receita vence em 30 dias".
- **Jornada** (`adstart-journey-builder`, entrada por audiência da CDP): troca de fase, aniversário, validade, reposição por consumo (dias = embalagem ÷ consumo diário pelo porte), data pessoal.
- **Personalização** (skills de peça, variável `cdp` com `fieldApiName`): nome da criança ou do pet no assunto; tamanho na vitrine; fallback que caiba na frase.
- **Vitrine e supressão** (`adstart-catalog-intel`, peças): só produtos do porte, do tamanho, da espécie, do modelo compatível.
- **Atendimento** (`adstart-knowledge-base-curator`): o que a IA pode perguntar e registrar (porte do pet) e o que nunca registra.

Estime o valor onde houver base: reposição por consumo (nº de clientes com o campo × ciclo × ticket do item), troca de fase, compatibilidade (devoluções evitadas, se o dossiê tiver taxa de troca). Sem base, "a estimar depois de 90 dias de coleta".

### 4. Formulários e plano de coleta

Modelos em `references/formularios.md`. Para cada momento, um formulário com no máximo 5 perguntas, mapeadas campo a campo, com o convite na voz da loja, o motivo ("para avisar quando a numeração mudar"), o incentivo quando houver (cupom de reposição, frete, conteúdo) e a linha de consentimento certa (dado de terceiro, dado de criança).

| Momento | Quem envia | O que pede | Meta de resposta (premissa) |
|---|---|---|---|
| Pós-compra (D+1 ou na entrega) | email + WhatsApp (jornada de status "entregue" ou pós-compra) | a entidade (quem vai usar, o pet, o veículo), 3 perguntas | 25 a 40% |
| Boas-vindas | email 2 da jornada; popup com 1 campo | 1 pergunta de perfil (esporte, tipo de pele, tamanho) | 15 a 25% |
| WhatsApp com botões | atendimento com IA ou campanha | 1 pergunta por mensagem (porte, tamanho) | 40 a 60% |
| Quiz com cupom | campanha pontual ou onsite | 5 perguntas, perfil completo | 10 a 20% da base; alta qualidade |
| Checkout / cadastro (campo extra) | plataforma de e-commerce (se permitir) | tamanho, numeração | depende da plataforma; pendência |

Plano de coleta: ordem dos momentos, meta de preenchimento por campo em 90 dias (ex.: `porte` em 50% dos tutores ativos), quem mede (`adstart-campaign-review`: taxa de resposta por formulário e preenchimento por campo) e o que acontece quando a meta chega (ligar a jornada que depende do campo).

### 5. Privacidade antes de entregar

Confira cada campo contra `cdp-modelo-de-dados.md`, seção 6: dado de criança só pelo responsável e com consentimento destacado, mês e ano por padrão; nenhum dado sensível proposto (saúde, origem racial, religião, vida sexual, biometria), e os já existentes na CDP marcados "confirmar base legal e finalidade"; finalidade escrita por campo; retenção; texto de transparência em cada formulário. Se o usuário pedir um campo sensível, explique em duas linhas, proponha a alternativa de preferência (restrição alimentar em vez de alergia; tipo de pele em vez de condição) e só registre o sensível com a base legal que ele escrever.

### 6. Entregar `cdp-<slug>.md` e a passagem para a interface

Formato em `references/template-cdp.md`. O arquivo tem: inventário atual; entidades com especificação completa (é o que o usuário copia para criar na interface da Adstart); relacionamentos; campo → uso com valor estimado; formulários com perguntas, mapeamento e textos; plano de coleta com metas; privacidade; e **"Depois de criar na interface"**: a lista do que o usuário cria (objeto, campos, relacionamentos, formulários, com os apiNames exatamente como especificados) e o que esta skill faz em seguida.

No chat, 6 a 10 linhas: as entidades propostas e por quê, os 3 campos ★ e o que destravam, o primeiro formulário, as metas de 90 dias, e a frase: "crie na interface da Adstart e me avise; eu confiro o schema, escrevo os apiNames no arquivo e aviso o orquestrador para montar as audiências e as jornadas que dependem disso".

### 7. Depois que a loja criou (segunda passagem)

1. `get_custom_object_schema` de cada objeto novo; compare com a especificação; corrija no arquivo o que a interface mudou (apiName, opções) e aponte o que faltou.
2. Preenchimento inicial: `totalRecords` e nulos por campo (`references/inventario.md`); se a loja tem uma planilha de dados já coletados (tamanhos de clientes, pets cadastrados no balcão), a importação é **a pedido explícito**: mapeie colunas → campos, use a restrição de unicidade para não duplicar, crie com `create_custom_object_record` em lotes pequenos, relacione pelo `externalRecordId` do cliente (obtido por `query_custom_object_records` no objeto `customer`? Não: o cliente padrão não se consulta assim; relacione pelo campo de email/telefone que o formulário usa, ou peça o mapeamento ao usuário), e registre contagens e erros, nunca valores.
3. Passe o bastão: `adstart-audience-explorer` para medir as audiências da CDP; o orquestrador registra `cdp-<slug>.md` no estado e agenda a jornada que o campo destrava quando a meta de preenchimento chegar.

## Armadilhas

- Modelar a CDP inteira no primeiro dia: 20 campos vazios; comece pelos ★ com formulário pronto.
- Texto livre onde deveria ser enum: "esporte favorito" em texto não vira audiência.
- Campo sem finalidade escrita: entra por "pode ser útil" e nunca é usado; é passivo de LGPD, não ativo.
- Perguntar à criança, ou sobre a criança sem consentimento destacado do responsável.
- Propor dado sensível porque a vertical "pede" (farmácia, saúde): o plugin não propõe; o usuário decide com base legal.
- Criar registros ou "limpar" a CDP sem pedido: inativar registro é irreversível na prática.
- Copiar valores de registros (nomes, emails, respostas) para `cdp-<slug>.md` ou para o chat: só apiNames, contagens e percentuais.
- Prometer "personalização na hora" sem lembrar que `variables` não persistem pelo MCP e que `hasCustomObjectRecord` ainda está "verificar": o caminho seguro é audiência + variável configurada no editor.
- Esquecer o que já existe: `perfil_do_cliente` com um campo preenchido vale mais que um objeto novo bonito.

## Arquivos

- `references/inventario.md`: código de `execute` para inventário e preenchimento, sem dado pessoal.
- `references/formularios.md`: modelos por momento, convites, consentimento, medição.
- `references/template-cdp.md`: formato de `cdp-<slug>.md`.
- `evals/evals.json`: prompts de teste.
