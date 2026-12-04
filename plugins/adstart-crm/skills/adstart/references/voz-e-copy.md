# Voz e copy

Quando ler: antes de escrever qualquer peça (email, WhatsApp, SMS, push, popup, resposta da IA), quando o usuário pedir o tom de voz ou reclamar que o texto "parece de IA", ou quando a seção 4 do `contexto-da-loja` estiver vazia. Seções 1 a 4: extrair e inferir a voz. Seções 5 a 12: método de copy. Seções 13 a 15: conferência antes de entregar.

Uma campanha sai em até cinco canais e a IA do atendimento responde quem clicou. Se cada peça inferir o tom sozinha, a loja soa como cinco lojas. A voz é decidida uma vez, com evidência e não com adjetivos, e todas as peças leem a mesma.

## 1. Ordem de autoridade

Quando duas fontes divergem, a de cima vence:

1. **O que o usuário disse**, inclusive o que já está na seção 4 do `contexto-da-loja`. Única fonte que não leva marca.
2. **O site da loja**: onde a loja escolheu as palavras com calma. Texto de plataforma não conta.
3. **Templates já publicados ou aprovados na Adstart** (email `published`, WhatsApp `approved`) e respostas-exemplo das bases de conhecimento: como a loja já falou com a base. Muitos são modelos da plataforma ou testes; quando contrariam o site, o site vence.
4. **Avaliações e voz do cliente**: como o **cliente** fala. Vão para o vocabulário do cliente, não para a personalidade da marca.
5. **Inferência pela categoria**: último recurso, sempre marcada.

Regra de marcação: um traço, eixo ou regra entra **sem marca** quando o usuário disse; entra **com a fonte** quando duas ocorrências em fontes diferentes o sustentam (duas páginas do site contam como uma fonte); entra com **"(a confirmar)"** quando só uma ocorrência ou nenhuma o sustenta. Nada entra sem uma dessas três marcas.

## 2. Extrair

Tudo aqui é leitura. Nenhuma action.

### 2.1 Perguntar uma vez, sem travar

O que só o usuário sabe: existe manual de marca ou de tom? A assinatura é uma pessoa real ou a equipe? Algo que a marca nunca diz, palavras que o dono odeia? Tratamento (você/tu) e gênero quando o site não deixa claro? O que ele responder é fonte 1. O que não responder, infira e marque.

### 2.2 Site

Leia com a navegação da conversa, se houver; sem ela, peça ao usuário o link do "sobre" e de uma página de produto, ou que cole os textos. Pare em 5 a 6 páginas ou quando começarem a repetir.

**Na Adstart, antes de pedir qualquer coisa:** o corpo de 2 ou 3 emails publicados (`get_email_template`, só o texto) mostra como a marca fala de verdade quando vende; as respostas prontas do atendimento (`list_message_presets`) e as mensagens da equipe numa amostra de conversas (`atendimento.md`, 4.3) mostram como fala quando resolve. Email e atendimento divergem (íntimo num, formal no outro): registre as duas vozes, não faça média.

| Ordem | Página | O que anotar |
|---|---|---|
| 1 | Sobre / quem somos (`/sobre`, `/quem-somos`, `/nossa-historia`) | frase de identidade; pronome ("a gente", "nós", "a Loja", "eu" do fundador); o diferencial; palavras repetidas |
| 2 | Home | títulos do hero e das seções; CTAs dos banners; emoji e exclamação; como anuncia promoção e frete |
| 3 | Duas páginas de produto (de preferência um best-seller) | a descrição em prosa, não a ficha: tamanho das frases, como justifica o preço, termos da categoria, "como usar" |
| 4 | FAQ / ajuda | tratamento ao responder, como explica regra chata, nome do atendimento |
| 5 | Trocas e entrega | como fala de erro e limite ("não aceitamos" x "a gente não consegue"); promessas concretas; tom jurídico ou humano |
| 6 | Rodapé | slogan, assinatura, "fale com a gente" ou "SAC" |

Sinais em qualquer página: caixa alta fora de título, exclamações por tela, quais emojis, você/tu/senhor(a), gênero marcado ("bem-vinda"), inglês misturado ("sale", "new in"), menções a origem, processo, causa, família, tempo de mercado.

**Não é voz da loja**: botões e rótulos da plataforma ("Adicionar ao carrinho", "Minha conta", "Calcular frete"), avisos de cookie e checkout, descrição idêntica à do fabricante (ficha em lista), tema em inglês não traduzido. Site só com catálogo é um resultado válido: registre "site sem texto próprio" e desça para as fontes seguintes.

### 2.3 Templates publicados e aprovados

As listas não paginam e trazem `document` e `html` inteiros (mais de 1 MB em contas grandes). Sempre projete:

```js
const strip = s => String(s || "").replace(/<style[\s\S]*?<\/style>/gi, " ").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const textOf = t => { try { const d = typeof t.document === "string" ? JSON.parse(t.document) : t.document; const out = [];
  const walk = n => { if (!n) return; if (Array.isArray(n)) return n.forEach(walk);
    if (typeof n === "object") { if (n.type === "Heading" || n.type === "Text") { const v = n.data?.props?.text || n.props?.text; if (v) out.push(strip(v)); } Object.values(n).forEach(walk); } };
  walk(d); if (out.length) return out.join(" · "); } catch (e) {} return strip(t.html); };
const when = t => String(t.updatedAt || t.createdAt || "");
const e = (await tools.call_tool({ capabilityId: "list_email_templates", input: {} })).emailMessageTemplates || [];
const w = (await tools.call_tool({ capabilityId: "list_whatsapp_templates", input: {} })).whatsappMessageTemplates || [];
const pub = e.filter(t => t.status === "published").sort((a, b) => when(b).localeCompare(when(a)));
return {
  email: { total: e.length, published: pub.length, sample: pub.slice(0, 10).map(t => ({ name: t.name, subject: t.subject, preheader: t.preheader, text: textOf(t).slice(0, 300) })) },
  whatsapp: { total: w.length, approved: w.filter(t => t.templateStatus === "approved").slice(0, 15).map(t => ({ name: t.name, category: t.templateCategory || t.category, body: String(t.body || "").slice(0, 300), buttons: (t.buttons || []).map(b => b.text) })) }
};
```

O shape do `document` varia (editor visual x builder do MCP); se `text` vier vazio em todos, devolva `strip(t.html).slice(0, 300)` direto. Sem nenhum `published`, use os `draft` mais recentes com a ressalva de que nunca foram enviados. `list_sms_templates` também mostra o padrão da loja (acento, "SAIR").

Anote: assunto (tamanho, caixa, emoji, número), tratamento, assinatura, formato de preço, exclamações; no WhatsApp, a primeira linha (loja? pessoa?) e pergunta ou botão. `pending` e `rejected` não são voz.

**Tire da amostra** (e conte à parte) o que tiver: nome com "Teste", "Test", "E2E", "Modelo", "Padrão", "Template", "Exemplo", "Copy of"; placeholder nomeado fora do contrato (`{{nome_loja}}`, `{{cupom_valor}}`); assunto ou body em inglês; texto que serve para qualquer loja ("Olá! Temos novidades para você. Confira!"); imagem `placehold.co` ou link `example.com`; peça criada nesta mesma conversa. Com zero templates da loja, a voz vem do site e do usuário.

### 2.4 Bases de conhecimento

O campo `expectedResponseExample` é a loja respondendo um cliente; as `keywords` são palavras do cliente.

```js
const r = await tools.call_tool({ capabilityId: "list_knowledge_bases", input: {} });
return (r.knowledgeBases || []).map(k => ({ name: k.name, exemplo: String(k.expectedResponseExample || "").slice(0, 300), keywords: String(k.keywords || "").slice(0, 150) }));
```

Bom para tratamento, assinatura da IA e jeito de pedir desculpa. Base com nota baixa ou exemplo vazio não é evidência.

### 2.5 Avaliações e voz do cliente

Se o usuário fornecer avaliações, leia 20 a 30 de 5 estrelas (vocabulário do elogio, como o cliente chama o produto e a loja, matéria-prima de prova social) e 10 de 1 a 3 estrelas (o que a loja prometeu e não cumpriu; a resposta pública da loja é evidência direta de como ela pede desculpa). Se houver análise de conversas, use as objeções e as palavras do cliente (ver `references/atendimento.md`).

Privacidade: nenhum nome completo, email, telefone, CPF ou número de pedido entra na voz. Avaliação pública pode ser citada por primeiro nome e cidade; exportação privada, anonimizada ("cliente de SP, 5 estrelas, out/2026").

Anote cada evidência com a fonte: é o que justifica as marcas.

## 3. Inferir

### 3.1 Três eixos (1 a 5)

| Eixo | Puxa para 1 | Puxa para 5 | Onde olhar |
|---|---|---|---|
| Proximidade (formal → íntima) | "Olá", "Prezado", "o cliente", voz passiva, sem pergunta | "Oi", "a gente", perguntas ao leitor, humor, apelido, pessoa assinando | sobre, FAQ, trocas (onde a formalidade escapa), WhatsApp aprovado |
| Energia (serena → animada) | frases longas, zero exclamação, sem emoji | frases curtas, exclamação em todo título, emoji, "bora", caixa alta em promoção | home, assuntos de email, descrições |
| Vocabulário (neutro → da tribo) | "produto", "qualidade", explica tudo | termos da categoria sem explicação, inglês da tribo, nomes de linha | descrições, FAQ, avaliações (se o cliente usa o termo, é da tribo) |

Posicione pelo peso, não pela média: 4 páginas sóbrias e 1 banner "BORA!!!" é energia 2 ou 3, e o banner é exceção. Site e templates divergindo em mais de 2 pontos é conflito.

### 3.2 Três traços

Três, porque dois não dão tensão e quatro ninguém lembra. O conjunto tem um traço de **relação** (como trata o cliente), um de **forma** (como constrói a frase) e, com evidência, um de **conteúdo** (sobre o que gosta de falar). Cada traço tem um "não é" (o exagero que a própria loja evita: olhe o que ela **não** faz no site) e um "no texto, vira" (instrução que quem escreve executa sem interpretar). Traço sem "no texto, vira" é decoração.

| Traço | Evidência típica | Não é | No texto, vira |
|---|---|---|---|
| Próxima | "a gente", perguntas, nome na assinatura | íntima a ponto de apelido | "Oi, Maria"; "a gente"; uma pergunta curta por mensagem |
| Direta | número antes de adjetivo, preço e prazo visíveis | seca, burocrática | frases de até 15 palavras; promessa com número na 1ª linha |
| Cuidadosa | "como usar", guia de medidas, FAQ detalhado | condescendente | uma linha de "como funciona" por oferta; objeção respondida antes do botão |
| Curiosa | origem, processo, história | professoral | uma linha de "de onde vem" ou "como é feito" |
| Confiante | garantia em destaque | arrogante; compara com concorrente | garantia como prova; sem superlativo vazio |
| Leve | humor, trocadilho, emoji contido | piadista | um trocadilho por peça no máximo, nunca em erro ou atraso |
| Sóbria | "Olá", registro culto, luxo ou saúde | fria | frases completas; zero exclamação; assinatura "Equipe" |
| Engajada | sustentabilidade, impacto, comunidade | sermão | uma menção à causa por peça, ligada ao produto |

### 3.3 Como a marca fala de

| Tema | Onde procurar | Sem evidência, padrão conservador (a confirmar) |
|---|---|---|
| Preço e desconto | tags de preço (De/Por?), banners ("15% OFF" / "15% off" / "15% de desconto"), justificativa na página de produto | "15% off" no título, "15% de desconto" no corpo; preço final sem De/Por; justifica pelo que o site mais repete |
| Erro da loja | política de trocas ("não nos responsabilizamos" é jurídico; "se algo deu errado, a gente resolve" é humano), respostas a avaliações | assume na primeira frase, no pronome da loja; diz o que vai fazer e quando; não culpa terceiro; oferece o que a política de oferta permite (frete da próxima, não cupom) |
| Urgência | banners e assuntos ("últimas horas", "só hoje") | só com data e hora; "termina" e "últimas horas" sim; "corra", "não perca", "imperdível" não |
| Elogio ao cliente | "nossa comunidade", "VIP", "quem já é de casa" | agradece a compra em uma frase; sem "VIP"; "quem já é de casa" para Fiéis e Campeões |
| A própria loja | sobre e rodapé | "a gente" se proximidade ≥ 3; "nós" se ≤ 2; nome da loja em 3ª pessoa só no SMS |
| Concorrência | sobre e produto | nunca cita; compara só consigo mesma |

### 3.4 Vocabulário

Separe o que a **marca** diz do que o **cliente** diz. A marca escreve "sérum", o cliente "o que passa antes do hidratante"; a marca "linha {Nome}", o cliente "aquela coleção bege". Palavras do cliente vão para objeções e `keywords` da IA; as da marca, para títulos e CTAs. Fixe "como chama as coisas" (produto → peça/item/produto; carrinho → carrinho/sacola; cliente → você/cliente): um email que diz "peça" e um WhatsApp que diz "produto" para o mesmo item é o erro mais comum.

### 3.5 Frases certas e erradas

Seis situações: abrir promoção, lembrar carrinho, dar cupom, pedir desculpa por atraso, chamar para a ação, despedir-se. Uma sétima só se a loja tem um momento recorrente próprio (reposição de assinatura, agendamento, retirada).

- **Assim sim**: frase real do site ou de template da loja, com a origem; sem frase real, escreva na voz inferida e marque.
- **Assim não**: a versão **plausível** que alguém apressado escreveria. "Prezado cliente, informamos que seu carrinho possui itens pendentes" ensina; "BLZ MANO COMPRA AÍ" não ensina, porque ninguém escreveria.
- **Por quê**: o traço, eixo ou regra violada, em meia linha.

### 3.6 Padrões por categoria (último recurso)

Só quando site, templates e usuário não respondem. Tudo marcado, com o aviso "voz inferida pela categoria; confirme antes da primeira campanha".

| Categoria | Prox. | Energia | Vocab. | Traços prováveis | Tratamento e gênero | Emoji |
|---|---|---|---|---|---|---|
| Moda feminina | 4 | 3-4 | 3 | Próxima, Confiante, Leve | você; feminino se o site marcar | 1, fim de frase |
| Moda masculina / streetwear | 3 | 3-4 | 4 | Direta, Confiante, Leve | você; neutro | raro |
| Beleza e skincare | 4 | 3 | 4 | Cuidadosa, Próxima, Direta | você; neutro ou feminino pelo site | 1, fim de frase |
| Alimentos e bebidas | 4 | 3 | 4 | Próxima, Curiosa, Direta | você; neutro | raro |
| Casa e decoração | 3 | 2-3 | 3 | Cuidadosa, Sóbria, Curiosa | você; neutro | não |
| Pet | 5 | 4 | 3 | Próxima, Leve, Cuidadosa | você; o pet pelo nome quando a CDP tem | 1 |
| Eletrônicos e ferramentas | 2 | 2 | 4 | Direta, Confiante, Cuidadosa | você; neutro | não |
| Suplementos e saúde | 3 | 3 | 4, sem promessa de efeito | Direta, Cuidadosa, Sóbria | você; neutro | não |
| Infantil | 4 | 3 | 3, fala com o adulto | Cuidadosa, Próxima, Leve | você; neutro | 1 |
| Luxo e joias | 2 | 1-2 | 3 | Sóbria, Confiante, Curiosa | você (senhor(a) se o site usar) | não |
| Livros e papelaria | 3 | 2-3 | 3 | Curiosa, Próxima, Sóbria | você; neutro | raro |
| B2B / atacado | 2 | 2 | 4 | Direta, Confiante, Cuidadosa | você ou vocês; neutro | não |

"Tu" só com evidência, nunca por inferência. Produto restrito ou sensível (suplementos, bebidas, saúde): a voz não promete efeito nem resultado, e a Meta também rejeita (ver `references/whatsapp-sms-push.md`).

### 3.7 Conflitos

Conflito é quando duas fontes válidas discordam em algo que muda a peça: tratamento, registro, emoji, assinatura, formato de preço, nome das coisas. Aplique a ordem de autoridade, escreva a posição vencedora, registre as duas evidências ("site: você em 5 páginas; 2 emails da loja: tu; segue o site") e pergunte uma vez, junto com as outras perguntas abertas. Não é conflito: emoji em template da plataforma; caixa alta num banner de Black Friday de site sóbrio (exceção sazonal); "tu" numa avaliação (voz do cliente).

Pare e pergunte antes de consolidar quando: site e templates divergem em tratamento ou registro; a assinatura nos templates é uma pessoa e o usuário não confirmou (a IA e o WhatsApp vão assinar como ela); não há site próprio, template da loja nem avaliação (a voz sai inteira "(a confirmar)", dita no topo, com a nota de que 10 minutos de revisão do dono valem mais que qualquer ajuste depois).

## 4. Como a voz vira a seção 4 do contexto-da-loja

A voz não vira arquivo próprio: ela é a seção 4 do `contexto-da-loja`, com os mesmos rótulos da estrutura do arquivo (`references/contexto.md`, seção 6). Quando a voz mudar, aplique na conversa e ofereça o arquivo `contexto-da-loja.docx` inteiro atualizado (`contexto.md`, seção 4). Visual (logo, cores, fonte, fotos): como extrair está em `references/email.md`.

Como preencher cada rótulo (os `{...}` são marcadores; nunca copie texto deste exemplo para uma loja):

```markdown
## 4. Marca e voz
- Por que a marca existe: {2 ou 3 frases, da página Sobre ou do usuário}
- O que a marca promete ao cliente: {a promessa que todo pedido cumpre}
- Por que o cliente escolhe a marca e não o concorrente: {o motivo real, com prova}
- Concorrentes e como a marca é diferente de cada um: {concorrente: diferença}
- Para quem a marca é, e para quem NÃO é: {...}
- Marcas ou comunicações que admiramos: {...}
- O que os melhores clientes falam da marca: {2 ou 3 frases das avaliações, com as palavras deles}
- Link público do logo: {url PNG ou JPG}
- Cores (principal, secundária, fundo): {hex}, {hex}, {hex}
- Fonte: {fonte} · Estilo das fotos: {ex.: produto em fundo claro}
- A marca em três palavras: {traço 1}, {traço 2}, {traço 3}
- Somos... mas não somos...: {traço 1}, mas não {o exagero}; {traço 2}, mas não {...}; {traço 3}, mas não {...}
  (cada traço vira uma regra observável: "direta" = número antes de adjetivo, frases até 15 palavras)
- Como a marca NUNCA pode soar: {tom, palavra ou tipo de texto que não é a marca}
- Como chamamos o cliente: {você / tu} · saudação {"Oi"} · gênero pelo nome, neutro sem nome
- Emoji: {não / quais e onde} ({fonte} ou a confirmar)
- Exclamação: {ex.: no máximo 1 por peça, só em conquista do cliente}
- Palavras que usamos: {3 a 5 da marca} · do cliente: {2 ou 3 expressões das avaliações} · como chama as coisas: {produto → termo da loja; carrinho → termo}
- Palavras que NUNCA usamos: {da loja} + as fixas da Parte B
- Como falamos de preço e desconto: {título e corpo; De/Por sim ou não; como justifica o preço}
- Como pedimos desculpa: {assume em que pessoa, o que oferece, nunca culpa terceiro}
- Urgência e elogio: {quando usa urgência; como agradece; como trata Fiéis e Campeões}
- Assinatura das mensagens: email "Equipe {Loja}" · WhatsApp "{Atendente}, da {Loja}" ou "{Loja}:" na 1ª linha · SMS "{Loja}:" no início · push nenhuma · popup nome da loja no topo · IA {como assina}
- Como muda por canal: uma frase real por canal, todas sobre a mesma novidade da loja (email, WhatsApp, SMS, push, popup, atendimento)
- Textos que são a cara da marca: {2 ou 3 trechos reais, com a origem}
- Frase certa e errada (exemplo de formato, situação atraso): "A gente errou o prazo do seu pedido. Ele sai amanhã e o frete da próxima é por nossa conta." e não "Pedimos desculpas pelo transtorno. A transportadora teve um imprevisto." (assume, não culpa terceiro, diz o próximo passo)
```

O posicionamento (promessa, diferencial, para quem a marca não é) decide a promessa das boas-vindas e dos lançamentos, a prova das promoções e o que nunca dizer; "como a marca nunca pode soar" entra no quadro de conferência como item proibido. Marque *(a confirmar)* em tudo o que foi inferido, com a fonte entre parênteses. Perguntas abertas (no máximo 3, só o que muda a voz: a pessoa que assina existe? emoji? o termo da loja para carrinho?) vão na mensagem, não no arquivo.

As seis linhas de "voz por canal", lidas em sequência, têm que soar como a mesma loja. Se não soam, reescreva antes de entregar.

No chat, mostre em 8 a 12 linhas: a loja em uma frase, os três traços com o "no texto, vira", os eixos, tratamento e assinatura, as duas frases mais representativas e as perguntas abertas. Peça correção: a voz é do usuário.

## 5. Promessa → motivo → prova → ação

Toda peça, de 60 caracteres ou de 600 palavras, tem os quatro, nesta ordem, porque é a ordem em que a pessoa decide: o que ganho, por que agora, acredito, o que faço.

| Elemento | O que é | Email | WhatsApp | SMS | Push | Popup |
|---|---|---|---|---|---|---|
| Promessa | o ganho, com número ou nome ("15% off em toda a loja", "Chegou a linha {Nome}") | assunto e h1 | 2ª linha | frase central | título | título |
| Motivo | por que agora: prazo, evento, estado da pessoa | preheader e 1º parágrafo | 2ª ou 3ª linha | o prazo | corpo | linha de apoio |
| Prova | o dado que sustenta | bloco próprio | meia linha | raramente | só se couber | apoio ou texto pequeno |
| Ação | um verbo e um destino | 1 botão | 1 botão ou 1 pergunta | 1 link | o toque | 1 botão por etapa |

- **Uma promessa por peça.** "15% off E frete grátis E brinde" divide a atenção. Se a oferta tem duas partes, a segunda vira prova ou motivo ("15% off. E o frete continua grátis acima de R$ 199.").
- **Uma ação por peça.** Links secundários (ajuda, trocas) vão em texto pequeno ou menu, nunca em outro botão.
- **Promessa e ação apontam para o mesmo lugar.** Assunto promete cupom → botão "Usar meu cupom" → página onde o cupom se aplica, não a home.
- **Motivo verdadeiro ou nenhum. Prova com dado ou nenhuma.**
- Depois da ação, só em email e popup, o **texto de apoio**: frete, troca, parcelamento, prazo do cupom, atendimento, só o que a loja oferece.

## 6. Aberturas por arquétipo

A abertura é a única parte que todo mundo lê. Carrega a promessa (ou o motivo, em fluxos comportamentais) e nada mais.

| Arquétipo | Fórmula | Email (assunto ≤ 45) | WhatsApp (1ª linha) | Push (título ≤ 40) |
|---|---|---|---|---|
| Carrinho | estado + convite, sem culpa | Seu carrinho ainda está aqui | Oi, {{1}}! {Atendente}, da {Loja}. Seu carrinho continua guardado. | Seu carrinho ainda está aqui |
| Boas-vindas | promessa da marca, não "bem-vindo" | {promessa da marca em uma frase} | Oi, {{1}}! {Atendente}, da {Loja}. Que bom ter você por perto. | Bem-vinda à {Loja} |
| Promoção | número + escopo (+ prazo) | 15% off até domingo | {Loja}: a {Campanha} termina hoje. | 15% off até domingo |
| Lançamento | "Chegou" + nome | Chegou a linha {Nome} | Oi, {{1}}! {Atendente}, da {Loja}. Chegou a linha {Nome}, e você vê antes. | Chegou a linha {Nome} |
| Recompra | pergunta de ciclo | Hora de repor o seu {produto}? | Oi, {{1}}! {Atendente}, da {Loja}. Seu {produto} deve estar acabando. | Hora de repor o seu {produto}? |
| Reativação | tempo + novidade, sem cobrança | Faz tempo. Muita coisa mudou por aqui | Oi, {{1}}! {Atendente}, da {Loja}. Faz um tempo, né? | Faz tempo, né? |
| Pós-compra | estado do pedido ou utilidade | Seu pedido saiu para entrega | {Loja}: seu pedido saiu para entrega. | Seu pedido saiu para entrega |
| Navegação | o interesse, sem "vimos que" | Ainda pensando nisso? | não recomendado | Ainda pensando nisso? |
| Data comercial | sentimento da data + oferta | Dia das Mães: presente que chega a tempo | {Loja}: Dia das Mães chegando, e a gente entrega até sexta. | Chega antes do Dia das Mães |

- **Específica, não temática**: "15% off até domingo", não "Promoção especial"; "Chegou a linha {Nome}", não "Novidades".
- **Um gancho só**: benefício, novidade, lembrete ou pergunta.
- **Sem culpa, sem cobrança, sem "vimos que você olhou".**
- A **segunda linha** (preheader, corpo do push, apoio do popup, 2ª linha do WhatsApp) traz a segunda informação mais importante: código, prazo, objeção removida. Nunca repete a abertura.

## 7. Prova

Em ordem de força. Use a mais forte **disponível**, nunca a mais forte imaginável.

| # | Prova | Exemplo | Exige |
|---|---|---|---|
| 1 | Avaliações com número | 4,8 em 2.340 avaliações | nota e contagem calculadas de exportação ou página pública |
| 2 | Depoimento curto | "Chegou em 2 dias e é igual à foto. Marina, Curitiba" | avaliação real pública, primeiro nome e cidade |
| 3 | Dado de venda | "O mais vendido do mês", "mais de 12 mil pedidos" | número real dos pedidos ou vitrine de mais vendidos |
| 4 | Promessa da loja | "Troca grátis em 30 dias", "6x sem juros" | confirmada no site, numa base ou pelo usuário |
| 5 | Fato de origem ou processo | "{como é feito ou de onde vem}" | texto do site ou do usuário |
| 6 | Promessa da marca | "{promessa da marca em uma frase}" | identidade; vale em boas-vindas e lançamento, não substitui prova em promoção |

Uma prova por peça; duas em email longo. A prova responde a objeção do arquétipo: carrinho pede "e se não servir?" (troca), reativação "frete caro" (limiar), boas-vindas "é confiável?" (avaliações, tempo de mercado). Campeão e Fiel já acreditam: para eles, prova é novidade ou acesso. Lead e Novo precisam da 1 ou da 4. "Milhares de clientes satisfeitos" é ruído.

## 8. Urgência honesta

- **Só com fato**: validade do cupom, fim da coleção, reserva de carrinho que a loja pratica, cutoff de entrega ("peça até terça para chegar antes do Natal"), estoque real do dia ("restam 8" só com a quantidade disponível hoje).
- **Com data e hora**: "até domingo, 23h59". "Por tempo limitado" não é prazo.
- Permitido: "até", "termina", "últimas horas", "último dia", "fecha hoje". Proibido: "corra", "não perca", "imperdível", "oportunidade única", "só hoje" quando não é.
- **Uma peça com urgência forte por campanha**: a última chamada. Abertura e lembrete trazem o prazo como informação.
- **Depois do prazo, a peça morre**: popup com data de fim, campanha com data, base de conhecimento dizendo "encerrado". Cupom vencido ainda prometido é a reclamação mais frequente do atendimento.

## 9. Personalização

Personalizar é escrever para a situação, não colar o nome. A audiência já personaliza: um email para quem comprou {categoria} pode falar de {categoria} sem dizer "você comprou {categoria}".

- **Nome** no máximo uma vez por peça. Funciona em lembrete, reativação e pós-compra; em promoção para a base soa forçado. Email tem fallback; WhatsApp, SMS e push **não têm fallback pelo MCP**, então a frase precisa sobreviver vazia ("Oi, {{1}}!" vira "Oi, !"). Prefira "Oi! Aqui é {Atendente}" ou aceite o risco com o usuário sabendo.
- **Só afirme o que a audiência ou a variável garante.** "Você deixou 3 itens" só com carrinho no gatilho; "cliente VIP" só com audiência de Campeão; "o tênis azul que você viu" nunca (produtos vêm do bloco de produtos, não do texto).
- **Campos da CDP** só quando o usuário confirmar que existem e estão preenchidos, sempre com saída para o vazio (ver `references/catalogo-e-cdp.md`).
- **Segmento muda o ângulo, não a oferta**: Campeão recebe acesso antecipado, nunca cupom; Novo, incentivo de 2ª compra com prazo; Em risco, novidade e benefício médio; Hibernando, uma oferta única e a saída honesta (tetos em `references/calendario-e-ofertas.md`).
- **Gênero** pela seção 4; sem decisão, neutro ("boas-vindas", "que bom ter você").

## 10. Formatos em português do Brasil

| Coisa | Formato |
|---|---|
| Preço | R$ 1.284,90 (espaço depois de R$) |
| Desconto | 15% off ou 15% de desconto (a voz escolhe; nunca 15% OFF) |
| Parcelas | em até 6x sem juros · 6x de R$ 33,32 sem juros (só com valor real) |
| Frete | Frete grátis acima de R$ 199 (limiar confirmado) |
| Data no corpo | até 20 out · até domingo (mês abreviado sem ponto) |
| Data em regra, SMS | 20/10 · até 20/10/2026 |
| Horário | até 23h59 · das 9h às 18h (sem "hs") |
| Entrega | Chega até 20 dez · em até 3 dias úteis (só prazo real) |
| Cupom | código em caixa alta: PROMO15 (a única caixa alta permitida) |
| Pontuação | vírgula ou ponto; sem travessão; reticências só se a voz permitir |
| Números | até dez por extenso em prosa; dígitos para preço, prazo, contagem e o que se compara |

## 11. Por canal, em resumo

Detalhes técnicos em `references/email.md`, `references/whatsapp-sms-push.md`, `references/onsite.md` e `references/bases-de-conhecimento.md`.

| Canal | O que muda | Limites de texto |
|---|---|---|
| Email | espaço: 1 a 3 parágrafos, vitrine, prova, apoio; a pessoa escaneia título, negrito e botão | assunto ≤ 45, preheader 40-90, h1 ≤ 8 palavras, 1 botão verbo + objeto |
| WhatsApp | o mais íntimo e caro: loja (e pessoa) na 1ª linha, uma pergunta **ou** um botão, saída honesta | até 6 linhas (~400 caracteres); regras da Meta |
| SMS | o mais seco: "Loja:", fato e oferta, prazo, 1 link, SAIR só com fluxo; só última chamada e transacional | ≤ 160 renderizado, sem acento, sem emoji |
| Push | lembra quem o email do dia já convenceu; sem nome da loja (o ícone assina), sem link no corpo | título ≤ 40, corpo ≤ 90 |
| Popup | número no título, motivo e prazo na apoio, CTA verbo + ganho ("Quero meu cupom", nunca "Enviar"), recusa sem culpa ("Agora não"), consentimento em uma frase; cupom só no passo de sucesso | título ≤ 7 palavras |
| IA do atendimento | mais calma: responde na 1ª frase, dá número ou regra, próximo passo, assina; oferta só se a pergunta for sobre ela; `keywords` com palavras do cliente | 3 a 5 frases |

## 12. Consistência entre as peças de uma campanha

A peça muda de tom e de tamanho por canal, **nunca de oferta, prazo ou promessa**. Cupom diferente no popup e no email é a reclamação número 1 do atendimento.

| Item | Igual em todas | Pode variar |
|---|---|---|
| Promessa | a mesma | tamanho da frase |
| Oferta | código, valor, validade, mínimo, exclusões, letra por letra | formato curto ("ate 20/10" no SMS, "até 20 out" no email) |
| Prazo e hora | os mesmos; "hoje" só no dia | ênfase (informação na abertura, urgência na última chamada) |
| Destino | a mesma página | UTM por canal |
| Tratamento e gênero | os da seção 4 | — |
| Assinatura | a mesma pessoa ou equipe | posição (início no WhatsApp, fim no email) |
| Vocabulário | mesmo nome para o mesmo produto | — |
| Prova | a mesma, quando cabe | pode faltar em SMS e push |

Divergência é defeito: corrija a peça; se o erro está na oferta aprovada, corrija a oferta e todas as peças.

## 13. Os dois testes

**"Serve para qualquer loja?"** Leia assunto, título e primeira linha. Se serve, está genérico. Corrija nesta ordem: (1) ponha o **nome** (produto, coleção, categoria): "Novidades chegaram" → "Chegou a linha {Nome}"; (2) ponha o **número** (desconto, limiar, contagem, prazo): "Promoção especial" → "15% off até domingo"; (3) ponha a **voz**, uma palavra da marca ou do cliente que outra loja não usaria: "Seu pedido chegou" → "Seu {termo da loja para o produto} chegou". Se ainda serve para qualquer loja, a peça não tem promessa: volte à oferta.

**"É da loja ou da Adstart?"** Palavras de CRM (lead, régua, fluxo, disparo, base, conversão, ticket, oportunidade) e qualquer menção a IA, automação ou "nosso sistema" saem. A voz é da loja, nunca de "assistente". Nenhuma peça diz como foi feita.

## 14. O que faz um texto parecer de IA (e o que fazer)

| Sinal | Exemplo | Troque por |
|---|---|---|
| Adjetivo sem fato | "qualidade incrível", "experiência única", "autêntica e acolhedora" | o fato: origem, número, prazo |
| Abertura genérica | "Olá! Temos novidades especiais para você" | promessa com nome e número |
| Saudação, título e corpo repetindo a mesma frase | h1 "Seu carrinho está esperando" + corpo "Seu carrinho está esperando por você" | cada linha traz uma informação nova |
| Trinca automática | "rápido, fácil e seguro" | uma qualidade com prova |
| Fórmula de contraste | "Não é só um produto, é uma experiência" | a frase direta |
| Verbos de catálogo de IA | "descubra", "explore", "mergulhe", "eleve", "transforme" | o verbo do que acontece: ver, comprar, repor, provar |
| Travessão, "!!!", caixa alta, emoji em sequência | "Oferta — só hoje!!! 🔥🔥" | vírgula ou ponto; uma exclamação no máximo, se a voz permite |
| Formal fora de lugar | "Prezado cliente", "Esperamos que este email o encontre bem", "informamos que" | o tratamento da seção 4 |
| Afirmação sobre a pessoa que o template não sabe | "você que ama {categoria}" | escrever para a situação da audiência |
| Tom que muda entre canais | email em "você", WhatsApp em "tu"; "sacola" num, "carrinho" no outro | a seção 4, em todas |
| Desculpa em tom de promoção | "Ops! Mas temos uma novidade pra você!" | assumir, dizer o próximo passo, sem oferta fora de lugar |
| Piada em pós-compra com problema | — | tom calmo |

**Nunca escrever**, em nenhum canal: "Clique aqui", "Não perca", "Imperdível", "Corra", "Oportunidade única", "Aproveite agora mesmo", "Prezado cliente", "Vimos que você olhou"; promessa que o usuário não aprovou (cupom, prazo, brinde, frete, "últimas unidades"); encurtador de terceiros (bit.ly, tinyurl), porque operadora filtra, Meta rejeita e o cliente não reconhece.

## 15. Checklist e quadro de conferência

Antes de entregar qualquer peça:

- [ ] Promessa, motivo, prova e ação presentes no tamanho do canal; uma promessa, uma ação
- [ ] Oferta, prazo e destino idênticos à oferta aprovada e às outras peças
- [ ] Tratamento, gênero, emoji, exclamação, assinatura e vocabulário da seção 4 (ou do padrão, dito como premissa)
- [ ] Prova só com dado real; urgência só com data e hora
- [ ] Nada da lista "nunca escrever" nem do quadro de sinais de IA
- [ ] Os dois testes da seção 13 no assunto, título e primeira linha
- [ ] Frase com nome sobrevive ao nome vazio

Para uma campanha com várias peças, mostre ao usuário um quadro, uma coluna por peça, "ok" no que bate e o trecho no que diverge. Linhas: promessa, oferta, destino, tratamento e gênero, assinatura, vocabulário, emoji e exclamação, palavras proibidas, prova (trecho):

```markdown
**Conferência de voz · {Loja} | {Campanha}**
| Item | Email | WhatsApp | SMS | Push | Popup | Veredito |
|---|---|---|---|---|---|---|
| Promessa ("15% off em toda a loja") | ok | ok | ok | ok | ok | ok |
| Oferta: código, valor, validade | ok | ok | "ate 19/10" | ok | **"até 20/10"** | corrigir popup (oferta: 19/10) |
| Destino | /{campanha} | /{campanha} | /{campanha} | /{campanha} | /{campanha} | ok |
| Assinatura | Equipe {Loja} | {Atendente}, da {Loja} | {Loja}: | — | {Loja} | ok |
| Vocabulário | "sacola" | **"carrinho"** | — | "sacola" | "sacola" | corrigir WhatsApp |
| Palavras proibidas | nenhuma | nenhuma | nenhuma | nenhuma | **"imperdível"** | corrigir popup |
```

Toda divergência é ajuste obrigatório antes de montar a automação. Sem seção 4 preenchida, a conferência compara as peças entre si e diz que a voz foi inferida.
