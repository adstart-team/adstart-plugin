# Copywriting de CRM por canal

Toda peça de CRM na Adstart é um texto da loja para um cliente dela. A voz vem de `voz-<slug>.md` (formato em `brand-voice.md`); este arquivo é o **método**: como estruturar a mensagem, como abrir, que prova usar, como criar urgência sem mentir, como personalizar, como escrever número e data em português do Brasil, e o que cada canal exige para o texto chegar e ser lido. As skills de peça leem este arquivo uma vez por sessão e mantêm nas próprias referências só o que é do canal delas (componentes do builder, contrato da Meta, contagem de SMS).

Escreva como a melhor vendedora da loja escreveria para alguém que ela conhece: direto, útil, com um motivo claro para agir agora. O resto é técnica.

## Sumário

1. A estrutura: promessa → motivo → prova → ação
2. Aberturas por arquétipo (assunto, título, primeira linha)
3. Hierarquia de prova
4. Urgência honesta
5. Personalização
6. Formatos em português do Brasil
7. O teste "serve para qualquer loja?"
8. O que nunca escrever
9. Por canal: email, WhatsApp, SMS, push, popup, atendimento com IA
10. Consistência entre as peças de uma campanha

## 1. A estrutura: promessa → motivo → prova → ação

Toda peça, de 60 caracteres ou de 600 palavras, carrega os mesmos quatro elementos nesta ordem, porque é a ordem em que a pessoa decide: "o que eu ganho?", "por que agora?", "acredito?", "o que eu faço?". A seção "Mensagem central" do brief (`message-brief.md`) já vem nesse formato; a peça só a traduz para o tamanho do canal.

| Elemento | O que é | De onde vem no brief | Tamanho por canal |
|---|---|---|---|
| **Promessa** | o que o cliente ganha, em uma frase com número ou nome ("15% off em toda a loja", "Seu carrinho ainda está aqui", "Chegou a linha Terra") | Promessa | email: assunto e h1 · WhatsApp: 2ª linha · SMS: a frase central · push: título · popup: título |
| **Motivo** | por que agora: o prazo, o evento, o estado da pessoa ("até domingo", "você deixou 3 itens", "é a semana do café") | Motivo | email: 1º parágrafo e preheader · WhatsApp: 2ª ou 3ª linha · SMS: o prazo · push: corpo · popup: linha de apoio |
| **Prova** | o dado que sustenta ("4,8 em 2.340 avaliações", "frete grátis acima de R$ 199", "mais de 12 mil pedidos") | Prova e Objeção a responder | email: bloco próprio ou texto pequeno · WhatsApp: meia linha ("como sempre, troca em 30 dias") · SMS: raramente cabe · push: só se couber no corpo · popup: linha de apoio ou texto pequeno |
| **Ação** | um verbo e um destino ("Finalizar compra" → carrinho) | CTA e destino | email: 1 botão · WhatsApp: 1 botão ou 1 pergunta · SMS: 1 link · push: o toque · popup: 1 botão por step |

Regras que vêm da estrutura:

- **Uma promessa por peça.** Duas promessas ("15% off E frete grátis E brinde") dividem a atenção e a pessoa não lembra nenhuma. Se a oferta tem duas partes, uma é a promessa e a outra é prova ou motivo ("15% off. E o frete continua grátis acima de R$ 199.").
- **Uma ação por peça.** Dois botões, dois links ou botão mais pergunta dividem o clique. Links secundários (ajuda, trocas) vão em texto pequeno ou menu, nunca em outro botão.
- **Promessa e ação apontam para o mesmo lugar.** Se o assunto promete cupom, o botão é "Usar meu cupom" e o destino é onde o cupom se aplica, não a home.
- **Motivo verdadeiro ou nenhum.** Sem prazo real, a peça fica sem urgência e sobrevive com promessa e prova. Uma urgência inventada funciona uma vez e custa todas as seguintes.
- **Prova com dado ou nenhuma.** "Milhares de clientes satisfeitos" é ruído; "4,8 em 2.340 avaliações" é prova. Sem o número, pule o bloco. O validador não checa; quem escreve checa.

Depois da ação, e só em email e popup, cabe o **texto de apoio**: o que tira a última dúvida (frete, troca, parcelamento, prazo do cupom, canal de atendimento), em letra pequena, só com o que a loja de fato oferece.

## 2. Aberturas por arquétipo

A abertura é a única parte que todo mundo lê: o assunto do email, a primeira linha do WhatsApp, o título do push, o título do popup. Ela carrega a promessa (ou o motivo, em fluxos comportamentais) e nada mais. Fórmulas por arquétipo, com o que muda por canal; cada exemplo usa a loja fictícia "Casa Verde" e a oferta é ilustrativa, do brief:

| Arquétipo | Fórmula | Email (assunto ≤ 45) | WhatsApp (1ª linha, com a loja) | Push (título ≤ 40) | Popup (título ≤ 7 palavras) |
|---|---|---|---|---|---|
| Carrinho abandonado | estado + convite, sem culpa | "Seu carrinho ainda está aqui" | "Oi, {{1}}! Ana, da Casa Verde. Seu carrinho continua guardado." | "Seu carrinho ainda está aqui" | "Esquecemos alguma coisa?" (exit) |
| Boas-vindas | promessa da marca, não "bem-vindo" | "Café de gente que a gente conhece" | "Oi, {{1}}! Ana, da Casa Verde. Que bom ter você por perto." | "Bem-vinda à Casa Verde" | "10% na sua primeira sacola" |
| Promoção com cupom | número + escopo (+ prazo) | "15% off até domingo" | "Casa Verde: a Semana do Verão termina hoje." | "15% off até domingo" | "15% off em toda a loja" |
| Lançamento / coleção | "Chegou" + nome | "Chegou a linha Terra" | "Oi, {{1}}! Ana, da Casa Verde. Chegou a linha Terra, e você vê antes." | "Chegou a linha Terra" | "Nova coleção: Terra" |
| Recompra / reposição | pergunta de ciclo | "Hora de repor o seu café?" | "Oi, {{1}}! Ana, da Casa Verde. Seu café deve estar acabando." | "Hora de repor o seu café?" | raramente onsite |
| Reativação | tempo + novidade, sem cobrança | "Faz tempo. Muita coisa mudou por aqui" | "Oi, {{1}}! Ana, da Casa Verde. Faz um tempo, né?" | "Faz tempo, né?" | não se aplica |
| Pós-compra (útil) | o estado do pedido ou a utilidade | "Seu pedido saiu para entrega" · "Como preparar o seu café" | "Casa Verde: seu pedido saiu para entrega." | "Seu pedido saiu para entrega" | não se aplica |
| Navegação abandonada | o interesse, sem "vimos que" | "Ainda pensando nisso?" | não recomendado | "Ainda pensando nisso?" | não se aplica |
| Data comercial | o sentimento da data + a oferta | "Dia das Mães: presente que chega a tempo" | "Casa Verde: Dia das Mães chegando, e a gente entrega até sexta." | "Chega antes do Dia das Mães" | "Presente de Dia das Mães até sexta" |
| Aviso de frete (onsite) | o limiar | — | — | — | "Frete grátis acima de R$ 199" |

O que vale para todas as aberturas:

- **Específica, não temática.** "15% off até domingo" diz o benefício e o prazo; "Promoção especial" diz o tema. "Chegou a linha Terra" diz o nome; "Novidades" não diz nada.
- **Um gancho só**: benefício, novidade, lembrete ou pergunta. Não empilhe ("Novidade + cupom + frete grátis!").
- **Sem culpa, sem cobrança, sem "vimos que você olhou".** O cliente não quer saber que foi observado; quer saber o que ganha.
- **Sem caixa alta, sem "!!!", sem emoji em sequência**, sem "GRÁTIS", "URGENTE", "IMPERDÍVEL": pesam no filtro de spam e cansam. Um emoji único, e só se a voz da loja usa, vai no fim da frase, nunca no assunto do email.
- **Nome da pessoa na abertura** funciona em lembrete e reativação; em promoção soa forçado. Regras em "Personalização".

A segunda linha (preheader do email, corpo do push, linha de apoio do popup, 2ª linha do WhatsApp) traz a **segunda informação mais importante**: o código, o prazo, a objeção removida. Nunca repete a abertura.

## 3. Hierarquia de prova

Prova é o que faz a pessoa acreditar na promessa. Em ordem de força, com o que cada uma exige para entrar numa peça:

| # | Prova | Exemplo | Exige | Fonte no plugin |
|---|---|---|---|---|
| 1 | **Avaliações reais com número** | "4,8 em 2.340 avaliações" | contagem e nota calculadas de uma exportação ou de página pública da loja | `voz-do-cliente-<slug>.md` (parte c) |
| 2 | **Depoimento curto com nome e cidade** | "Chegou em 2 dias e o café é outro nível. Marina, Curitiba" | avaliação real, anonimizada ao primeiro nome e cidade, com autorização implícita de avaliação pública | voz do cliente, avaliações 5 estrelas |
| 3 | **Dado de venda** | "O mais vendido do mês", "mais de 12 mil pedidos entregues" | número do dossiê (seção 3 ou 6) ou `SmartProducts topSelling` | `dossie-<slug>.md`, `catalogo-<slug>.md` |
| 4 | **Promessa da loja** (garantia concreta) | "Troca grátis em 30 dias", "Frete grátis acima de R$ 199", "Em até 6x sem juros" | promessa confirmada em base de atendimento, no site ou pelo usuário | voz do cliente (promessas), kit de marca |
| 5 | **Fato de origem ou processo** | "Torrado na semana", "Feito em pequenos lotes em Minas" | texto do site ou do usuário | `voz-<slug>.md`, seção 1 e 4 |
| 6 | **Promessa da marca** (sem número) | "Café de gente que a gente conhece" | é a frase de identidade; vale em boas-vindas e lançamento, não substitui prova em promoção | `voz-<slug>.md`, seção 1 |

Regras:

- **Uma prova por peça basta**; duas em email longo. A terceira vira ruído.
- **Use a mais forte disponível, nunca a mais forte imaginável.** Sem avaliações contadas, desça para a promessa da loja; não escreva "milhares de avaliações".
- **A prova responde a objeção do arquétipo** (`voz-do-cliente-<slug>.md`, parte b): carrinho pede "e se não servir?" (troca), reativação pede "frete caro" (limiar), boas-vindas pede "é confiável?" (avaliações, tempo de mercado).
- **Prova e segmento**: Campeão e Fiel já acreditam; para eles, prova é novidade ou acesso, não avaliação. Lead e Novo precisam da 1 ou da 4.

## 4. Urgência honesta

Urgência funciona porque a pessoa adia; ela para de funcionar na segunda vez que descobre que era falsa. Regras:

- **Só com fato**: validade do cupom, fim da coleção, prazo de reserva do carrinho que a loja de fato pratica, cutoff de entrega para a data ("peça até terça para chegar antes do Natal"), estoque real quando o catálogo mostra ("restam 8" só com `availableQuantity` do dia).
- **Com data e hora** no formato da seção 6: "até domingo, 23h59", "até 20 out". "Por tempo limitado" não é prazo.
- **Vocabulário permitido**: "até", "termina", "últimas horas", "último dia", "fecha hoje". **Proibido**: "corra", "não perca", "imperdível", "oportunidade única", "só hoje" quando não é só hoje.
- **Uma vez por peça e uma peça por campanha com urgência forte**: a última chamada. Abertura e lembrete trazem o prazo como informação, não como pressão.
- **Escassez só com dado**: "últimas unidades" sem contagem é mentira; com contagem do dia, é informação útil e some da peça quando o estoque repõe.
- **Depois do prazo, a peça morre**: popup com `scheduleEndAt`, campanha `once` com data, base de conhecimento atualizada para "encerrado". Cupom vencido ainda prometido é a reclamação mais frequente do atendimento.

## 5. Personalização

Personalizar é escrever para a situação da pessoa, não colar o nome dela. A audiência e o gatilho já personalizam: um email para "quem comprou café nos últimos 60 dias" pode falar de café sem dizer "você comprou café".

- **Nome** (`{{first_name}}` no email, `{{1}}` como `customerFirstName` em WhatsApp, SMS e push): no máximo uma vez por peça. Funciona em lembrete, reativação e pós-compra; em promoção para a base soa forçado. Escreva a frase para o nome **faltar**: no email, com `fallback` que caiba no mesmo lugar ("{{first_name}}, separamos tudo" com fallback "Oi"); em WhatsApp, SMS e push não há fallback pelo MCP, então a frase precisa sobreviver vazia ("Oi, {{1}}!" vira "Oi, !"; prefira "Oi! Aqui é a Ana" ou aceite o risco só com o usuário sabendo). Detalhes por canal nas skills de peça.
- **O que o template sabe**: só afirme o que a audiência ou a variável garante. "Você deixou 3 itens" só com carrinho real no gatilho; "você é nossa cliente VIP" só com audiência de Campeão; "o tênis azul que você viu" nunca, porque o template não sabe qual é (produtos vêm de `SmartProducts` ou do bloco de produtos, não do texto).
- **Campos da CDP** (categoria favorita, cidade, tamanho): só quando o usuário confirmar que o campo existe e está preenchido na base; senão a frase sai com buraco.
- **Segmento muda o ângulo, não a oferta**: Campeão recebe acesso antecipado e agradecimento, nunca cupom; Novo recebe o incentivo de 2ª compra com prazo; Em risco recebe novidade e benefício médio; Hibernando recebe uma oferta única e a saída honesta. A tabela por segmento está em `politica-de-oferta.md` e em `rfm-e-segmentos.md`; o texto segue a tabela.
- **Gênero**: pelo guia de voz (neutro, feminino, masculino ou pelo nome). Sem decisão, neutro ("boas-vindas", "que bom ter você").

## 6. Formatos em português do Brasil

Os mesmos em todos os canais, para que o cliente leia "R$ 199" no email e "R$ 199" no SMS:

| Coisa | Formato | Observação |
|---|---|---|
| Preço | `R$ 1.284,90` | espaço depois de `R$`; em SMS sem acento continua igual (`R$` é ASCII) |
| Desconto | `15% off` ou `15% de desconto` | o guia de voz escolhe um; `15% OFF` não |
| Parcelas | `em até 6x sem juros` · `6x de R$ 33,32 sem juros` | só com valor real |
| Frete | `Frete grátis acima de R$ 199` | limiar confirmado (voz do cliente ou kit) |
| Data no corpo | `até 20 out` · `até domingo` | mês abreviado sem ponto |
| Data em regra | `20/10` · `até 20/10/2026` | regras do cupom, texto pequeno, SMS |
| Horário | `até 23h59` · `das 9h às 18h` | sem "hs", sem "h:" |
| Prazo de entrega | `Chega até 20 dez` · `em até 3 dias úteis` | só com prazo real |
| Cupom | código em caixa alta no componente ou no texto: `use o cupom VERAO15` | o código é a única caixa alta permitida |
| Rodapé do email | `Você recebe este email porque comprou ou se cadastrou na <Loja>.` | o descadastro o backend adiciona |
| Pontuação | vírgula ou ponto; sem travessão; reticências só se o guia de voz permitir | |
| Números | até dez por extenso em prosa ("três itens"), dígitos para preço, prazo, contagem e qualquer coisa que a pessoa compara | |

## 7. O teste "serve para qualquer loja?"

Antes de fechar qualquer peça, leia o assunto, o título e a primeira linha e pergunte: **isso serviria para qualquer loja?** Se sim, está genérico. Três correções, nesta ordem:

1. **Coloque o nome**: do produto, da coleção, da categoria, do produtor. "Novidades chegaram" → "Chegou a linha Terra".
2. **Coloque o número**: o desconto, o limiar de frete, a contagem de avaliações, o prazo. "Promoção especial" → "15% off até domingo".
3. **Coloque a voz**: uma palavra da marca ou do cliente (`voz-<slug>.md`, seção 5) que outra loja não usaria. "Seu pedido chegou" → "Seu café chegou".

Se depois das três a frase ainda serve para qualquer loja, a peça não tem promessa; volte ao brief.

O mesmo teste vale ao contrário para a voz: leia a peça e pergunte **"isso é da loja ou é da Adstart?"** Palavras de CRM ("lead", "régua", "fluxo", "disparo", "base", "conversão", "ticket", "oportunidade") e qualquer menção a IA, automação ou "nosso sistema" respondem "Adstart" e saem.

## 8. O que nunca escrever

Em nenhum canal, em nenhum tom:

- "Clique aqui" · "Não perca" · "Imperdível" · "Corra" · "Oportunidade única" · "Aproveite agora mesmo" · "Prezado cliente" · "Esperamos que este email o encontre bem" · "Vimos que você olhou"
- Saudação, título e corpo que repetem a mesma frase três vezes
- Promessa que o usuário não aprovou: cupom, prazo, brinde, frete, "últimas unidades"
- Afirmação sobre a pessoa que o template não sabe ("você comprou X", "você é VIP")
- Qualquer coisa sobre a Adstart, IA, automação, "nosso sistema", ou jargão de CRM
- Piada em pós-compra com problema; desculpa em tom de promoção
- Encurtador de terceiros (bit.ly, tinyurl) em qualquer link: operadora filtra, Meta rejeita, cliente não reconhece

## 9. Por canal

O que cada canal exige do texto, além da estrutura comum. As skills de peça têm o detalhe técnico (componentes, contrato, código); aqui fica o que decide se o texto chega e é lido.

### Email (`adstart-email-template`)

O canal com espaço: 1 a 3 parágrafos antes do botão, vitrine, prova, texto de apoio. Assunto ≤ 45 caracteres (o celular corta aí), preheader de 40 a 90 que complementa o assunto, h1 em até 8 palavras sem ponto final, um botão com verbo no infinitivo + objeto ("Finalizar compra", "Ver a coleção"), texto de apoio depois do botão. A pessoa escaneia título, negritos e botão; o corpo é lido por quem já decidiu. Regras de assunto, preheader, h1, corpo e CTA, com o que é específico do builder, em `skills/adstart-email-template/references/copy.md`.

### WhatsApp (`adstart-whatsapp-template`)

O canal mais íntimo e mais caro: a loja paga por conversa, a Meta aprova o texto antes, e um cliente invadido bloqueia o número. O texto precisa de:

- **A loja na primeira linha** ("Casa Verde:" ou "Oi, {{1}}! Ana, da Casa Verde."), porque o cliente decide em 2 segundos se é spam e a loja é o que o faz lembrar que pediu para receber.
- **Até 6 linhas (~400 caracteres)**: motivo, oferta com prazo, prova em meia linha quando houver, e **uma pergunta ou um botão**, nunca os dois e nunca dois botões: a pergunta abre conversa (atendimento humano), o botão fecha a venda; escolha pelo objetivo.
- **Aprovação da Meta**: nenhum placeholder no início nem no fim do body, nenhum par consecutivo (`{{1}} {{2}}`), numeração em ordem, exemplos realistas (a Meta avalia com eles), sem caixa alta além do código de cupom, sem "!!!", sem link encurtado, texto que deixa claro quem envia e por quê, categoria coerente (`marketing` para tudo que tem oferta; `utility` só para atualização de pedido sem frase promocional). Lista completa em `skills/adstart-whatsapp-template/references/aprovacao-meta.md`.
- **Saída honesta** quando couber ("Se já comprou, pode ignorar"): reduz bloqueio.
- Sem fallback de nome pelo MCP: a frase sobrevive ao nome vazio ou vai sem nome.

### SMS (`adstart-sms-template`)

O canal mais curto e mais intrusivo, lido em 3 segundos na tela bloqueada. Só em **última chamada** (a pessoa já conhece a oferta pelo email) e **transacional** (pedido enviado, pagamento pendente). O texto é uma linha na ordem em que a tela corta:

1. **Loja e dois-pontos** ("Casa Verde:"): o número é um shortcode anônimo; sem a loja, é spam.
2. **O fato e a oferta** em uma frase ("15% off com o cupom VERAO15").
3. **O prazo** ("ate hoje 23h59").
4. **Um link**, `https://`, domínio da loja, o mais curto que exista; sem encurtador.
5. **Opt-out** ("Sair: responda SAIR", 20 caracteres) só se a loja tem o fluxo de resposta configurado; prometer saída que não funciona é pior que não prometer.

**Até 160 caracteres** contados com o exemplo no lugar da variável ("Maria"); acima disso a operadora divide em dois segmentos ou corta. **Sem acento nem cedilha**: a tabela GSM-7 não os tem, e um "ã" derruba o limite para 70. Sem emoji (mesmo motivo). Sem caixa alta além do cupom. Nome do cliente raramente compensa os 6 caracteres. Um SMS por semana por pessoa, 9h às 20h, nunca domingo. Modelos contados em `skills/adstart-sms-template/references/modelos.md`.

### Push (`adstart-push-template`)

A peça mais efêmera: ícone, título e uma linha, por alguns segundos. Não convence; **lembra** quem o email do mesmo dia já convenceu.

- **Título ≤ 40 caracteres**: a promessa ou o fato, no espírito do assunto do email; sem "Olá", sem o nome da loja (o ícone assina), sem ponto final.
- **Corpo ≤ 90 caracteres**: a segunda informação (cupom, prazo, objeção removida); uma frase, no máximo duas curtas; **sem link no corpo** (o toque já abre a URL).
- **URL** com UTM do brief, a página mais específica possível; título, corpo e destino apontam para a mesma ação.
- Acento permitido; emoji só se a voz usa, um, no início do título; sem nome (não há fallback). Um push por dia, 8h às 21h, nunca a única peça da campanha. Modelos contados em `skills/adstart-push-template/references/modelos.md`.

### Popup e barra (`adstart-onsite`)

A única peça que o cliente vê antes de ser cliente, e a mais fácil de fazer mal (cobre o produto, aparece no checkout, pede email sem dizer por quê).

- **Título**: a promessa com número, até 7 palavras ("10% na sua primeira compra", "Frete grátis acima de R$ 199").
- **Linha de apoio**: o motivo e o prazo ("só até domingo", "para a primeira compra"), e o que a pessoa vai receber se deixar o email.
- **CTA**: verbo + ganho ("Quero meu cupom", "Finalizar compra", "Ver ofertas"); nunca "Enviar", "OK", "Cadastrar".
- **Recusa sem culpa**: "Agora não", nunca "Não quero desconto".
- **Consentimento em uma frase**: o canal, o conteúdo e que dá para cancelar ("Quero receber ofertas e novidades por email. Posso cancelar quando quiser.").
- **O cupom aparece só no step de sucesso**, e é o mesmo cupom, valor e validade do email e do WhatsApp da campanha. Regras de UX e modelos em `skills/adstart-onsite/references/ux-e-modelos.md`.

### Atendimento com IA (`adstart-knowledge-base-curator`)

O campo `expectedResponseExample` de cada base é a voz da loja respondendo uma pergunta. Mesmo tratamento, mesma assinatura, mesmo vocabulário das peças; tom mais calmo (ninguém pergunta "cadê meu pedido" querendo animação). Estrutura: responde a pergunta na primeira frase, dá o número ou a regra, diz o próximo passo, assina. Três a cinco frases. Nenhuma oferta fora de contexto; o cupom entra só quando a pergunta é sobre ele. As `keywords` usam as palavras do **cliente** (`voz-<slug>.md`, seção 5), com erros e gírias. Formato em `skills/adstart-knowledge-base-curator/references/formato-base.md`.

## 10. Consistência entre as peças de uma campanha

A regra de ouro do brief: a peça muda de tom e de tamanho por canal, **nunca de oferta, prazo ou promessa**. É o que o orquestrador confere no portão 3 e o que o atendimento mais sofre quando falha (cupom diferente no popup e no email é a reclamação número 1). Antes de fechar as peças de uma campanha, leia todas em sequência e confira:

| Item | Igual em todas as peças | Pode variar |
|---|---|---|
| Promessa | a mesma ("15% off em toda a loja") | o tamanho da frase |
| Oferta | código, valor, validade, mínimo, exclusões, letra por letra, iguais ao brief | o formato curto ("ate 20/10" no SMS, "até 20 out" no email) |
| Prazo e hora | os mesmos; peça de última chamada diz "hoje" só no dia | a ênfase (informação na abertura, urgência na última chamada) |
| Destino | a mesma página (ou o carrinho) em todos os canais | UTM por canal |
| Tratamento | "você" ou "tu", "Oi" ou "Olá", gênero: os do guia de voz | — |
| Assinatura | a mesma pessoa ou equipe, no lugar que o canal pede | posição (início no WhatsApp, fim no email) |
| Vocabulário | as palavras da marca (seção 5 do guia), o mesmo nome para o mesmo produto | — |
| Prova | a mesma, quando cabe | pode faltar em SMS e push |
| Palavras proibidas | nenhuma, em nenhum canal | — |

Divergência é defeito, não variação: corrija a peça, não o brief, a menos que o brief esteja errado (aí corrija o brief e todas as peças). O modelo do resumo que o usuário vê está em `skills/adstart-crm/references/portoes.md`, portão 3, "Conferência de voz".
