---
name: adstart-push-template
description: 'Cria e revisa a peça de push notification (web push) de uma campanha na Adstart pelo MCP (create_push_template, list_push_templates) a partir do message brief da campanha e do kit de marca da loja - título até 40 caracteres, corpo até 90, URL de destino (deep link) com UTM, ícone e badge públicos, bodyVariables corretas - e posiciona o push no lugar certo: reforço do mesmo dia de um email, só para quem aceitou push, nunca a única peça da campanha. Use sempre que o usuário pedir para criar, escrever, montar, revisar ou encurtar um push, notificação, web push, "notificação do site" ou "alerta no celular" de uma campanha da Adstart (carrinho, boas-vindas, promoção, lançamento, recompra, reativação, pós-compra, navegação), mesmo que não diga "template" nem "MCP". Produz só a peça: a campanha multicanal (nós, esperas, decisões, outros canais) é da skill adstart-journey-builder. Não use para email, WhatsApp ou SMS.'
---

# Peça de push na Adstart

Um push é a peça mais efêmera do CRM: aparece por alguns segundos na tela do celular ou no canto do desktop, mostra o ícone da loja, um título e uma linha, e some. Quem toca vai direto para a URL. Ele não convence ninguém; ele **lembra** quem já foi convencido pelo email do mesmo dia e está perto de agir. Esta skill existe para que cada push caiba na tela (título ≤ 40, corpo ≤ 90), leve a pessoa para a página certa com rastreamento, mostre a cara da loja e só chegue para quem aceitou receber.

Esta skill produz **a peça**: o template de push. A campanha (nós, esperas, decisões, ramos) é da skill `adstart-journey-builder`, que chama esta para cada nó de push e vincula o id com `nodeOptions.pushNotificationTemplateId`. Nunca crie campanha nem nó aqui; execute `create_push_template` só com pedido explícito do usuário.

## Antes de começar

Leia uma vez por sessão (caminho relativo a esta pasta):

- `../../shared/message-brief.md`: a entrada. Oferta, prazo, destino, UTM e supressões vêm de lá; o push muda tamanho, nunca a oferta.
- `../../shared/politica-de-oferta.md`: tetos por segmento e supressões.
- `../../shared/copywriting.md`: o método de copy comum (promessa → motivo → prova → ação, aberturas por arquétipo, formatos, o que nunca escrever) e a seção "Push" com os 40/90 caracteres, nada de link no corpo e nada de nome da loja no título; a seção 10 é a conferência com as outras peças.
- `voz-<slug>.md` na pasta de trabalho (formato em `../../shared/brand-voice.md`): tratamento, emoji, vocabulário e o exemplo de uma linha para push. Sem ele, a seção "Voz" do kit de marca.
- `references/mcp-workflow.md`: contrato de `create_push_template`, `bodyVariables`, ícone/badge, o que não está verificado.
- `references/modelos.md`: título, corpo e URL prontos por arquétipo, contados.

## Onde o push entra

- **Reforço do mesmo dia**: o email sai às 9h; o push sai entre 12h e 19h para quem está na audiência e aceitou push, repetindo a promessa em uma linha. É o uso que mais converte, porque a pessoa já viu a oferta.
- **Lembrete de prazo**: última hora de uma promoção ou de um carrinho, no mesmo dia do email de última chamada.
- **Comportamental leve**: carrinho (1 a 2 h após o abandono) e navegação abandonada, sem oferta, porque o push é o canal menos invasivo para isso.

Nunca como única peça de uma campanha: a base de push é uma fração da base de email (só quem aceitou no site, muitos em navegador que não abrem mais), e a entrega não é confirmada. Nunca mais de 1 push por dia por pessoa, nem fora de 8h a 21h; registre no brief que o nó de push depende de `isInBusinessHours` ou de uma espera até o horário.

## Fluxo

### 0. Contexto do MCP

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. `get_schema` de `create_push_template` (detail `full`) na primeira vez na sessão. Contrato verificado em 16 out 2026: `name`, `title`, `body` obrigatórios; `bodyVariables`, `url`, `icon`, `badge` opcionais. `references/mcp-workflow.md` é o espelho.
3. `list_push_templates` projetado (id, name, title, body, url, icon). Reaproveite um template igual; use os existentes para ver o ícone que a loja já usa (mesma URL em todos os templates da loja é o esperado).

### 1. Brief

Se houver `brief-<slug>-<campanha>.md` na pasta de trabalho, ele é o brief. Senão, extraia do pedido e pergunte só o que bloquear:

- **Arquétipo e posição**: reforço de qual email, em que horário. Se o pedido for "só um push" sem email, diga que a peça precisa de um email da mesma campanha e ofereça encaminhar à `adstart-email-template`.
- **Oferta e prazo**: os do brief, no formato mais curto correto ("15% off", "até dom 23h59").
- **Destino**: a URL mais específica possível (coleção, produto, carrinho fixo da loja, página do cupom), com UTM do brief (`utm_source=push&utm_medium=crm&utm_campaign=<slug>&utm_content=<etapa>`); não há limite de caracteres na URL, e o backend não acrescenta UTM sozinho em push (não observado nos templates existentes). Link dinâmico de carrinho na `url` **não está verificado**: use a URL fixa do carrinho da loja e registre.
- **Ícone e badge**: URLs públicas `https://`, PNG ou JPG. Ícone: logo da loja quadrado, 192×192 ou maior, fundo sólido (aparece ao lado do texto). Badge: versão monocromática branca sobre transparente, 96×96, usada pelo Android na barra de status; sem badge, o navegador mostra um sino genérico. Sem URL pública, pergunte; o MCP não faz upload.
- **Audiência**: só quem aceitou push (consentimento do navegador). A audiência da campanha carrega essa condição; a skill registra no brief.

Escreva no brief o que o usuário responder, para a próxima skill não perguntar de novo.

### 2. Kit de marca

Procure `voz-<slug>.md` (escrito por `adstart-brand-voice`): dele o push usa tratamento, emoji (se o guia permite, um, no início do título), vocabulário da marca e o exemplo de uma linha para push (seção 9). Do kit de marca `adstart-brand-kit-<slug>.md` (criado pela `adstart-email-template`) saem o logo (URL pública PNG/JPG; o mesmo arquivo serve de ícone) e o badge. Se nenhum dos dois existir, use a seção "Voz" do template `assets/brand-kit-template.md` da skill de email (em `../adstart-email-template/`) com o mínimo e salve. O nome da loja não precisa estar no texto: o ícone e o domínio já identificam o remetente; gaste os caracteres com a promessa.

### 3. Escrever a peça

Parta de `references/modelos.md`. Um push tem três partes e cada uma faz uma coisa:

1. **Título (≤ 40 caracteres)**: a promessa ou o fato, no mesmo espírito do assunto do email ("15% off até domingo", "Seu carrinho ainda está aqui"). Sem "Olá", sem o nome da loja, sem ponto final.
2. **Corpo (≤ 90 caracteres)**: a segunda informação (cupom, prazo, objeção removida) e, se couber, o convite. Uma frase; no máximo duas curtas. Nada de link no corpo: o toque já abre a `url`, e um link em texto vira caracteres mortos.
3. **URL**: o destino com UTM. Título, corpo e destino apontam para a mesma ação.

Regras verificáveis: contagem com exemplos no lugar das variáveis (`{{1}}` → "Maria"), `python3 -c 'import sys; print(len(sys.argv[1]))' "texto"`; acento é permitido (push é UTF-8); emoji só se o kit usa e no máximo um, no início do título; sem caixa alta além de código de cupom; `{{1}}` como `customerFirstName` só se o nome couber e a frase sobreviver vazia ("Maria, seu carrinho fecha hoje" vira ", seu carrinho fecha hoje"), então prefira sem nome; nunca `unknown`.

### 4. Pré-voo

- Título ≤ 40 e corpo ≤ 90, contados com exemplos; o sistema do celular corta além disso e esconde a parte que importa.
- Oferta, cupom e prazo iguais ao brief e ao email do mesmo dia.
- `url` abre, é da loja, carrega as UTMs do brief; um push para o carrinho usa a URL fixa do carrinho.
- Ícone e badge são URLs públicas `https://` e abrem no navegador anônimo.
- Horário e frequência registrados no brief (1 push por dia; 8h a 21h); supressões: comprou desde o email, pedido com problema, já recebeu push hoje.
- Nada sobre Adstart, IA, "sistema"; nada de "lead", "régua", "fluxo"; nada de "Clique aqui" nem das outras palavras de `../../shared/copywriting.md`, seção 8.
- Voz: tratamento, emoji e vocabulário de `voz-<slug>.md`; título no espírito do assunto do email do mesmo dia, com a mesma promessa, oferta e prazo (`copywriting.md`, seção 10).

### 5. Criar (só com pedido explícito)

Siga `references/mcp-workflow.md`: `create_push_template` com `name` (`<Loja> | Push <arquétipo> | <etapa ou data>`), `title`, `body`, `bodyVariables` (`[]` sem variável), `url`, `icon`, `badge`; guarde `pushNotificationTemplateId`. Não há `update_*` nem `delete_*` de push no MCP: um erro vira um template novo. Relate ao usuário: id, nome, título e corpo com as contagens, URL com UTM, ícone/badge, variáveis, pendências (badge faltando, link dinâmico) e que o id vai para `adstart-journey-builder`.

## Limitações verificadas (MCP, 16 out 2026)

- `create_push_template` aceita `badge`, mas `list_push_templates` devolve `icon` e `imageUrl` (imagem grande) e não devolve `badge`: confirme após criar se o badge persistiu. `imageUrl` não é campo de entrada: imagem grande só pela interface.
- `bodyVariables` persiste como `{ type, example, order, fallback: null }`; tipos vistos em push reais: `customerFirstName` e `cartLink` (este no corpo, o que não recomendamos; na `url` não foi verificado).
- Templates padrão da plataforma usam placeholders nomeados (`{{nome_loja}}`, `{{cupom_valor}}`) no título; não são do contrato do MCP, não use.
- Sem rastreamento de entrega ou clique de push em `message_campaign_metrics` (email-first); review por UTM no GA4 (se houver) ou pedidos no prazo.
- Sem `update_*`/`delete_*`; `list_push_templates` não pagina. Criação pelo MCP não foi testada nesta sessão (só leituras).
