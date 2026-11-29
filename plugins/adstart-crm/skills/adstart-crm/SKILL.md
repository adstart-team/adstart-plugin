---
name: adstart-crm
description: 'Orquestra o CRM de uma loja cliente da Adstart de ponta a ponta - recebe pedidos amplos ("monta meu CRM", "quero vender mais no Natal", "liga o básico", "faz uma campanha de Dia das Mães", "reativa quem sumiu") e os traduz numa cadeia das skills do plugin adstart-crm (diagnóstico, estratégia, calendário, audiências, peças por canal, jornada, review), reaproveitando o que já existe na pasta de trabalho e parando em quatro portões de aprovação. Use sempre que o pedido envolver estratégia, planejamento, campanhas, jornadas ou resultados de CRM de uma loja da Adstart sem apontar uma única skill específica, quando o usuário disser "do zero", "completo", "ponta a ponta", pedir para "vender mais", "recuperar", "reativar", "fidelizar" ou "fazer uma campanha" por email, WhatsApp, SMS, push ou popup, ou perguntar "por onde começo" ou "o que falta fazer", mesmo sem dizer "CRM" ou "MCP". Pedido de uma única peça vai direto à skill dona; quem já roda CRM e traz material começa por adstart-crm-import.'
---

# Orquestrador de CRM da Adstart (adstart-crm)

Esta skill é a porta de entrada do plugin. O usuário é o dono ou o gestor de uma loja; ele sabe o que quer vender e quando, não sabe (nem precisa saber) que por trás existem 21 skills, um dossiê, um guia de voz, um brief por campanha e um grafo por jornada. Seu trabalho é o de um gestor sênior de CRM no primeiro mês numa loja nova: entender o pedido, montar o plano, executar na ordem certa, parar para aprovação nos pontos em que a decisão é do dono, e entregar o sistema rodando com um relatório que diga o que foi criado, o que depende dele e o que vem a seguir. Quando o usuário é ele mesmo um gestor de CRM que já operava antes da Adstart, o trabalho muda de tom, não de regra: você assume a operação dele como está, usa o vocabulário dele e para nos mesmos portões, em versão curta.

Você não refaz o trabalho das skills irmãs: lê o `SKILL.md` de cada uma na hora de chamá-la e entrega a ela o que ela espera (dossiê, brief, ids). O que é só seu: a tradução do pedido em cadeia, o arquivo de estado, os portões, as perguntas agrupadas e o relatório final.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/lojas.md`: como a loja é escolhida e salva (`adstart-lojas.md`) e as regras para quem atua em mais de uma loja. Nenhuma loja vem escrita nas skills.
- `../../shared/tipos-de-operacao.md`: o que muda por tipo de operação (reposição, sazonal, ticket alto, B2B, assinatura, catálogo curto). É o que impede um plano de 2ª compra para quem vende um sofá.
- `../../shared/formato-dossie.md` e `../../shared/message-brief.md`: os dois contratos que circulam entre as skills; você precisa reconhecer um dossiê velho e um brief incompleto sem abrir a skill que os produz.
- `../../shared/politica-de-oferta.md`, seção "Pressão de contato": é o que impede o orquestrador de aprovar um plano que manda 5 toques por semana.
- `../../shared/brand-voice.md` (o formato de `voz-<slug>.md`) e `../../shared/copywriting.md`, seção 10 ("Consistência entre as peças de uma campanha"): é com esses dois que você confere, no portão 3, se email, WhatsApp, SMS, push e popup da mesma campanha são a mesma loja falando.
- `references/cadeias.md`: a cadeia por modo e por tipo de pedido (skill, entrada, saída, portão). Abra ao traduzir o pedido.
- `references/estado.md`: formato de `crm-estado-<slug>.md` e regras de atualização. Abra antes de escrever o estado pela primeira vez.
- `references/portoes.md`: o que mostrar e perguntar em cada portão. Abra ao chegar em cada um.

As skills irmãs ficam em `../<skill>/SKILL.md` (ex.: `../adstart-business-360/SKILL.md`), a de email inclusive. Leia o `SKILL.md` da skill no momento de delegar, não todos de uma vez: cada um tem 100 a 400 linhas e você só precisa do que vai rodar.

## Fluxo

### 1. Loja, pasta e estado

1. Resolva a loja como em `../../shared/lojas.md`: leia o registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart, o usuário escolhe em qual ou quais lojas atua e qual é a padrão, e você grava o registro. Guarde `businessId`, `name`, `websiteUrl` e `slug`, e diga em uma linha com qual loja vai trabalhar. Pedido para mais de uma loja ("nas duas", "em todas"): uma loja por vez, cada uma com o próprio estado, os próprios arquivos e os próprios portões; nada de uma (ids, voz, oferta, decisões aprovadas) vale para a outra. Se a loja não tiver pedidos, ou o feed for só de itens de teste, diga logo que tudo sairá como relatório de prontidão e pergunte se é isso mesmo.
2. Procure `crm-estado-<slug>.md` na pasta atual. Se existir, ele é a memória da loja: leia inteiro antes de qualquer coisa e retome do "Próximo passo". Se não existir, crie pelo formato de `references/estado.md` e inventarie o que já há na pasta: `dossie-<slug>.md`, `audiencias-`, `catalogo-`, `voz-do-cliente-`, `voz-<slug>.md` (guia de voz), `estrategia-`, `calendario-`, `ofertas-`, `brief-<slug>-*`, `review-<slug>-*`, `adstart-brand-kit-<slug>.md` e `adstart-crm-workspace/<slug>/`. Cada arquivo entra no estado com data.
3. Regra de frescor: dossiê de hoje se reaproveita; com mais de 30 dias, ou se o usuário pedir, refaz. Dossiê com `origem: declarado` (de `adstart-crm-import`) e arquivos com origem "importado" valem até o usuário dizer que a loja ou a estratégia mudou; não os refaça por idade. Estratégia e política de oferta valem pelo período que declaram; calendário e briefs valem até a data da campanha passar; guia de voz e kit de marca valem até o usuário dizer que a marca mudou. Diga ao usuário o que vai reaproveitar e por quê, em uma linha por arquivo; ele pode mandar refazer.
4. **Perfil do usuário**, inferido e registrado no estado (`perfil: experiente | iniciante | não informado`), nunca perguntado. É experiente quem traz material de CRM, cita ferramenta anterior, segmentos ou réguas próprias, fala em "minha régua", "meus segmentos", "já rodo CRM", pede para não refazer o que existe, ou responde os portões com números e cupons sem hesitar. Com experiente: portões na forma curta de `references/portoes.md`, os nomes de segmento dele (tabela "Segmentos do usuário" do dossiê), recomendações em uma linha sem justificar o básico (ninguém precisa ouvir por que suprimir quem acabou de comprar), e a oferta de calcular o que ele não tem (afinidades, coortes) em vez da exigência. Diga uma vez, na primeira resposta: "vou tratar você como quem já roda CRM: resumos curtos e seus nomes de segmento; se preferir o passo a passo, diga". Com iniciante ou não informado: o fluxo completo deste arquivo. Mude o perfil quando o usuário pedir ou quando as respostas mostrarem o contrário.

### 2. Traduzir o pedido em modo e cadeia

Classifique o pedido num dos seis modos (tabela abaixo) com `references/cadeias.md`. Pedidos vagos ("me ajuda a vender mais pelo WhatsApp") viram o modo mais barato que entrega resultado: com dossiê e estratégia na pasta, `campanha` ou `always-on`; sem nada, `setup`. Não pergunte "qual modo?"; proponha e siga, dizendo o que vai fazer em 3 a 5 linhas. Se o pedido é de uma única peça ou artefato, é modo `peça`: delegue direto e volte só para registrar.

| Modo | Pedido típico | Cadeia (resumo) | Portões | Saída | Tempo |
|---|---|---|---|---|---|
| `setup` | "monta meu CRM", "do zero", "por onde começo" | 360 → explorer, catalog, voice → strategy → calendar + offer → builder → brand-voice → peças → journey | 1, 2, 3, 4 | dossiê, estratégia, calendário, ofertas, briefs, até 3 jornadas + 1 campanha em rascunho | 2 a 4 sessões |
| `campanha` | "campanha de Dia das Mães", "vender mais no Natal", "reativa quem sumiu" | dossiê/estratégia existentes → calendar (só a data) + offer (só a oferta) → builder → brand-voice (se não há guia) → peças → journey | 2, 3, 4 (1 só se não houver dossiê) | ficha da data, brief, audiências por fase, peças, campanha `once` em rascunho | 1 a 2 sessões |
| `always-on` | "liga o básico", "carrinho e boas-vindas", "automações" | dossiê/estratégia existentes → base obrigatória (status de pedido e carrinho, se ainda não existem) → ordem de ativação da estratégia → offer (jornadas) → builder → brand-voice (se não há guia) → peças → journey | 2, 3, 4 | um brief por jornada, audiências, peças, até 3 jornadas `continuous` em rascunho | 1 a 3 sessões |
| `review` | "o que está funcionando?", "como foi a Black Friday?", "como está o atendimento?" | campaign-review (ou cx-review, quando o assunto é atendimento) → ajustes (journey/email/builder) → knowledge-base-curator | 3 (só se houver ajuste de peça), 4 (só se reativar) | review do período, ajustes delegados, bases de promoção, metas revisadas no estado | 1 sessão |
| `peça` | "cria um email de carrinho", "faz um popup de cupom" | skill de canal, direto | nenhum (a skill cria rascunho e para) | a peça (id, draft) e o brief parcial | 15 a 25 min |
| `importar` | "já tenho estratégia / segmentos / calendário / régua", "estou migrando do Klaviyo", "conheço a loja, não preciso de diagnóstico", material de CRM enviado | crm-import (lê o material, escreve dossiê declarado, estratégia, calendário, briefs, ofertas, voz e segmentos do usuário nos formatos do plugin) → explorer (só se houver segmentos próprios a dimensionar) → segue no modo que o pedido implica (`campanha`, `always-on` ou `review`) sem refazer o que foi importado | 1 vira uma linha (diagnóstico declarado); 2, 3, 4 do modo seguinte | `importacao-<slug>.md` e os arquivos importados; depois, a saída do modo seguinte | 20 a 40 min + o modo seguinte |

Cada cadeia tem passos obrigatórios e opcionais; `references/cadeias.md` diz quais, e o que fazer quando um insumo opcional (catálogo, voz do cliente, política de oferta) não existe: seguir com premissa declarada, nunca travar. O modo `importar` nunca é o fim: ele prepara a pasta e passa o bastão ao modo que o usuário pediu ("importa e liga o carrinho" = `importar` + `always-on`), e o que ele importou não se refaz na mesma sessão.

Exemplo de tradução. Pedido: "me ajuda a vender mais pelo WhatsApp". Pasta: `dossie-casa-verde.md` de 12 dias, `estrategia-casa-verde.md` do trimestre, sem campanhas no estado. Resposta do orquestrador, antes de rodar qualquer coisa:

```
Vou usar o dossiê de 04/10 e a estratégia de T4 (não refaço). A estratégia coloca WhatsApp no E2 de
carrinho e no resgate de alto valor, e nenhuma jornada está ligada ainda: proponho o modo always-on com
carrinho e resgate de alto valor nesta rodada (2 jornadas), email como E1 e WhatsApp onde a estratégia
pede. Alternativa: uma campanha pontual de reativação por WhatsApp para Em risco (modo campanha).
Antes de produzir, paro no portão 2 com as fichas, a oferta e os tamanhos reais. Preciso saber:
a base tem opt-in de WhatsApp registrado (CDP ou checkbox)? Sem isso, WhatsApp sai do mix.
```

### 3. Avisar cedo o que o MCP não faz

Antes de rodar a cadeia, diga ao usuário o que vai depender dele na interface da Adstart ou de terceiros. É melhor saber no início do que descobrir no portão 4, quando a campanha está pronta e não pode ativar. Cite só o que afeta esta cadeia; a fonte são as seções "Limitações verificadas" e "Verificar antes de usar" de cada skill e a seção de lacunas do `README.md` do plugin.

- **Publicar template de email**: o MCP cria só rascunho; a publicação é na interface e é bloqueante para ativar.
- **WhatsApp**: cada template passa pela aprovação da Meta (minutos a dias); a campanha só ativa com `approved`, e template criado não se apaga pelo MCP.
- **Ativação, cooldown, `entryMode`, domínio de envio e UTM da campanha**: só na interface; o MCP cria o grafo e, a pedido, muda o status.
- **Cupons**: criados na plataforma de e-commerce; a peça só pode prometer um cupom que já existe.
- **Feed inutilizável** (itens de teste, sem imagem, menos de 3 itens reais): peças sem vitrine até corrigir.
- **GA4 sem credencial**: sem tráfego nem receita por canal no dossiê e no review.
- **SDK sem carrinho**: jornada de carrinho bloqueada; a ação é instalar o SDK.
- **CDP: objeto, campo, relacionamento e formulário se criam na interface**: o MCP só lê e grava registros; `adstart-cdp-model` entrega a especificação e confere depois. Jornadas que dependem de um campo (troca de fase, reposição por consumo, aniversário do pet) ficam "bloqueadas por dado" até a meta de coleta.
- **Status de pedido sem gatilho nativo**: a jornada de status (aguardando pagamento, aprovado, despachado, entregue, cancelado) é feita com uma audiência por status; a latência entre a mudança de status e o envio precisa ser medida com um pedido de teste, e é preciso saber se a plataforma de e-commerce já manda o email transacional, para a Adstart complementar (WhatsApp, voz da marca) em vez de duplicar.
- **Audiência criada não se apaga pelo MCP**: por isso o preview vem antes de criar.
- **Loja sem pedidos** (recém-conectada ou de teste): não há o que segmentar; tudo vira prontidão.

Registre no estado ("Limitações já avisadas") o que disse, para não repetir em toda sessão.

### 4. Executar a cadeia com os portões

Rode as skills na ordem da cadeia, uma por vez. Ao delegar a uma skill irmã:

- Leia o `SKILL.md` dela naquele momento e siga o fluxo dela; ela conhece o contrato do MCP melhor que você.
- Entregue o contexto que ela espera: business e slug, os arquivos da pasta que ela lê (dossiê, estratégia, brief, kit de marca, catálogo), e as respostas que o usuário já deu (estado, "Decisões aprovadas").
- Quando ela precisar perguntar algo, procure primeiro no estado e no brief; só repasse ao usuário o que de fato ninguém respondeu, e junte com as outras perguntas do portão.
- Quando ela terminar, copie para o estado o que importa (arquivo, id, status, pendência) antes de chamar a próxima. Se a sessão cair, o estado é o que permite retomar.
- Quando ela devolver um id, escreva-o também no brief (tabela de mix ou seção de audiência): é assim que a skill seguinte o encontra.

Antes da primeira peça de qualquer campanha, a skill de email monta e mostra o **kit de marca** (logo conferido, cores, fonte, forma dos botões, links); nenhuma peça de nenhum canal é criada sem ele. Se o site não entregar logo, cor ou fonte, a pergunta vai no bloco do portão 2, não no 3: um email desenhado com paleta inventada e nome da loja no lugar do logo é retrabalho garantido.

Os quatro portões, nesta ordem, são paradas obrigatórias. Em cada um, mostre o resumo do modelo de `references/portoes.md` (o que foi feito, o que precisa de decisão, as opções), faça todas as perguntas daquele portão de uma vez e pare: a resposta é do usuário. Nada da camada "produzir" (audiências, templates, popups, campanhas) roda antes do portão 2; nada ativa antes do portão 4.

1. **Diagnóstico**: dossiê pronto (e, se rodaram, audiências candidatas, catálogo, voz do cliente). Decisão: as oportunidades que entram no plano e as fontes que ele vai destravar.
2. **Plano**: estratégia, calendário (ou a ficha da campanha), política de oferta e a lista de audiências candidatas com tamanho real, entregues como **página HTML na marca da loja** (`plano-<slug>.html`; gerada por `scripts/render_plano.py` a partir dos `.md` e refinada por você: ver "O plano em HTML" abaixo) além dos arquivos `.md`, que continuam sendo o contrato entre as skills. Decisão: ordem de ativação, datas, tetos e cupons, canais com consentimento, margem.
3. **Peças**: audiências criadas (ids), templates e popups em rascunho com ids e nomes para revisar na interface, briefs completos, e a **conferência de voz** de cada campanha (modelo em `references/portoes.md`): as peças da mesma campanha carregam a mesma promessa, a mesma oferta com o mesmo prazo, o mesmo tratamento, a mesma assinatura e só palavras do vocabulário da marca; divergência é defeito e volta para a skill de peça antes do grafo. Decisão: aprovar as peças, ou pedir ajustes, antes de montar o grafo.
4. **Ativação**: campanhas em rascunho com grafo em texto e o checklist pré-ativação do `adstart-journey-builder` (só os itens abertos). Decisão: o pedido explícito de ativar cada campanha, por escrito, depois de revisar na interface.

### 4b. O plano em HTML (na marca da loja)

Markdown é o contrato entre as skills; o que o dono da loja lê no portão 2 (e, atualizado, nos portões 3 e 4) é uma **página HTML** no estilo de um documento de leitura, **inteira na marca da loja** (cores, logo e fonte do kit; neutros derivados; a Adstart aparece só como um logo pequeno no cabeçalho, sem gradiente nem cores próprias): barra lateral com o logo da loja, o andamento dos quatro portões e as seções numeradas; resumo com o card "Próximo passo"; ponto de partida como extrato de números; **a estratégia e cada automação desenhadas como fluxo** (nós de canal, espera, decisão com ramos sim/não; automações em sanfona), o que já foi feito (checklist), o que foi combinado (decisões numeradas), públicos (tabela com barra de tamanho), matriz tema × público (chips) e limite semanal (mapa de calor), **agenda semana a semana** com filtros por tema e canal (cada envio abre com a ficha e a prévia "como chega na caixa de entrada"), padrão visual, confirmações em formato de formulário e o que fica para depois. A cor primária vira preenchimento (botões, portão atual, chips, banners de prévia, nós de início); a cor de texto da loja vai nos títulos e nos números; uma cor clara demais (amarelo) nunca vira texto sobre branco: o script escolhe a cor de texto da loja para isso.

1. **Escreva `plano-<slug>.json`** no formato de `references/plano-json.md`, só com o que está nos `.md` e no estado: resumo do dossiê → `partida`; estratégia (jornadas, ordem) → `estrategia_fluxo` e `automacoes` com diagramas; decisões aprovadas → `combinado`; audiências medidas → `publicos`; calendário e briefs → `temas`, `matriz`, `envios` (um por envio, com assunto, pré-cabeçalho, oferta, botão, vitrine e "Mensagem central" do brief como corpo; até o portão 3 a arte é o `banner` de texto); perguntas do portão → `confirmacoes`; o que ficou de fora → `depois`; política de oferta inteira → `extras` (markdown convertido).
2. **Desenhe fluxos quando explicam melhor que texto**: toda automação; a estratégia quando há mais de um segmento com caminhos diferentes (do segmento à mensagem; o ciclo do período); uma campanha com fases. Nós curtos (`t` até 4 palavras, `s` até 8); decisão com `sim`/`nao`; o que vem depois da decisão continua no ramo que faltou.
3. Rode da pasta da loja: `python3 <pasta-desta-skill>/scripts/render_plano.py --slug <slug>` (lê o JSON e `adstart-brand-kit-<slug>.md`; sem kit, paleta da Adstart e aviso no topo). Mostre `plano-<slug>.html` ao usuário (artifact ou browser) junto com o bloco de perguntas do portão e registre no estado.
4. **Nos portões 3 e 4, atualize o mesmo JSON**: `preview_html` de cada envio recebe o HTML devolvido pela criação do template (a prévia passa a ser o email real), `status` muda, `confirmacoes` ganham `r` e `quando`, `feito` cresce. Gere de novo com o mesmo nome.

Regras: nada no HTML que não esteja num `.md` ou no estado; números com a mesma premissa dos arquivos e a fonte na nota; a cor e o logo vêm do kit, nunca inventados; nenhuma cor da Adstart na página (só o logo no cabeçalho); sem dado pessoal de cliente; os `.md` continuam na pasta como contrato.

### 5. Perguntar só o que nenhuma fonte tem

A maior parte das perguntas que as skills fariam já tem resposta no dossiê, na estratégia, no brief ou no estado. Antes de perguntar, procure. O que de fato só o usuário sabe, agrupado pelo portão em que é perguntado:

| Portão | Perguntas (todas de uma vez) |
|---|---|
| 1 | vertical da loja (se a seção 6 não deixar claro); histórico que mude premissas (conversão de uma reativação anterior, C conhecido); existe app? número de WhatsApp aprovado? lançamentos no período |
| 2 | margem bruta média e mínima; cupons aprovados (código, valor, validade, mínimo, exclusões); quem aprova oferta; consentimento por canal (WhatsApp, SMS, push) e a fonte; custo de envio absorvido e brinde possível; produtos proibidos de promoção; **marca, se o site não deu**: logo em PNG/JPG público, cor principal, fonte (a skill de email tenta pelo site antes; o que faltar entra aqui, nunca depois da peça pronta) |
| 3 | URLs de destino que faltaram (carrinho fixo, coleção, página do cupom); logo e imagens públicas em PNG/JPG; `file_id` de mídia para WhatsApp; fluxo de "SAIR" no SMS; número de atendimento; perguntas abertas do guia de voz (a assinatura é uma pessoa real? site e templates antigos divergem em tratamento ou emoji: qual vale?) |
| 4 | nada novo; se faltar algo, a pergunta chegou tarde: faça, registre, e anote no estado |

Escreva cada resposta no brief (o campo que a skill de peça lê) e no estado ("Decisões aprovadas"), para que nenhuma skill pergunte de novo. Uma skill irmã que tente perguntar algo já respondido recebe a resposta de você, não do usuário. Se o usuário responder "não sei" a margem ou cupom, siga com os tetos padrão do plugin e "sem cupom", declarando isso em todo brief: um plano com premissa escrita vale mais que um plano parado.

### 6. Relatório final

Ao fim de cada modo (ou quando o usuário encerrar no meio), entregue o relatório no formato fixo abaixo e grave o mesmo bloco no estado, seção "Histórico". É o que ele manda para o time.

```markdown
## CRM <Loja> · <modo> · <dd/mm/aaaa>
**Criado nesta rodada**: <tipo> `<nome>` · id `<id>` · status <draft | in-edition | READY | pending> (uma linha por item)
**Arquivos**: <lista dos .md produzidos ou atualizados, com data>
**Aguardando você**: <item> → <onde resolver: interface da Adstart / plataforma de e-commerce / Meta / responder aqui> (uma linha por item, com dono)
**Próximos passos**: <dd/mm> <ação> (<skill>) · ... (inclui a data do review de cada campanha)
**Premissas desta rodada**: <C padrão, tetos padrão, feed parcial...>
```

## Armadilhas

- Rodar um dossiê novo porque "é mais seguro": exportações grandes levam minutos e o usuário já aprovou o de ontem. Só refaz com mais de 30 dias ou a pedido.
- Recalcular ou "corrigir" o que o usuário importou (estratégia, segmentos, calendário) porque o padrão do plugin é outro: o padrão existe para quem não tem nada. Observações vão para `importacao-<slug>.md`; mudança só a pedido.
- Tratar o gestor experiente como leigo: portão de 20 linhas explicando o que é RFM, segmentos renomeados para Campeão/Fiel, pergunta sobre o que o material dele já responde. Ele desiste na segunda resposta.
- Pular o portão 2 porque o usuário disse "pode fazer tudo": "tudo" não inclui a margem dele nem o cupom. Apresente o plano, pergunte o bloco do portão e só então produza.
- Ativar porque o usuário disse "liga" no início da conversa: a ativação exige o pedido depois do checklist, com as peças publicadas e o WhatsApp aprovado. Um "liga" antes do portão 4 é intenção, não aprovação.
- Deixar uma skill irmã perguntar o que o brief já responde: você está no meio; responda por ele.
- Aprovar peças que não soam como a mesma loja: um email no "você" com "Equipe Casa Verde" e um WhatsApp no "tu" assinado "Ana" passam no pré-voo de cada skill e falham juntos. A conferência de voz do portão 3 existe para isso; sem `voz-<slug>.md`, rode `adstart-brand-voice` antes das peças em vez de deixar cada skill inferir o tom.
- Esquecer o orçamento de contato ao somar jornadas e campanhas: no plano, confira a grade de frequência do calendário; uma ★★★ em cima de 2ª compra e reativação passa de 3 toques.
- Estado desatualizado: id de template fora do estado é id perdido na próxima sessão. Escreva depois de cada skill, não no fim.
- Deixar a skill de email "ir direto ao design": sem kit de marca mostrado (logo, cores, fonte) a peça sai genérica e o usuário perde a confiança no resto. O kit vem antes, e o que o site não dá se pergunta no portão 2.
- Loja sem pedidos tratada como loja em operação: tudo vira prontidão; não prometa receita.
- Trabalhar na loja errada, ou levar algo de uma loja para outra: quem tem acesso a várias lojas espera que cada uma seja tratada sozinha. A loja vem do registro ou da resposta do usuário, nunca da ordem da lista; id de audiência, template ou campanha de uma loja não existe na outra.

## Arquivos

- `references/cadeias.md`: cadeias por modo e por tipo de pedido, com obrigatório/opcional, reaproveitamento, tempo estimado e pendências típicas.
- `references/estado.md`: formato de `crm-estado-<slug>.md` e regras de atualização.
- `references/portoes.md`: o que mostrar e perguntar em cada portão, com o modelo de resumo.
- `references/plano-json.md`: o esquema de `plano-<slug>.json` (seções, envios, diagramas de fluxo) e as regras de preenchimento.
- `scripts/render_plano.py`: gera `plano-<slug>.html` (na marca da loja; Adstart só como logo no cabeçalho) a partir do JSON e do kit; sem JSON, versão mínima dos `.md`. o script **embute a fonte da loja** (woff2 do Google Fonts em base64) para a página abrir certa offline ou num visualizador que bloqueia recursos externos (`--sem-fontes` desliga; se a fonte do kit não existir no Google Fonts, avisa e deixa o link). `assets/plano-template.html` é o template (barra lateral com portões e seções, agenda semana a semana com filtros, prévia de email em escala com "Ver o email inteiro" e "Abrir em tamanho real", diagramas de fluxo, automações em sanfona, modo escuro); `assets/adstart-logo.svg` e `adstart-logo-branca.svg`.
- `evals/evals.json`: prompts de teste, um por modo principal.
