---
name: adstart-whatsapp-template
description: 'Cria, revisa e acompanha a aprovação da peça de WhatsApp (template da Meta) de uma campanha na Adstart pelo MCP (get_whatsapp_template_creation_catalog, create_whatsapp_template_request, get_whatsapp_template_request, get_whatsapp_template), a partir do message brief da campanha e do kit de marca da loja, com categoria, placeholders e body_variables, botões estáticos ou dinâmicos (cartLink, paymentLink, orderTrackingLink, invoiceLink), mídia de header e nome técnico corretos, e um texto que a Meta aprova e que o cliente brasileiro lê sem bloquear. Use sempre que o usuário pedir para criar, escrever, montar, revisar, melhorar, reaproveitar ou "ver se foi aprovado" um template, mensagem ou disparo de WhatsApp de uma campanha da Adstart (carrinho abandonado, boas-vindas, promoção, recompra, reativação, pós-compra), mesmo que ele diga só "manda um zap", "mensagem de WhatsApp" ou "HSM". Produz só a peça - a campanha multicanal é da skill adstart-journey-builder. Não use para email, SMS ou push.'
---

# Peça de WhatsApp na Adstart

Um template de WhatsApp é a mensagem mais cara e mais íntima do CRM: a loja paga por conversa, a Meta precisa aprovar o texto antes de qualquer envio, e um cliente que se sente invadido bloqueia o número, o que derruba a qualidade do número inteiro para todos os outros clientes. Esta skill existe para que cada template saia **aprovável** (regras da Meta), **bem-vindo** (uma mensagem útil, curta, com a voz da loja) e **ligado à mesma oferta** do email e do SMS da campanha.

Esta skill produz **a peça**: o template de WhatsApp, e acompanha a aprovação. A campanha (nós, esperas, decisões `isInBusinessHours`, ramos) é da skill `adstart-journey-builder`, que chama esta para cada nó de WhatsApp e vincula o id com `nodeOptions.whatsappTemplateId`. Nunca crie campanha nem nó aqui; nunca execute `create_whatsapp_template_request` sem pedido explícito do usuário (o template vai para a fila de aprovação da Meta e não há capability para apagá-lo).

## Antes de começar

Leia uma vez por sessão (caminho relativo a esta pasta):

- `../../shared/message-brief.md`: a entrada desta skill. Oferta, prazo, promessa, prova, CTA e supressões vêm de lá; esta skill muda tom e tamanho, nunca a oferta.
- `../../shared/politica-de-oferta.md`: tetos por segmento e pressão de contato (1 WhatsApp promocional por semana).
- `../../shared/copywriting.md`: o método de copy comum (estrutura promessa → motivo → prova → ação, aberturas por arquétipo, prova, urgência, personalização, formatos) e a seção "WhatsApp" com o que o texto precisa para a Meta aprovar e o cliente ler; a seção 10 é a conferência de consistência com as outras peças.
- `voz-<slug>.md` na pasta de trabalho (formato em `../../shared/brand-voice.md`): a voz da loja, com a assinatura e o exemplo de uma linha para WhatsApp. Sem ele, a seção "Voz" do kit de marca.
- `references/mcp-workflow.md`: chamadas exatas, formato de `body_variables` e botões, ciclo de aprovação, erros.
- `references/modelos.md`: body e botões prontos por arquétipo, na hora de escrever.
- `references/aprovacao-meta.md`: o que a Meta rejeita e o que o cliente brasileiro bloqueia; releia no pré-voo.

## Fluxo

### 0. Contexto do MCP

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. Na primeira vez na sessão, `get_whatsapp_template_creation_catalog` com `detailLevel: "full"` (resposta de ~8 KB, cabe inteira). O catálogo é a fonte da verdade; `references/mcp-workflow.md` é um espelho dele verificado em 16 out 2026. Se o catálogo listar tipo de variável, botão ou mídia que a referência não tem, o catálogo manda.
3. `list_whatsapp_templates` projetado (id, name, templateStatus, body cortado em 200 caracteres). Um template `approved` com o mesmo objetivo e a mesma oferta deve ser **reaproveitado**, não recriado: cada criação entra numa fila de aprovação da Meta que leva de minutos a dias, e o nome tem que ser único no business.

### 1. Brief

Se houver `brief-<slug>-<campanha>.md` na pasta de trabalho, ele é o brief. Senão, extraia do pedido e pergunte só o que bloquear:

- **Arquétipo**: carrinho, boas-vindas, promoção, lançamento, recompra, reativação, pós-compra ou navegação (`references/modelos.md`).
- **Posição no fluxo**: WhatsApp quase nunca é a primeira peça. O padrão do plugin é email primeiro e WhatsApp 24 h depois para quem não abriu, ou WhatsApp como canal de alta intenção (carrinho de alto valor, Em risco de alto valor). Se o usuário quer WhatsApp como peça única de promoção para a base inteira, questione: custo por conversa e risco de bloqueio.
- **Oferta e prazo**: os do brief, letra por letra. Sem brief, nunca invente cupom, percentual ou data.
- **Destino do clique**: carrinho → botão dinâmico `cartLink`; pagamento pendente → `paymentLink`; rastreio → `orderTrackingLink`; boleto/fatura → `invoiceLink`; coleção, landing ou home → botão estático com URL real da loja. O backend acrescenta UTMs aos botões estáticos sozinho (`utm_medium=whatsapp`, `utm_campaign=<message_campaign_name>`, `utm_content=<nome do template>`); não coloque UTM na URL à mão.
- **Mídia**: só se o usuário tiver a imagem, o vídeo ou o PDF já hospedados na plataforma (`file_id`); o MCP não faz upload. Sem `file_id`, template sem header, e a mídia vira pendência.
- **Categoria**: `marketing` para tudo que tem oferta, lembrete comercial ou incentivo (é o padrão de CRM: carrinho, promoção, reativação, lançamento, boas-vindas). `utility` só para atualização que o cliente espera de um pedido que já fez (pagamento, envio, rastreio) e sem nenhuma frase promocional, porque a Meta recategoriza ou rejeita utility com oferta. `authentication` nunca em CRM.

Escreva no brief o que o usuário responder, para a próxima skill não perguntar de novo.

### 2. Kit de marca

Procure `voz-<slug>.md` na pasta de trabalho (escrito por `adstart-brand-voice`): dele saem tratamento com gênero, emoji (quais e onde), exclamação, assinatura de WhatsApp ("Ana, da Casa Verde", confirmada pelo usuário), vocabulário da marca e do cliente, as frases certas e erradas e o exemplo de uma linha para WhatsApp (seção 9). Do kit de marca `adstart-brand-kit-<slug>.md` (criado pela `adstart-email-template`) saem nome da loja como o cliente a conhece, links fixos, horário e canal de atendimento. Se nenhum dos dois existir, use a seção "Voz" do template `assets/brand-kit-template.md` da skill de email (em `../adstart-email-template/`) com o mínimo, pela mesma ordem de autoridade (usuário, site, templates aprovados; muitos são testes da plataforma), salve, e diga que `adstart-brand-voice` monta o guia completo. No WhatsApp a voz é a de uma pessoa da loja, não a de um boleto: assinatura com nome quando o guia tiver.

### 3. Escrever a peça

Abra `references/modelos.md` e parta do arquétipo. Estrutura de todo body:

1. **Primeira linha com a loja**: "Casa Verde:" ou "Oi {{1}}, aqui é a Ana, da Casa Verde." O cliente decide em 2 segundos se é spam; a loja na primeira linha é o que o faz lembrar que pediu para receber.
2. **Uma frase com o motivo** (o que ficou no carrinho, o que chegou, o que vence).
3. **A oferta do brief com o prazo**, se houver. Um incentivo só.
4. **Uma pergunta curta ou um botão**, nunca os dois e nunca dois botões de ação: WhatsApp é conversa, e a resposta ("Quer que eu separe?") abre o atendimento; o botão fecha a venda. Escolha pelo objetivo.
5. Linha final curta de saída honesta quando couber ("Se preferir, é só ignorar").

Regras que não se negociam: até 6 linhas (~400 caracteres); placeholders `{{1}}`, `{{2}}` sequenciais, cada um com um item em `body_variables` de tipo conhecido (`customerFirstName`, `cartLink`, `platformOrderId`, `orderTrackingLink`, `paymentLink`, `invoiceLink`, `cdp` com `metadata.fieldApiName`, para o nome do pet, da criança ou o campo de perfil de `cdp-<slug>.md`, sempre com exemplo realista e fallback previsto na frase); **evite `unknown`**, porque exige preenchimento humano antes de cada envio e trava campanhas automáticas; exemplos realistas (`Maria`, `https://loja.com/carrinho`, `12345`), porque a Meta avalia o template com os exemplos; link do carrinho no **botão dinâmico**, não no body (clique mais limpo e sem placeholder no fim da frase); nome técnico `snake_case` único com loja, arquétipo e etapa (`casaverde_carrinho_e2_2026_10`), porque não dá para renomear nem apagar; `message_campaign_name` com o nome da campanha do brief.

### 4. Pré-voo

Confira contra `references/aprovacao-meta.md` antes de qualquer execute:

- Nenhuma palavra em CAIXA ALTA inteira (nem "GRÁTIS", nem o nome do cupom se der para escrever de outro jeito; se o cupom é `VERAO15`, está tudo bem: é um código, não um grito). Sem "!!!", sem sequência de emoji.
- Nenhum placeholder no início nem no fim do body, nenhum par consecutivo (`{{1}} {{2}}`), e o texto continua fazendo sentido se o nome vier vazio ("Oi {{1}}, tudo bem?" vira "Oi , tudo bem?": prefira "Oi, {{1}}!" só se a plataforma tiver fallback; o MCP não expõe fallback, então escreva frases que sobrevivem ao nome vazio).
- Oferta, prazo e cupom iguais aos do brief e aos do email da mesma campanha.
- Categoria coerente: body com oferta → `marketing`.
- Botão: texto com verbo + objeto, 2 a 3 palavras ("Finalizar compra", "Ver a coleção"), nunca "Clique aqui"; URL estática existe e abre.
- Nada sobre a Adstart, IA ou "nosso sistema". Nada de "lead", "régua", "fluxo" nem das outras palavras de `../../shared/copywriting.md`, seção 8.
- Voz: tratamento, assinatura, emoji e vocabulário conforme `voz-<slug>.md`; promessa, oferta, prazo, destino e tratamento iguais ao email e às demais peças da campanha (`copywriting.md`, seção 10).
- Rodapé de opt-out: o backend acrescenta sozinho ("Para não receber mais mensagens responda com 'Desinscrever'", observado nos templates existentes); não escreva outro.

### 5. Criar e acompanhar (só com pedido explícito)

Siga `references/mcp-workflow.md`. Em resumo: `create_whatsapp_template_request` → guarde `requestId` → `get_whatsapp_template_request` até `completed` (ou `failed`, com `message`) → `whatsappMessageTemplateId` → `get_whatsapp_template` e leia `templateStatus`. A request `completed` significa que o template existe na Adstart; **o envio só é possível com `templateStatus: approved`**, e isso é a Meta quem decide (minutos a dias). Não fique em loop de polling do status da Meta: consulte duas ou três vezes com intervalo, depois diga ao usuário como conferir e que `adstart-journey-builder` só deve ativar a campanha com `approved`. `rejected` → corrija conforme `references/aprovacao-meta.md` e crie **outro** nome (não há update de template WhatsApp no MCP).

Relate ao usuário: id do template, nome técnico, categoria, body final, variáveis com tipo, botões, `templateStatus` e o que ficou pendente (mídia, cupom, aprovação).

## Limitações verificadas (MCP, 16 out 2026)

- Não existe `update_*` nem `delete_*` de template WhatsApp pelo MCP; template rejeitado vira um novo com outro nome. Template em `pendingDeletion` foi apagado na interface: a exclusão acontece lá.
- Não existe upload de mídia: `static_file_data` exige `url` e `file_id` de um arquivo já na plataforma.
- `body_variables` não aceita `fallback` pelo contrato (os templates existentes mostram `fallback: null`); escreva para o nome faltar.
- O `footer` de opt-out aparece em todos os templates listados, mas não é campo de entrada: assuma que o backend o adiciona e confirme em `get_whatsapp_template` após criar.
- O rastreamento de clique em botão dinâmico e a conversão por template não estão em `message_campaign_metrics` (email-first); a review de WhatsApp fica por pedidos atribuídos.
- Criação real pelo MCP não foi testada nesta sessão (só leituras); o primeiro `create_whatsapp_template_request` da conta merece um template mínimo para confirmar o contrato.
