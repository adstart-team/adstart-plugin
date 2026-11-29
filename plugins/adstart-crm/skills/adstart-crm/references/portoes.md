# Os quatro portões de aprovação

Um portão é uma parada em que a decisão é do dono da loja, não do orquestrador: quais oportunidades perseguir, quanto de margem gastar, se a peça representa a marca, se a campanha pode ir para a base. Em cada portão o orquestrador faz três coisas, nesta ordem: mostra um resumo curto do que foi feito, lista o que precisa de decisão com as opções, e faz todas as perguntas daquele portão num único bloco. Depois para. Nada da camada "produzir" roda antes do portão 2; nada ativa antes do 4.

Dois princípios valem para todos:

- **Resumo curto**: 10 a 20 linhas no chat; o detalhe está nos arquivos, e o usuário abre se quiser. Um portão que despeja o dossiê inteiro não é lido.
- **Perguntas agrupadas**: tudo que nenhuma fonte tem, de uma vez, com o motivo em meia linha ("margem: define o teto de desconto por segmento"). O que foi respondido vai para o brief e para o estado; pergunta repetida em portão posterior é falha do orquestrador.

## Modelo de resumo (comum aos quatro)

```markdown
## Portão <n>: <Diagnóstico | Plano | Peças | Ativação> · <Loja> · <dd/mm/aaaa>

**Feito**: <3 a 6 linhas: o que foi produzido, com arquivo ou id>
**Reaproveitado**: <arquivos existentes usados, com data> (ou "nada")
**Para decidir**:
1. <decisão> · opções: <a | b | c> · recomendação: <a, porque ...>
2. ...
**Preciso de você** (nenhuma fonte tem):
- <pergunta> (<por que importa, meia linha>)
- ...
**Avisos**: <o que o MCP não faz e afeta a próxima etapa; só o que ainda não foi avisado>
**Se aprovar**: <o que roda a seguir, em uma linha, com tempo estimado>
```

O usuário pode responder "aprovado" e só as perguntas; o orquestrador assume as recomendações para o resto e registra isso em "Decisões aprovadas" com a nota "recomendação aceita por silêncio".

## Portão 1: Diagnóstico

**Quando**: depois de `adstart-business-360` e das skills de entendimento que rodaram (`adstart-audience-explorer`, `adstart-catalog-intel`, `adstart-voice-of-customer`). Em `campanha` e `always-on` com dossiê válido na pasta, este portão vira uma linha ("dossiê de dd/mm reaproveitado; oportunidades #1, #3 aprovadas em dd/mm") e não para, salvo se o usuário pedir.

**Dossiê declarado** (`origem: declarado`, de `adstart-crm-import`): o portão também vira uma linha e não para: "diagnóstico declarado por você em dd/mm (fontes: ...); o plugin pula o raio-x; o que ele acrescentaria, quando quiser: afinidades, coortes de recompra, sazonalidade por hora, ruptura por SKU e a divergência com o RFM nativo (20 a 60 min de exportações)". Para só se faltar algo que bloqueie o modo seguinte (nenhum canal com consentimento conhecido, nenhuma data, nenhum segmento); as inferências a confirmar de `importacao-<slug>.md` vão junto com as perguntas do portão 2. Se `adstart-audience-explorer` mediu os segmentos do usuário, mostre declarado × real em uma tabela de uma linha por segmento.

**Mostrar**:
- Resumo executivo do dossiê (as 5 a 8 frases da seção 1), sem reescrever.
- Tabela das 5 maiores oportunidades: # · oportunidade · segmento · tamanho · receita potencial · premissa principal · skill que executa.
- Fontes que faltaram (GA4, estoque, carrinho no SDK, categorias) e o que cada uma destrava.
- Se rodaram: veredito do feed (usável / parcial / inutilizável), divergência dossiê × plataforma nas audiências (base total e por segmento), os 3 temas da voz do cliente e as promessas confirmadas.
- Loja sem pedidos ou base pequena: dizer no topo que é relatório de prontidão.

**Decidir**:
1. Quais oportunidades entram no plano (recomendação: o top 5 do dossiê, menos as bloqueadas por dado).
2. Quais fontes o usuário vai destravar antes do plano (GA4, `categories.csv`, SDK) e quais ficam como premissa.
3. Se a divergência dossiê × plataforma for > 50%: confirmar a integração de clientes antes de seguir.

**Perguntar** (só o que o dossiê não tem): vertical da loja se a seção 6 não deixar claro; histórico que mude as premissas (conversão de uma reativação anterior, C conhecido); existência de app e de número de WhatsApp aprovado; lançamentos previstos no período.

**Não perguntar**: nada sobre margem ou cupom (é do portão 2); nada sobre links ou imagens (portão 3).

## Portão 2: Plano

**Quando**: depois de `adstart-crm-strategy`, `adstart-campaign-calendar` (período inteiro em `setup`; só a data em `campanha`; nenhum em `always-on`), `adstart-offer-policy` e da lista de audiências candidatas com tamanho real (`audiencias-<slug>.md` do explorer ou previews feitos pela estratégia). É o portão mais importante: tudo que custa dinheiro (desconto, WhatsApp, horas de produção) é decidido aqui.

**Entregar como página**: `plano-<slug>.html` (na marca da loja; Adstart só como logo no cabeçalho), gerado por `scripts/render_plano.py` a partir de `plano-<slug>.json` (`references/plano-json.md`): ponto de partida, estratégia e automações como diagramas de fluxo, decisões, públicos, matriz tema × público, calendário clicável com cada envio como prévia + ficha, confirmações (o bloco de perguntas deste portão) e o que fica para depois. O resumo abaixo vai no chat; a página carrega o detalhe. Os `.md` continuam na pasta como contrato; nos portões 3 e 4 o mesmo JSON é atualizado (prévias reais, status, respostas).

**Mostrar**:
- Diagnóstico da estratégia (as 5 a 8 linhas da seção 1) e os objetivos com meta e baseline (seção 2), em tabela.
- Ordem de ativação das jornadas (seção 4), com status de cada uma (pronta / bloqueada por dado) e o mês previsto.
- Calendário: tabela do primeiro mês (ou a ficha da campanha pedida): data, fase, segmento, canal, oferta, heróis.
- Tabela de tetos por segmento da política de oferta, marcando "tetos padrão do plugin" se a margem não foi informada.
- Audiências candidatas: nome padrão · segmento · total real (preview) · estimado no dossiê · observação. Marque as que ficarão abaixo de 50 clientes.
- Orçamento de contato: a semana mais carregada da grade, por segmento, e os ajustes feitos.
- Briefs que serão escritos (um por campanha e por jornada), com o que ainda está "pendente" neles.

**Decidir**:
1. Ordem de ativação e quantas jornadas no primeiro mês (recomendação: a da estratégia, máximo 3).
2. Datas do calendário que entram e as que ficam como teste com audiência pequena.
3. Tetos de oferta por segmento (aceitar os calculados ou ajustar) e quais campanhas levam cupom.
4. Canais: WhatsApp em quais etapas (custo e aprovação da Meta), SMS sim ou não, push só se há app.
5. Audiências a criar (recomendação: as das jornadas e campanhas aprovadas, mais a de supressão por opt-in).

**Perguntar** (bloco único; inclui o que a marca exige para as peças: logo em PNG/JPG público, cor principal e fonte, quando o site da loja não entregou, porque nenhuma peça é desenhada sem kit de marca):
- Margem bruta média e margem mínima aceitável (define o teto por segmento; sem ela, tetos padrão e a política diz isso).
- Cupons já aprovados ou em circulação: código, valor, validade, mínimo, exclusões (o MCP não cria cupom; a peça só pode prometer o que existe).
- Quem aprova oferta (vai no campo "aprovado por" de todo brief).
- Consentimento por canal: a base tem opt-in de WhatsApp e SMS? De que fonte (`standard_customer_object`, checkbox do site)? Sem isso, WhatsApp e SMS saem do mix.
- Custo médio de envio absorvido e brinde possível, se a política for usar frete ou brinde.
- Produtos proibidos de promoção e lançamentos com data.
- Limiar de frete grátis atual do site, se a seção 10 não encontrou.

**Avisar**: cupons se criam na plataforma de e-commerce; WhatsApp depende de aprovação da Meta por template; audiência criada pelo MCP não se apaga (por isso o preview vem antes); SDK sem carrinho bloqueia a jornada de carrinho.

**Ao aprovar**: escreva as respostas em `ofertas-<slug>.md` (margem, cupons), nos briefs (oferta, aprovador, canais) e no estado; marque os briefs com "aprovado por: <nome>" onde couber. Só então a camada produzir começa.

## Portão 3: Peças

**Quando**: depois de `adstart-audience-builder` (audiências criadas, ids no brief), de `adstart-brand-voice` (`voz-<slug>.md`, se ainda não existia), das skills de peça (`adstart-email-template`, `adstart-whatsapp-template`, `adstart-sms-template`, `adstart-push-template`, `adstart-onsite`) e antes do `adstart-journey-builder`. Em `review`, só se houve ajuste de peça.

**Mostrar**:
- Kit de marca em 5 linhas (logo, cor primária, destaque, tom, assinatura) na primeira rodada da loja; depois só "kit de dd/mm".
- Guia de voz em 4 linhas (os três traços, a posição nos eixos, tratamento e assinatura, as perguntas abertas) na primeira rodada; depois só "voz de dd/mm".
- Audiências criadas: nome · id · customersCount (e divergência com o preview, se houver) · reaproveitadas · não criadas e por quê.
- Peças, uma linha por peça: canal · nome · id · brief · status (draft / pending Meta / sem status) · o que revisar na interface (o MCP não gera link direto: diga o nome exato para achar em Templates ou em Onsite).
- Para cada email: assunto, preheader e a lista de blocos em uma linha; para WhatsApp: body e botões; SMS: body com contagem; push: título e corpo com contagem; popup: tipo, gatilho, páginas, agenda, cupom.
- Pendências registradas nas `description` dos templates (link fixo do carrinho, `{{first_name}}` a configurar, imagem faltando).
- **Conferência de voz**, uma por campanha (modelo abaixo): as peças lidas em sequência são a mesma loja falando? Promessa, oferta com prazo, destino, tratamento, assinatura e vocabulário iguais; nenhuma palavra fora do guia de voz nem da lista de `../../shared/copywriting.md`, seção 8. É a reclamação nº 1 do atendimento quando a oferta diverge entre canais, e o sinal mais claro de "email de IA" quando o tom diverge.

**Decidir**:
1. Aprovar cada peça ou pedir ajuste (a correção de email é `update_email_template_from_builder_document` com o mesmo id; WhatsApp rejeitado ou errado é um template novo com outro nome; SMS e push não têm update: erro vira template novo). Toda divergência da conferência de voz é um ajuste obrigatório antes do grafo: o orquestrador devolve a peça à skill dona com a linha da tabela que falhou; se a divergência estiver no brief (oferta escrita de dois jeitos), corrige o brief e todas as peças.
2. Publicar os emails na interface e, se for o caso, publicar o popup (`publish_onsite_popup`, a pedido).
3. Montar o grafo de quais campanhas agora (recomendação: todas as do plano cujas peças foram aprovadas).

**Perguntar** (bloco único, e só o que as skills de peça não conseguiram resolver sozinhas): URLs de destino que faltaram (carrinho fixo da loja, coleção, página do cupom); logo e imagens públicas em PNG/JPG (hero, ícone e badge de push); `file_id` de mídia já na plataforma para WhatsApp; fluxo de "SAIR" configurado para SMS; número de atendimento para a assinatura; as perguntas abertas de `voz-<slug>.md` (seção 10: a assinatura é uma pessoa real? site e templates antigos divergem em tratamento, emoji ou nome das coisas: qual vale?). Até a resposta, as peças seguem a ordem de autoridade do guia (o site vence os templates antigos).

**Avisar**: publicação de email e de popup não passa pelo MCP (email: interface; popup: `publish_onsite_popup` a pedido); WhatsApp fica `pending` até a Meta aprovar e não há como apagar um template pelo MCP; feed parcial significa vitrine com curadoria manual.

**Ao aprovar**: estado com todas as peças e status; briefs com os ids na tabela de mix; conferência de voz registrada no estado ("voz ok" ou as divergências corrigidas, por campanha); respostas sobre a voz escritas em `voz-<slug>.md` (tirando a marca de inferido) e em "Decisões aprovadas"; "Próximo passo: journey-builder".

### Conferência de voz (modelo do resumo que o usuário vê)

Uma tabela por campanha, com uma coluna por peça. O orquestrador preenche lendo as peças (assunto, preheader e textos do email; body e botão do WhatsApp; body do SMS; título e corpo do push; textos do popup) contra o brief e contra `voz-<slug>.md`. Linhas em que tudo bate recebem "ok"; linhas com divergência mostram o trecho de cada peça, para o usuário ver o problema sem abrir nada.

```markdown
**Conferência de voz · <Loja> | <Campanha>** (guia: voz-<slug>.md de dd/mm)
| Item | Email | WhatsApp | SMS | Push | Popup | Veredito |
|---|---|---|---|---|---|---|
| Promessa ("15% off em toda a loja") | ok | ok | ok | ok | ok | ok |
| Oferta: código, valor, validade, mínimo, exclusões | ok | ok | "ate 19/10" | ok | **"até 20/10"** | corrigir popup (brief: 19/10) |
| Destino | /verao | /verao | /verao | /verao | /verao | ok |
| Tratamento e gênero | você | você | você | — | você | ok |
| Assinatura | Equipe Casa Verde | **Ana, da Casa Verde** | Casa Verde: | — | Casa Verde | ok (o guia prevê Ana no WhatsApp) |
| Vocabulário da marca | "sacola" | **"carrinho"** | — | "sacola" | "sacola" | corrigir WhatsApp (guia: "sacola") |
| Emoji e exclamação | 0 / 1 | 0 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | ok (guia: até 1 exclamação) |
| Palavras proibidas | nenhuma | nenhuma | nenhuma | nenhuma | **"imperdível"** | corrigir popup |
| Prova | 4,8 em 2.340 avaliações | "troca em 30 dias" | — | — | — | ok |
**Resultado**: 3 ajustes antes do grafo (popup: validade e "imperdível"; WhatsApp: "carrinho" → "sacola"). Devolvidos a adstart-onsite e adstart-whatsapp-template.
```

O que cada linha confere está em `../../shared/copywriting.md`, seção 10 (o que precisa ser igual e o que pode variar por canal). Peça que não existe na campanha fica com "—". Sem `voz-<slug>.md`, a conferência compara as peças entre si e com a seção "Voz" do kit, e o resumo diz que a voz foi inferida por cada skill; nesse caso recomende rodar `adstart-brand-voice` antes da próxima campanha.

## Portão 4: Ativação

**Quando**: depois de `adstart-journey-builder` ter criado as campanhas em rascunho e conferido o grafo com `get_message_campaign_graph`. É o único portão em que a decisão é "sim, ativa" por escrito, campanha a campanha.

**Mostrar**, por campanha:
- Nome · id · gatilho e agendamento (`cart` / `audience` + `continuous` / `once` com `scheduledTime` em Brasília) · audiência (nome, id, customersCount) · `audienceEnrollmentMode`.
- Grafo em texto (nó → nó, com ramos), como o journey-builder entrega.
- Checklist pré-ativação de `../adstart-journey-builder/references/checklist-pre-ativacao.md`, **só os itens abertos**, separados em bloqueantes (email em draft, WhatsApp não approved, audiência zerada, `initialNodeId` nulo, edge de decisão com `null`) e avisos (cooldown, `entryMode`, domínio de envio, UTM, supressão de opt-out não no grafo).
- Data do review (`adstart-campaign-review`) e a métrica de sucesso do brief.
- Base de conhecimento da promoção: se há cupom, dizer se a base existe (`adstart-knowledge-base-curator`) ou se a IA de atendimento vai negar o cupom.

**Decidir**:
1. Resolver os bloqueantes (publicar email, aguardar Meta, corrigir grafo) ou ativar só as campanhas sem bloqueante.
2. Ativar: pedido explícito, por campanha, depois de o usuário ver as peças na interface. "Pode ativar as três" vale; "liga" dito no início da conversa não vale.
3. Agendamento de promoções `once`: confirmar a data e a hora em Brasília antes de ativar.

**Perguntar**: nada novo. Se faltar algo, o orquestrador falhou em um portão anterior; pergunte, registre e anote no estado que a pergunta chegou tarde.

**Avisar**: a ativação em si (`update_message_campaign` com `status: "active"`) é a única action que muda o que o cliente final recebe; depois dela, pausar é pela interface ou pelo journey-builder a pedido. Cooldown e `entryMode` não passam pelo MCP: sem configurar na interface, a campanha pode reincluir o mesmo cliente.

**Ao aprovar**: journey-builder ativa; estado com status `active` e data; "Próximo passo: review em dd/mm (campaign-review)"; relatório final do modo.

## Perfil experiente

Quando o estado diz `perfil: experiente` (o usuário já operava CRM, trouxe material ou pediu para não refazer o que existe), todo portão sai na **forma curta** por padrão: "Feito" em 2 a 3 linhas, "Para decidir" só com a recomendação em meia linha cada (sem explicar o porquê do básico), "Preciso de você" idêntico (as perguntas não encolhem; o que encolhe é a didática), "Avisos" só do que ele ainda não ouviu. Vocabulário: os nomes de segmento dele (tabela "Segmentos do usuário"), os nomes de jornada dele, a ferramenta anterior como referência quando ajudar ("o equivalente do seu flow de carrinho no Klaviyo"). Não explique RFM, supressão de quem comprou, orçamento de contato nem por que WhatsApp precisa de opt-in; cite a regra em meia linha só quando ela mudar uma decisão dele ("5 toques/semana para VIP passa do orçamento padrão; mantenho o seu e registro o risco?"). Ofereça o que ele não tem (dossiê calculado, voz por canal) em uma linha, sem condicionar o avanço.

## Quando o usuário quer pular um portão

Ele pode aprovar rápido, não pular. A forma curta de cada portão é: resumo em 5 linhas + o bloco de perguntas. O que não se negocia: nenhuma action de criação antes do portão 2 respondido (margem ou "tetos padrão", cupons ou "sem cupom", canais com consentimento), e nenhuma ativação sem o pedido explícito do portão 4 com os bloqueantes fechados. Explique em uma linha por que (desconto e envio custam dinheiro e reputação de domínio, e audiência e template criados não se apagam pelo MCP) e siga.
