---
name: adstart-brand-voice
description: 'Monta o guia de voz de uma loja cliente da Adstart (`voz-{slug}.md`) a partir do que o usuário disser, do site da loja, dos templates de email publicados e de WhatsApp aprovados na Adstart, das avaliações e da voz do cliente - personalidade em três traços, como a marca fala de preço, erro, urgência e elogio, frases certas e erradas lado a lado, regras de emoji, exclamação e tratamento, assinatura e como a voz muda por canal (email, WhatsApp, SMS, push, popup, atendimento com IA) - no formato de `shared/brand-voice.md`, com tudo que foi inferido marcado. Use sempre que o usuário pedir o tom de voz, a voz da marca, "como a loja fala", um guia de redação, "escreve do jeito da loja", pedir para padronizar o texto entre canais, reclamar que as peças "parecem de IA" ou "não têm a cara da marca", ou quando uma skill de peça precisar da voz e o guia não existir, mesmo que não diga "brand voice" nem "MCP". Só lê - nunca cria template, campanha nem base, e nunca executa action do MCP.'
---

# Voz da marca (adstart-brand-voice)

Uma campanha da Adstart sai em até cinco canais escritos por skills diferentes, e a IA do atendimento responde o cliente que clicou. Se cada uma inferir o tom sozinha a partir de quatro linhas do kit de marca, a loja soa como cinco lojas. Esta skill escreve, uma vez por loja, o guia de voz que todas leem: quem a marca é em três traços, o que ela chama as coisas, como trata o cliente, como pede desculpa, até onde vai a exclamação, e como tudo isso encolhe em um SMS ou se estica em um email. O formato do guia, com o porquê de cada seção, está em `../../shared/brand-voice.md`; esta skill é o processo de preenchê-lo com evidência, não com adjetivos.

Camada 1 do plugin `adstart-crm` (entender). **Só leitura**: `list_businesses`, `list_email_templates`, `list_whatsapp_templates`, WebFetch do site e arquivos da pasta. Nenhuma action do MCP, nenhum template criado, nenhuma base alterada. O kit de marca (`adstart-brand-kit-<slug>.md`, visual e links) continua sendo escrito pela `adstart-email-template`; se ele existir, esta skill lê a seção "Voz" dele como uma das fontes e não o reescreve.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/brand-voice.md`: o template de `voz-<slug>.md`, a ordem de autoridade e a explicação de cada seção. É o que você vai preencher.
- `../../shared/copywriting.md`: o método de escrita que o guia alimenta (estrutura, prova, urgência, formatos). Você não repete nada dele no guia; só aponta.
- `../../shared/mcp-fontes.md`: Code Mode e projeção do `return`.
- `references/extracao.md`: o que ler no site e nos templates, com o código das chamadas projetadas e as páginas do site que importam.
- `references/inferencia.md`: como transformar evidência em traço, eixo e frase; sinais que separam voz da loja de texto da plataforma; o que a categoria da loja sugere quando falta tudo.

## Fluxo

### 1. Business, pasta e o que o usuário já sabe

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. Procure na pasta de trabalho: `voz-<slug>.md` (se existir e o usuário não pediu para refazer, mostre a data e pergunte se quer atualizar ou só usar), `adstart-brand-kit-<slug>.md` (seção "Voz" e "Referências de voz"), `voz-do-cliente-<slug>.md` (vocabulário do cliente, promessas, prova social), `dossie-<slug>.md` (seção 3, vertical; seção 10, voz do cliente), `catalogo-<slug>.md` (nomes dos produtos como a loja escreve).
3. Pergunte ao usuário, **uma vez e sem travar**, o que só ele sabe: há um manual de marca ou tom de voz escrito? A assinatura é uma pessoa real (nome) ou a equipe? Algo que a marca nunca diz? Palavras que o fundador odeia? Tratamento (você/tu) e gênero quando o site não deixa claro? O que ele responder é a fonte 1 e não leva marca de inferido. O que não responder, você infere e marca.

### 2. Ler o site

Com `websiteUrl`, leia via WebFetch (ou browser) as páginas que mostram a voz escolhida com calma, em ordem de prioridade: **sobre / nossa história**, **home** (hero, banners, títulos de seção), **duas páginas de produto** (descrição, não ficha técnica), **FAQ ou ajuda**, **política de trocas e entrega**, **rodapé** (assinatura, slogan, redes). Pare quando tiver 5 a 6 páginas ou quando as páginas começarem a repetir. `references/extracao.md` diz o que anotar em cada uma e como separar texto da loja de texto da plataforma ("Adicionar ao carrinho", "Minha conta" e avisos de cookie são da plataforma e não contam).

Anote, com a página de origem: a frase de identidade, pronomes e tratamento ("você", "a gente", "nós"), abertura e despedida, presença de emoji e exclamação, as 15 a 20 palavras que mais se repetem fora do nome dos produtos, como o preço e o desconto aparecem, como a política de trocas pede desculpa ou assume erro, e qualquer frase que soe como a marca falando (vai direto para "frases certas"). Site sem texto próprio (só catálogo) é um resultado válido: registre e desça para as fontes seguintes.

### 3. Ler o que a loja já mandou

Uma chamada de `execute` projetada (código em `references/extracao.md`): `list_email_templates` filtrando `status: "published"` e devolvendo `name`, `subject`, `preheader` e os primeiros 300 caracteres de texto do `document` (ou do `html` sem tags) dos 10 mais recentes; `list_whatsapp_templates` filtrando `templateStatus: "approved"` e devolvendo `name`, `body` cortado em 300 e os textos de `buttons`. As listas não paginam e a resposta completa tem centenas de KB: projete sempre.

Separe **templates da loja** de **modelos da plataforma e testes**: nome com "Teste", "E2E", "Modelo", "Template padrão", placeholders nomeados (`{{nome_loja}}`, `{{cupom_valor}}`), texto genérico que serve para qualquer loja, ou assunto em inglês são da plataforma e saem da amostra (conte-os na seção 10 do guia). O que sobrar mostra como a loja de fato falou com a base: tratamento, emoji, assinatura, formato de preço, palavras. Quando contrariar o site (templates com emoji e gíria, site sóbrio), o site vence e o conflito vai para a seção 10 e para a pergunta ao usuário.

### 4. Ler o cliente

Se `voz-do-cliente-<slug>.md` existir, tire dele: as palavras do cliente por tema (vão para "Palavras do cliente" e para as `keywords` da IA), as promessas confirmadas (vão para "Como a marca fala de preço" e para a prova) e as frases de prova social utilizáveis. Se o usuário fornecer avaliações, leia 20 a 30 das 5 estrelas e 10 das 1 a 3 estrelas: as primeiras dão o vocabulário do elogio ("o café é outro nível", "chegou rapidinho"); as segundas dizem onde a marca precisa saber pedir desculpa. Nunca copie nome, email ou telefone de cliente para o guia; cite por primeiro nome e cidade quando a avaliação for pública, ou anonimize.

### 5. Inferir e escrever

Com `references/inferencia.md`, transforme a evidência no guia, seção por seção, na ordem do template de `../../shared/brand-voice.md`:

- **Três traços**: escolha os três que a evidência sustenta (cada um com pelo menos duas ocorrências em fontes diferentes, ou uma do usuário), escreva o "não é" como o limite que a própria loja respeita e a coluna "no texto, vira" como escolha concreta de escrita. Traço sem evidência é inferência pela categoria e vai marcado.
- **Eixos**: posicione de 1 a 5 com a fonte ao lado. Site e templates divergindo em mais de 2 pontos é conflito: registre e pergunte.
- **Como a marca fala de**: preço (formato e justificativa, do site e dos templates), erro (da política de trocas e das avaliações negativas; sem evidência, proponha o padrão conservador "assume direto, em 'a gente', sem culpar terceiro" e marque), urgência (vocabulário visto nos templates; o limite vem de `copywriting.md`), elogio (como o site fala do cliente), a própria loja (pronome), concorrência.
- **Vocabulário**: palavras da marca (site e templates), palavras do cliente (avaliações e voz do cliente), termos da categoria em dois níveis, palavras a evitar (o que o usuário disse mais o que o site evidentemente não usa), "como chama as coisas".
- **Frases certas e erradas**: as seis situações do template. "Assim sim" sai do site ou dos templates quando existir frase real (cite a origem); quando não, escreva na voz inferida e marque. "Assim não" é a versão plausível que violaria um traço, não uma caricatura.
- **Regras de forma**: tratamento com gênero, emoji com lista fechada e lugar, exclamação com número, mais as regras fixas do plugin.
- **Assinatura por canal** e **a voz por canal**, com um exemplo de uma linha em cada um dos seis canais. Leia as seis linhas em sequência: se não soam como a mesma loja, reescreva até soarem.
- **Fontes e inferências**: tudo que foi lido, o que confirmou, o que contrariou, o que foi inferido pela categoria, os conflitos abertos.

Salve como `voz-<slug>.md` na pasta de trabalho. Se `adstart-brand-kit-<slug>.md` existir, acrescente na seção "Voz" dele uma linha "Guia completo: `voz-<slug>.md` (dd/mm/aaaa)"; não reescreva o resto do kit.

### 6. Mostrar

No chat, 8 a 12 linhas: a loja em uma frase, os três traços com o "no texto, vira", a posição nos três eixos, tratamento e assinatura, as duas frases certas mais representativas, e as perguntas abertas (conflitos e inferências que precisam de confirmação). Peça ao usuário para corrigir o que estiver errado; o guia é dele. Diga quem vai usar o arquivo (skills de peça, curadoria de base, conferência de voz do orquestrador) e que ele vale até a marca mudar.

## Exemplo de saída (trecho do chat)

Loja de café com site próprio, 6 templates publicados (2 da loja, 4 da plataforma), 3 WhatsApp aprovados, voz do cliente de 20 dias:

```
Voz da Casa Verde (voz-casa-verde.md, 10/11/2026)
Em uma frase: café de pequenos produtores, torrado na semana, para quem quer saber de onde vem o que bebe.
Traços: Próxima (fala como quem serve o café na sua cozinha; "a gente", "Oi, Maria") · Direta (origem, preço
e prazo antes de adjetivo; frases de até 15 palavras) · Curiosa (uma linha de "de onde vem" ou "como preparar"
em toda oferta). Eixos: proximidade 4 (site), energia 3 (site; os templates da loja estão em 4, com uma
exclamação por email), vocabulário 4 (site e avaliações: "lote", "torra", "produtor", "coado").
Tratamento: você, "Oi", gênero pelo nome. Assinatura: "Ana, da Casa Verde" (WhatsApp aprovado usa; confirmar
que a Ana existe) · email "Equipe Casa Verde".
Frases: "Seu café ainda está aqui. Frete grátis acima de R$ 199 até hoje." · "A gente errou o prazo do seu
pedido. Ele sai amanhã e o frete da próxima é por nossa conta." (inferido: política de trocas + avaliações)
Abertas: (1) a Ana é uma pessoa real? (2) o site não usa emoji e os 2 emails da loja usam 1 no fim; proponho
sem emoji. (3) "sacola" (site) ou "carrinho" (templates)? Proponho "sacola".
```

## Quando parar e perguntar

- Site e templates da loja divergem em tratamento ("você" no site, "tu" nos emails) ou em registro (formal e informal): não escolha em silêncio; mostre as duas evidências e pergunte. Até a resposta, o site vence e a pergunta fica aberta no guia e no estado do orquestrador.
- Assinatura com nome de pessoa nos templates e o usuário não confirmou: a IA do atendimento e o WhatsApp vão assinar como ela; pergunte antes de consolidar.
- Site sem texto próprio, nenhum template da loja e nenhuma avaliação: o guia sai inteiro marcado como inferido pela categoria, com a lista do que o usuário precisa confirmar; diga isso no topo, e que as peças podem sair com esse guia, mas que uma revisão dele de 10 minutos pelo dono vale mais que qualquer ajuste depois.
- Loja que vende produto restrito ou sensível (suplementos, bebidas, saúde): registre que a voz não pode prometer efeito nem resultado, e que isso vale para a Meta também (`../adstart-whatsapp-template/references/aprovacao-meta.md`).

## Armadilhas

- **Adjetivo sem evidência**: "autêntica, moderna e acolhedora" serve para qualquer loja e não muda uma frase. Cada traço precisa da coluna "no texto, vira" e de uma fonte.
- **Templates da plataforma lidos como voz da loja**: toda conta acumula modelos padrão da plataforma e testes. Filtre pelo nome e pelo teor antes de contar.
- **Voz do cliente confundida com voz da marca**: o cliente escreve "chegou rapidinho"; a marca escreve "entrega em 2 dias para SP". As palavras do cliente vão para objeções e keywords, não para o título do email.
- **Reescrever o kit de marca**: cores, logo e links são da `adstart-email-template`. Você acrescenta uma linha na seção "Voz" e para.
- **Guia longo demais**: o template cabe em 2 a 3 páginas; quem escreve a peça precisa achar o tratamento e a frase certa em 30 segundos. Tabelas, não parágrafos.
- **Executar qualquer action**: esta skill nunca cria nem altera nada na Adstart. Se o usuário pedir "e já cria o email", a peça é da `adstart-email-template`, com este guia como entrada.

## Arquivos

- `references/extracao.md`: páginas do site e o que anotar; código projetado de `list_email_templates` e `list_whatsapp_templates`; como separar loja de plataforma; leitura de avaliações.
- `references/inferencia.md`: de evidência a traço, eixo e frase; sinais por eixo; padrões por categoria de loja para quando falta tudo; como escrever "assim não" útil.
- `evals/evals.json`: prompts de teste.
