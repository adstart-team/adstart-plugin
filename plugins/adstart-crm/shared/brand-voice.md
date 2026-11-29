# Guia de voz da loja (`voz-<slug>.md`)

O kit de marca (`adstart-brand-kit-<slug>.md`) diz como a loja **se parece**: logo, cores, botões, links, rodapé. Este guia diz como a loja **fala**: a personalidade, o que ela chama as coisas, como trata o cliente, como reage quando erra, até onde vai a exclamação. Sem ele, cada skill de peça adivinha o tom a partir de quatro linhas do kit, e o email sai "Oi, tudo bem?", o WhatsApp sai "Prezado cliente" e a IA do atendimento sai de um terceiro jeito. Com ele, a mesma campanha soa como uma pessoa só em cinco canais.

Quem escreve: `adstart-brand-voice`, uma vez por loja, a partir do que o usuário disser, do site, dos templates já publicados, das avaliações e da voz do cliente. Quem lê: todas as skills de peça (`adstart-email-template`, `adstart-whatsapp-template`, `adstart-sms-template`, `adstart-push-template`, `adstart-onsite`), `adstart-knowledge-base-curator` (exemplo de resposta da IA), `adstart-cx-review` (scorecard de tom) e o orquestrador `adstart-crm` na conferência de voz do portão 3. O método de escrita (estrutura da peça, fórmulas, prova, urgência) fica em `copywriting.md`, ao lado; este arquivo só descreve a voz.

Arquivo: `voz-<slug>.md` na pasta de trabalho, ao lado do kit. Vale enquanto a marca não mudar.

## Sumário

1. Ordem de autoridade e o que marcar como inferido
2. Template de `voz-<slug>.md`
3. Como preencher cada seção (e por quê ela existe)
4. O que nunca muda por canal
5. Exemplo preenchido (trecho)

## 1. Ordem de autoridade

Quando duas fontes divergem, a de cima vence. É a mesma ordem do kit de marca, para que voz e visual nunca venham de fontes diferentes:

1. **O que o usuário disse** sobre a marca, o tom, o tratamento, o que pode e o que não pode. É a única fonte que não precisa ser marcada.
2. **O site da loja** (`websiteUrl`): home, sobre, páginas de produto, FAQ, política de trocas, rodapé. É onde a loja escolheu as palavras com calma. Textos de plataforma ("Adicionar ao carrinho", "Minha conta") não contam; são da plataforma, não da loja.
3. **Templates já publicados ou aprovados** na Adstart (`list_email_templates` com `status: "published"`; `list_whatsapp_templates` com `templateStatus: "approved"`): mostram como a loja já falou com a base. Muitos são modelos padrão da plataforma ou testes; quando contrariam o site (emoji, gírias, caixa alta), o site vence.
4. **Avaliações e voz do cliente** (`voz-do-cliente-<slug>.md`, avaliações fornecidas): mostram como o **cliente** fala da loja e dos produtos. Entram no vocabulário do cliente, não na personalidade da marca.
5. **Inferência pela categoria**: quando nada acima responde, o padrão da vertical (skincare fala de rotina e pele; ferramentas, de obra e durabilidade; pet, do bicho pelo nome). É o último recurso e sempre marcado.

Tudo que não veio do usuário ganha `(inferido: <fonte>)` ao lado, para ele corrigir em uma leitura. Uma voz inferida e não marcada vira "a voz da loja" na cabeça de quem lê, e o erro se espalha por todas as peças.

## 2. Template de `voz-<slug>.md`

```markdown
# Voz da marca: <Nome da loja>

business `<id>` · site <url> · escrito em <dd/mm/aaaa> por adstart-brand-voice · fontes: <usuário, site (n páginas), m templates publicados, k templates WhatsApp aprovados, avaliações (n), voz do cliente de dd/mm>
Kit de marca: `adstart-brand-kit-<slug>.md` (visual e links). Método de escrita: `shared/copywriting.md`.

## 1. A loja em uma frase
<O que vende, para quem, e o que promete que os concorrentes não prometem. Na voz da própria loja, como se fosse o "sobre" dela em 25 palavras.>

## 2. Personalidade em três traços
| Traço | É | Não é | No texto, vira |
|---|---|---|---|
| <ex.: Próxima> | <conversa como uma amiga que entende do assunto> | <íntima a ponto de forçar apelido> | <"Oi, Maria", "a gente", perguntas curtas> |
| <ex.: Direta> | <diz o preço, o prazo e o próximo passo> | <seca ou burocrática> | <frases de até 15 palavras, número antes de adjetivo> |
| <ex.: Cuidadosa> | <explica como usar, antecipa a dúvida> | <condescendente> | <uma linha de "como funciona" em toda oferta> |

## 3. Eixos
| Eixo | Posição (1 a 5) | Como soa aqui | Fonte |
|---|---|---|---|
| Proximidade (1 formal · 5 íntima) | <n> | <"Olá" ou "Oi"; "a gente" ou "nós"; humor leve ou nenhum> | <site / usuário / inferido> |
| Energia (1 serena · 5 animada) | <n> | <exclamação rara ou pontual; frases curtas ou médias> | |
| Vocabulário (1 neutro · 5 da tribo) | <n> | <termos da categoria que o cliente usa; o que precisa ser explicado> | |

## 4. Como a marca fala de
- **Preço e desconto**: <"15% off" ou "15% de desconto"; "De/Por" ou só o preço final; fala em "investimento"? em "baratinho"? Como justifica o preço alto ou o desconto raro.>
- **Erro da loja** (atraso, produto errado, cupom que não funcionou): <pede desculpa direto ou explica primeiro; assume no singular ("eu") ou no plural ("a gente"); o que oferece; o que nunca diz.>
- **Urgência**: <só com data e hora; "últimas horas" sim, "corra" não; quantas vezes por campanha.>
- **Elogio ao cliente**: <"você tem bom gosto" (sim/não); fala de "cliente especial", "VIP", "nossa comunidade"? Como agradece uma compra.>
- **A própria loja**: <"a gente", "nós", "a <Loja>", "o time"; fala em primeira pessoa do fundador?>
- **Concorrência e comparação**: <nunca cita; compara só consigo mesma; etc.>

## 5. Vocabulário
| Categoria | Palavras |
|---|---|
| Palavras da marca (aparecem no site e nos templates; use) | <...> |
| Palavras do cliente (aparecem nas avaliações e nas perguntas; use nas objeções e nas keywords da IA) | <...> |
| Termos da categoria que o cliente entende sem explicação | <...> |
| Termos que precisam de uma explicação de meia linha | <...> |
| Palavras a evitar (da marca, além das proibidas do plugin) | <...> |
| Como chama as coisas | produto → <peça / item / produto>; cliente → <você / cliente / amiga>; loja física → <...>; atendimento → <...> |

## 6. Frases certas e erradas
| Situação | Assim sim | Assim não | Por quê |
|---|---|---|---|
| Abrir um email promocional | <...> | <...> | <...> |
| Lembrar o carrinho | <...> | <...> | <...> |
| Dar um cupom | <...> | <...> | <...> |
| Pedir desculpa por atraso | <...> | <...> | <...> |
| Chamar para a ação | <...> | <...> | <...> |
| Despedir-se | <...> | <...> | <...> |

## 7. Regras de forma
- **Tratamento**: <você / tu / senhor(a)> · <"Oi" / "Olá" / nenhum> · gênero: <neutro ("boas-vindas") / feminino / masculino / pelo nome>.
- **Emoji**: <não / sim: quais (lista fechada), onde (só no fim da frase; nunca no assunto), quantos (1 por mensagem)>.
- **Exclamação**: <nunca / 1 por peça, só em conquista do cliente / livre>.
- **Caixa alta**: <só código de cupom> (regra do plugin, não muda).
- **Pontuação e ritmo**: <frases de até N palavras; reticências sim/não; travessão não (regra do plugin)>.
- **Números e formatos**: os de `shared/copywriting.md`, seção "Formatos em português do Brasil"; exceções da loja: <...>.

## 8. Assinatura
| Canal | Assinatura | Observação |
|---|---|---|
| Email | <"Equipe <Loja>" / "<Nome>, da <Loja>" / nenhuma> | <onde: fim do corpo, antes do rodapé> |
| WhatsApp | <"<Nome>, da <Loja>" na primeira linha> | <a pessoa é real? nome fictício aprovado pelo usuário?> |
| SMS | <"<Loja>:" no início; sem assinatura no fim> | regra do canal |
| Push | <nenhuma: o ícone assina> | regra do canal |
| Popup | <nome da loja em caption no topo> | |
| Atendimento com IA | <"<Nome>, da <Loja>" / "Equipe <Loja>"> | <a IA tem nome?> |

## 9. A voz por canal
| Canal | O que muda | O que fica igual | Exemplo de 1 linha |
|---|---|---|---|
| Email | <mais espaço: 1 a 3 parágrafos; pode explicar; prova social cabe> | promessa, oferta, tratamento, assinatura, vocabulário | <...> |
| WhatsApp | <mais pessoal: nome na primeira linha; 1 pergunta ou 1 botão; até 6 linhas> | | <...> |
| SMS | <mais seco: loja, fato, prazo, link; sem emoji, sem acento> | | <...> |
| Push | <mais curto: a promessa no título, a segunda informação no corpo> | | <...> |
| Popup | <mais direto: número no título, motivo na linha de apoio, CTA em verbo + ganho> | | <...> |
| Atendimento com IA | <mais calmo: responde a pergunta, dá o próximo passo, assina; nada de oferta fora de contexto> | | <...> |

## 10. Fontes e inferências
- <página do site lida e o que saiu dela>
- <templates lidos: n publicados, m aprovados; o que confirmaram e o que contrariou o site>
- <avaliações: n lidas, palavras mais frequentes>
- <o que foi inferido pela categoria e precisa de confirmação do usuário>
- <conflitos encontrados e como foram resolvidos (ou a pergunta aberta)>
```

## 3. Como preencher cada seção

**A loja em uma frase.** É o teste de identidade: se a frase serve para qualquer loja da categoria, falta a promessa que só esta faz. Tire do "sobre" do site e do que o usuário disse. É a frase que o email de boas-vindas e a base institucional da IA repetem.

**Personalidade em três traços.** Três, porque dois não dão tensão (toda marca "próxima e direta" soa igual) e quatro ninguém lembra na hora de escrever. Cada traço tem um "não é" porque é o limite que evita o exagero: "próxima, mas não íntima a ponto de forçar apelido". A coluna "no texto, vira" é a que as skills de peça leem: ela transforma o adjetivo em escolha concreta (tamanho de frase, pronome, tipo de abertura). Um traço sem essa coluna é decoração.

**Eixos.** São os três do método de copy (proximidade, energia, vocabulário), agora em escala de 1 a 5 em vez de A/B, porque a maioria das lojas fica no meio e o A/B forçava um extremo. A coluna "como soa aqui" traduz o número em escolha ("Oi" ou "Olá", "a gente" ou "nós"), e a fonte diz de onde veio. Quando o site diz uma coisa e os templates publicados dizem outra, registre as duas e marque qual venceu (o site, pela ordem de autoridade).

**Como a marca fala de.** São os quatro momentos em que a voz mais escorrega, mais "a própria loja" e "concorrência":

- *Preço*: é onde a marca revela se vende valor ou desconto. Uma loja que escreve "investimento" no site e recebe "baratinho" num email perde a coerência que justifica o preço. Registre o formato ("15% off" ou "15% de desconto", "De/Por" ou preço final) e a justificativa que a loja costuma dar.
- *Erro da loja*: a IA do atendimento e o email de pós-compra com problema precisam disso, e é o que o kit de marca nunca teve. Sem regra, a peça pede desculpa em tom de promoção ("Ops! Mas temos uma novidade pra você!") e piora. Anote se a marca assume direto, em que pessoa, e o que nunca diz ("foi culpa da transportadora").
- *Urgência*: a loja pode ser animada e ainda assim nunca escrever "corra". Registre o vocabulário permitido de prazo e o limite por campanha; o método de urgência honesta está em `copywriting.md`.
- *Elogio ao cliente*: algumas marcas tratam o cliente como parte de um grupo ("nossa comunidade", "VIP"), outras acham isso falso. Define o email de fidelidade e o de aniversário.

**Vocabulário.** Separe o que a **marca** diz do que o **cliente** diz: a marca escreve "sérum", o cliente escreve "o que passa antes do hidratante"; a marca escreve "linha Terra", o cliente escreve "aquela coleção bege". As palavras do cliente vão para as objeções das peças e para as `keywords` das bases de conhecimento; as da marca, para títulos e CTAs. "Como chama as coisas" evita a mistura mais comum: um email que diz "peça" e um WhatsApp que diz "produto" para o mesmo item.

**Frases certas e erradas lado a lado.** É a seção mais usada na hora de escrever, porque mostra a voz em vez de descrevê-la. Preencha as seis situações do template com frases que a loja escreveria **hoje** (tiradas do site e dos templates quando existirem; escritas por inferência e marcadas quando não). A coluna "assim não" é uma frase plausível, não um absurdo: "Prezado cliente, informamos que" em vez de "BLZ MANO" ensina mais, porque é o erro que de fato acontece. "Por quê" liga ao traço ou ao eixo violado.

**Regras de forma.** O que o kit tinha em quatro linhas, agora completo. Emoji pede lista fechada (quais) e lugar (fim da frase, nunca no assunto) porque "usa emoji: sim" vira cinco emojis em sequência; exclamação pede número; tratamento pede gênero (uma loja de moda feminina pode escrever "bem-vinda", uma de ferramentas escreve "boas-vindas"), e esse detalhe sai errado em toda peça quando ninguém decidiu.

**Assinatura.** Por canal, porque muda: o email assina no fim, o WhatsApp assina na primeira linha (é o que faz o cliente lembrar que pediu para receber), o SMS assina com a loja no início, o push não assina (o ícone faz isso). Se a assinatura é uma pessoa ("Ana, da Casa Verde"), o usuário precisa confirmar que ela existe ou aprovar o nome fictício; a IA do atendimento usa a mesma pessoa.

**A voz por canal.** A regra de ouro do brief diz que a peça muda de tom e de tamanho por canal, nunca de oferta. Esta tabela diz **o que** muda em cada canal (espaço, pessoalidade, ritmo) e repete, na coluna do meio, o que não muda. O exemplo de uma linha por canal é o teste: as seis linhas lidas em sequência precisam soar como a mesma loja.

**Fontes e inferências.** Rastreabilidade: o usuário lê e corrige. Conflito sem resolução (site formal, templates publicados informais e o usuário não respondeu) fica como pergunta aberta aqui e como pendência no estado do orquestrador; a voz segue a ordem de autoridade até a resposta.

## 4. O que nunca muda por canal

Valem para toda loja, em qualquer tom, e as skills de peça checam no pré-voo:

- A voz é da **loja**, nunca da Adstart, de "assistente", de "sistema" ou de IA. Nenhuma peça diz como foi feita.
- Nada de jargão de CRM na frente do cliente: "lead", "ticket", "oportunidade", "régua", "fluxo", "conversão", "base", "disparo". São palavras nossas, não da loja.
- **Tratamento, assinatura e vocabulário da marca** são os mesmos em todas as peças de uma campanha. Um email no "você" e um WhatsApp no "tu" são duas lojas.
- **Caixa alta** só em código de cupom. Sem "!!!", sem sequência de emoji, sem cifrão repetido: cansa, parece spam e pesa no filtro.
- **Nada inventado**: preço, cupom, prazo, frete, avaliação, "mais vendido" só com dado real. A voz pode ser animada; a afirmação precisa ser verdadeira.
- Sem travessão; vírgula ou ponto.

## 5. Exemplo preenchido (trecho)

Loja fictícia "Casa Verde" (café de pequenos produtores, assinatura e avulso), a mesma dos modelos das skills de peça:

```markdown
## 2. Personalidade em três traços
| Traço | É | Não é | No texto, vira |
|---|---|---|---|
| Próxima | fala como quem serve o café na sua cozinha | íntima a ponto de apelido ou piada pessoal | "Oi, Maria", "a gente", uma pergunta curta por mensagem |
| Direta | diz a origem, o preço, o prazo e o próximo passo | seca; nunca "segue em anexo" | número antes de adjetivo; frases de até 15 palavras |
| Curiosa | explica de onde vem o grão e como preparar | professoral | uma linha de "como preparar" ou "de onde vem" em toda oferta |

## 4. Como a marca fala de
- **Preço e desconto**: "15% off" no título, "15% de desconto" no corpo; preço final, sem "De/Por" (site não usa); justifica o preço pela origem ("direto do produtor, torrado na semana"), nunca por "qualidade premium". (fonte: site, página de produto)
- **Erro da loja**: assume na primeira frase, em "a gente" ("A gente errou o prazo do seu pedido"), diz o que vai fazer e quando; nunca culpa a transportadora; oferece frete da próxima compra, não cupom. (inferido: página de trocas + usuário confirmou em 10/11)
- **Urgência**: só com data e hora ("até domingo, 23h59"); "últimas horas" sim; "corra", "não perca", "imperdível" não; uma vez por campanha, na última chamada.
- **Elogio ao cliente**: agradece a compra em uma frase ("Obrigada por escolher café de gente que a gente conhece"); não usa "VIP" nem "cliente especial"; "quem já é de casa" para Fiéis e Campeões.

## 6. Frases certas e erradas
| Situação | Assim sim | Assim não | Por quê |
|---|---|---|---|
| Lembrar o carrinho | "Seu café ainda está aqui. Frete grátis acima de R$ 199 até hoje." | "Ei! Você esqueceu algo no carrinho!! Corre!" | energia 3, não 5; urgência só com fato; exclamação dupla |
| Pedir desculpa por atraso | "A gente errou o prazo do seu pedido. Ele sai amanhã e o frete da próxima é por nossa conta." | "Pedimos desculpas pelo transtorno. A transportadora teve um imprevisto." | assume em "a gente"; não culpa terceiro; diz o próximo passo |

## 9. A voz por canal
| Canal | Exemplo de 1 linha |
|---|---|
| Email | "Chegou o lote de Minas da semana. Torrado terça, na sua casa até sexta." |
| WhatsApp | "Oi, Maria! Ana, da Casa Verde. O lote de Minas chegou; quer que eu separe o seu?" |
| SMS | "Casa Verde: lote de Minas da semana no ar, frete gratis acima de R$199 ate sexta: https://casaverde.com.br/minas" |
| Push | título "Lote de Minas no ar" · corpo "Torrado terça, na sua casa até sexta. Frete grátis acima de R$ 199." |
| Popup | "Café de gente que a gente conhece. 10% na primeira sacola." |
| Atendimento com IA | "Oi! O lote de Minas sai torrado toda terça e chega em até 3 dias úteis para SP. Quer que eu confira o prazo para o seu CEP? Ana, da Casa Verde." |
```

As seis linhas soam como a mesma loja: "a gente", origem antes de adjetivo, uma pergunta curta onde cabe pergunta, número onde cabe número. É isso que a conferência de voz do portão 3 procura.
