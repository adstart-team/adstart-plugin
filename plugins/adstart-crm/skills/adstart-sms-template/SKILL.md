---
name: adstart-sms-template
description: 'Cria e revisa a peça de SMS (template) de uma campanha na Adstart pelo MCP (create_sms_template, list_sms_templates) a partir do message brief da campanha e do kit de marca da loja, garantindo o que um SMS de loja precisa para converter sem queimar a base - até 160 caracteres contados, nome da loja no início, um único link rastreável, prazo real, opt-out quando a loja tem o fluxo, horário comercial, e uso restrito a última chamada e transacional. Use sempre que o usuário pedir para criar, escrever, montar, revisar, encurtar ou "caber em 160" um SMS, torpedo ou mensagem de texto de uma campanha da Adstart (carrinho, boas-vindas, promoção, lançamento, recompra, reativação, pós-compra), mesmo que não diga "template" nem "MCP". Produz só a peça: a campanha multicanal (nós, esperas, decisões, outros canais) é da skill adstart-journey-builder. Não use para email, WhatsApp ou push.'
---

# Peça de SMS na Adstart

O SMS é o canal mais curto, mais intrusivo e mais caro por caractere do CRM: 160 caracteres, sem imagem, sem botão, lido em 3 segundos na tela bloqueada, e a operadora cobra por segmento. Ele converte muito bem quando diz **quem**, **o quê**, **até quando** e **onde** em uma linha, e queima a base quando vira promoção semanal. Esta skill existe para que cada SMS saia dentro do limite, com a oferta exata do brief e com uma única ação.

Esta skill produz **a peça**: o template de SMS. A campanha (nós, esperas, decisões `isInBusinessHours`, ramos) é da skill `adstart-journey-builder`, que chama esta para cada nó de SMS e vincula o id com `nodeOptions.smsTemplateId`. Nunca crie campanha nem nó aqui; execute `create_sms_template` só com pedido explícito do usuário.

## Antes de começar

Leia uma vez por sessão (caminho relativo a esta pasta):

- `../../shared/message-brief.md`: a entrada. Oferta, prazo, link, supressões e UTM vêm de lá; o SMS muda tamanho e tom, nunca a oferta.
- `../../shared/politica-de-oferta.md`: tetos por segmento e supressões obrigatórias.
- `../../shared/copywriting.md`: o método de copy comum (promessa → motivo → prova → ação, formatos em português, o que nunca escrever) e a seção "SMS" com a ordem da linha, os 160 caracteres, o link único e o opt-out; a seção 10 é a conferência com as outras peças.
- `voz-<slug>.md` na pasta de trabalho (formato em `../../shared/brand-voice.md`): tratamento, vocabulário da marca e o exemplo de uma linha para SMS. Sem ele, a seção "Voz" do kit de marca.
- `references/mcp-workflow.md`: chamadas, formato de `bodyVariables`, o que o MCP não oferece (link curto, opt-out, encoding).
- `references/modelos.md`: um SMS pronto e contado por arquétipo.

## Quando o SMS entra (e quando não)

Use SMS em dois papéis, e questione qualquer outro pedido:

1. **Última chamada** de uma campanha que já passou por email (e, se houver, WhatsApp): fim da promoção, cupom vencendo, carrinho na última janela. A pessoa já conhece a oferta; o SMS só lembra o prazo.
2. **Transacional**: pagamento pendente, pedido enviado, troca aprovada, retirada disponível. Útil, esperado, sem oferta.

Não use SMS como primeira peça de promoção, para navegação abandonada, para newsletter, nem mais de 1 vez por semana por cliente. Para Hibernando, nenhum SMS em jornada de reativação: quem não abre email não vai gostar de ser achado no celular, e o custo é o mesmo. A única exceção é a última chamada de uma campanha de calendário aprovada pelo usuário (saldão, Black Friday), para quem não tem email nem WhatsApp, como `adstart-campaign-calendar` prevê.

## Fluxo

### 0. Contexto do MCP

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. `get_schema` de `create_sms_template` (detail `full`) na primeira vez na sessão: o contrato é mínimo (`name`, `body`, `bodyVariables`) e pode ganhar campos; `references/mcp-workflow.md` é o espelho verificado em 16 out 2026.
3. `list_sms_templates` projetado (id, name, body, tipos de variável). Serve para reaproveitar um template igual e para ler como a loja já escreve (com ou sem acento, com ou sem "SAIR").

### 1. Brief

Se houver `brief-<slug>-<campanha>.md` na pasta de trabalho, ele é o brief. Senão, extraia do pedido e pergunte só o que bloquear:

- **Papel**: última chamada ou transacional (acima). Se o pedido for outra coisa, diga por que não e proponha a peça certa (email ou push).
- **Oferta e prazo**: os do brief, letra por letra, no formato mais curto que continua correto ("15% off", "ate 20/10 23h59").
- **Link único**: o destino do brief (coleção, carrinho fixo da loja, página de pagamento). O MCP **não oferece link curto nem rastreamento próprio de SMS** (verificado: nenhuma capability de encurtador); use o link real da loja, o mais curto que exista, e diga isso ao usuário. Nada de encurtador de terceiros (bit.ly, tinyurl): operadoras brasileiras filtram, e o cliente não reconhece o domínio. UTM do brief só se couber nos 160; senão, registre que o SMS vai sem UTM e a atribuição fica por pedidos no prazo.
- **Opt-out**: "Sair: responda SAIR" só se a loja tem o fluxo de resposta configurado (pergunte; o MCP não expõe isso). Prometer uma saída que não funciona é pior que não prometer: a reclamação vai para a operadora. Sem fluxo, não escreva a frase e registre no brief.
- **Nome e telefone de atendimento** vêm do kit de marca.

Escreva no brief o que o usuário responder, para a próxima skill não perguntar de novo.

### 2. Kit de marca

Procure `voz-<slug>.md` (escrito por `adstart-brand-voice`): dele o SMS usa o tratamento, o nome curto da loja como o cliente a conhece, o vocabulário da marca (o mesmo nome para o mesmo produto que o email usa) e o exemplo de uma linha para SMS (seção 9). Do kit de marca `adstart-brand-kit-<slug>.md` (criado pela `adstart-email-template`) saem o link fixo mais curto e o canal de atendimento. Se nenhum dos dois existir, use a seção "Voz" do template `assets/brand-kit-template.md` da skill de email (em `../adstart-email-template/`) com o mínimo e salve. No SMS a voz encolhe ao essencial: a mesma loja, seca e clara; emoji não (gasta caracteres e força encoding caro), mesmo que o guia permita emoji em outros canais.

### 3. Escrever a peça

Parta de `references/modelos.md`. Ordem fixa, porque é a ordem em que a tela bloqueada corta o texto:

1. **Nome da loja e dois-pontos** no início ("Casa Verde:"): é o remetente, já que o número é um shortcode anônimo.
2. **O fato e a oferta** em uma frase: "15% off com o cupom VERAO15".
3. **O prazo**: "ate hoje 23h59" ou "ate 20/10".
4. **O link**, uma vez, precedido de dois-pontos ou de um verbo curto.
5. **Opt-out**, se existir o fluxo: "Sair: responda SAIR".

Regras verificáveis:

- **Até 160 caracteres** contando o texto final com os exemplos no lugar das variáveis (`{{1}}` → "Maria"). Conte com `python3 -c 'import sys; s=sys.argv[1]; print(len(s), all(ord(c)<128 for c in s))' "texto"` e anote a contagem no relatório. Acima de 160 a operadora divide em 2 segmentos (custo dobra) ou corta.
- **Sem acento nem cedilha**, por padrão. A tabela GSM-7 não tem ã, õ, á, é, í, ó, ú, â, ê, ô, ç, ü; qualquer um deles força UCS-2 e o limite cai para 70 caracteres. O MCP não informa o encoding que o backend usa (**não verificado**); os templates existentes na conta foram escritos sem acento, então siga esse padrão e diga ao usuário que é precaução.
- **Um link**, com `https://`, domínio da loja. O segundo link divide o clique e levanta filtro.
- **Nada de caixa alta** em palavras (código de cupom pode), nem "!!!", nem "GRATIS": filtros de operadora e de aparelho.
- **Variáveis** só as que o MCP preenche: `customerFirstName` está confirmado nos templates existentes; outros tipos (`cartLink`, `platformOrderId`, `orderTrackingLink`, `cdp` com `metadata.fieldApiName`) seguem o mesmo shape, mas o preenchimento no envio de SMS **não foi verificado**: use-os só se o usuário confirmar que já funcionam na conta, e teste com um envio. O nome do cliente raramente compensa 6 caracteres.

### 4. Pré-voo

- Contagem ≤ 160 com exemplos no lugar das variáveis; só ASCII se a regra de acento estiver valendo.
- Loja no início; oferta, cupom e prazo iguais ao brief e ao email da campanha.
- Link existe, abre, é da loja, e não é encurtador de terceiros.
- "Sair: responda SAIR" só com fluxo confirmado.
- Nenhum SMS promocional para quem comprou nos últimos 7 dias, tem pedido com problema, pediu para sair, ou recebeu SMS na semana (supressões no brief).
- Horário: 9h às 20h, dias úteis e sábado de manhã; nunca madrugada nem domingo. Registre no brief que o nó de SMS exige `isInBusinessHours` (decisão da campanha).
- Nada sobre Adstart, IA ou "sistema"; nada de "lead", "régua", "fluxo" nem das outras palavras de `../../shared/copywriting.md`, seção 8.
- Voz: tratamento e vocabulário de `voz-<slug>.md`; promessa, oferta, prazo e destino iguais ao email e às demais peças da campanha, só no formato curto (`copywriting.md`, seção 10).

### 5. Criar (só com pedido explícito)

Siga `references/mcp-workflow.md`: `create_sms_template` com `name` (`<Loja> | SMS <arquétipo> | <etapa ou data>`), `body` e `bodyVariables` (array, `[]` quando não há variável); guarde `smsTemplateId`. Não há `update_*` nem `delete_*` de SMS no MCP: um erro de texto vira um template novo, então o pré-voo é a única chance barata de corrigir. Relate ao usuário: id, nome, body final, contagem de caracteres, encoding (ASCII ou não), variáveis, o que ficou pendente (fluxo de SAIR, UTM, link curto) e que o id vai para `adstart-journey-builder`.

## Limitações verificadas (MCP, 16 out 2026)

- Não existe link curto, rastreamento de clique de SMS, nem gestão de opt-out pelo MCP; `message_campaign_metrics` é email-first.
- `create_sms_template` só tem `name`, `body` e `bodyVariables`; nenhum campo de remetente, encoding, agendamento ou opt-out.
- `bodyVariables` persiste com shape `{ type, example, order, fallback: null, metadata: null }`; só `customerFirstName` foi visto em templates de SMS reais.
- Não há `update_*`/`delete_*` de SMS; `list_sms_templates` não pagina.
- Criação pelo MCP não foi testada nesta sessão (só leituras).
