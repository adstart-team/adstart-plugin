# Sistema visual do email

Um email bonito é um email calmo: poucas cores, uma hierarquia clara, muito espaço e um único ponto de ação. A maioria dos emails feios tem o problema oposto: cinco cores, três botões, texto colado nas bordas e um banner com todo o conteúdo dentro.

## Sumário

1. Grade e ritmo
2. Tipografia
3. Cor
4. Botões e cupom
5. Imagens
6. Celular e imagens bloqueadas
7. Rodapé
8. Blocos típicos de loja: barra de benefícios, preço, prova social
9. Entregabilidade
10. Checklist visual

## 1. Grade e ritmo

- O canvas tem 600 px. Trabalhe com `padding` lateral de 24 em todos os blocos (32 em marcas mais "editoriais"); assim o texto nunca encosta na borda.
- Ritmo vertical em múltiplos de 8: 8 entre título e parágrafo, 16 entre parágrafos e botão, 24 a 32 entre seções, 40 antes do rodapé. Use `padding.top`/`bottom` dos próprios blocos; não crie Text vazio como espaçador.
- Primeira dobra (o que aparece sem rolar, ~500 px): logo + barra de benefícios + hero/h1 + 1 parágrafo + botão. Produtos e detalhes vêm depois. Em promoção, o hero de imagem entra na dobra e empurra o parágrafo para baixo do h1.
- Alinhamento: escolha um e mantenha. Centralizado funciona para emails curtos e promocionais; à esquerda para conteúdo e marcas sóbrias. Não misture no mesmo email, exceto botão centralizado em email à esquerda.
- Faixas de cor (`backgroundColor` em um grupo de blocos) marcam seções: hero, bloco de cupom, rodapé. No máximo duas faixas coloridas por email além do rodapé.

## 2. Tipografia

- Fonte: a pilha da seção "Tipografia" do kit de marca em todo Heading e Text (`fontFamily`): a fonte do site primeiro, depois uma web-safe da mesma família (`Manrope, Helvetica, Arial, sans-serif`; `Playfair Display, Georgia, serif`). Gmail e Outlook caem no fallback, Apple Mail e iOS mostram a da marca; por isso o fallback é da mesma família e nunca o "padrão do renderer" sem olhar o site.
- Escala: h1 28 a 32 / peso 700 a 800; h2 22 a 24 / 700; h3 18 / 700; corpo 15 a 16 / lineHeight 24; texto pequeno (regras, endereço) 12 a 13 / lineHeight 18, cor mais clara.
- Títulos curtos (até 2 linhas em 600 px, ou seja, até ~45 caracteres em 30 px). Caixa de frase, não Title Case.
- Nunca `justify`. Nunca itálico como estilo de bloco.
- Tracking: `letterSpacing` só funciona no Coupon (2 no código); em Heading o renderer ignora.

## 3. Cor

Do kit de marca, use exatamente: 1 cor primária, 1 cor de destaque (opcional), 1 fundo, 1 cor de texto, 1 neutro claro para linhas e caixas. Nada além disso.

- **Primária**: botão principal, borda do cupom, ícones sociais custom, link inline. Só isso. Se tudo é primário, nada é.
- **Destaque**: no máximo um elemento por email (um selo de "novo", a faixa do cupom, um h2). Pode não usar.
- **Fundo**: branco ou o off-white do kit. Fundo escuro no email inteiro só se a marca é assim no site e as fotos de produto têm fundo escuro ou transparente; caso contrário os cards de produto ficam com quadrados brancos.
- **Texto**: o escuro do kit (não preto puro) sobre claro; branco sobre a primária. Texto secundário em um cinza médio com contraste ≥ 4,5:1.
- Contraste: texto sobre qualquer `backgroundColor` precisa de 4,5:1 (3:1 para texto ≥ 24 px). O validador calcula; se falhar, escureça o fundo ou troque o texto para branco.
- Sem gradiente, sem sombra, sem transparência: clientes de email não renderizam de forma confiável.

Proporção que fica bonita: 80% neutros (fundo, texto, linhas), 15% primária (botão, cupom, ícones), 5% destaque.

## 4. Botões e cupom

- Um botão primário: `size: large`, primária + texto branco, centralizado, `padding` 16 em cima e 24 embaixo. Formato (`pill`/`rounded`/`rectangle`) igual ao do site da loja.
- Repetir o botão só no fim de emails com mais de 3 seções, mesmo texto e cor.
- Ações secundárias são links em Text (`isHtml: true`, `<a>` na cor primária, sublinhado), nunca um segundo botão colorido. Se precisar muito de dois botões (ex.: "Ver masculino" / "Ver feminino"), coloque lado a lado em ColumnsContainer, mesmo estilo, e ainda assim um só com a cor primária e o outro em neutro escuro.
- Cupom: caixa interna branca, borda `dashed` na primária, código em 24 a 28 px / 700 / `letterSpacing` 2, container com o neutro claro ou a versão mais clara da primária como `backgroundColor`. Validade e regras em Text 12 a 13 px logo abaixo.

## 5. Imagens

- Logo: PNG ou JPG (nunca SVG: Gmail não renderiza), fundo transparente ou branco, `width` 120 a 180, `padding.top` 24 e `bottom` 8, peso ideal até 100 KB. Se a loja tem logo claro para fundo escuro, use-o só em faixa escura. Logo com gradiente só se for a única versão PNG pública, e avise.
- Hero: `width` 600, proporção 2:1 (600×300) ou 3:2. Fotografia real da marca ou do produto; nunca banco de imagem genérico, nunca texto importante dentro da imagem.
- Produto avulso: foto do feed (`imageLink`), `width` 280 a 400 quando ao lado de texto, 600 quando sozinha.
- Cards de produto (Products/SmartProducts): deixe o componente cuidar; só ajuste `template.imageHeight` se as fotos tiverem proporções muito diferentes.
- Ícones em ColumnsContainer (benefícios): 40 a 48 px, monocromáticos na primária, URL pública. Se não houver ícones da marca, use só Heading h3 + Text, sem ícone.
- Todo Image tem `alt`. Logo: nome da loja. Hero: o que mostra. Produto: o nome.

## 6. Celular e imagens bloqueadas

- Metade das aberturas é no celular, com o canvas reduzido a ~360 px. Texto em 3 ou 4 colunas empilha; mantenha 1 a 2 linhas por coluna.
- `two-columns` em Products quando há descrição; `three-columns` só com títulos curtos; `four-grid` apenas em promoções com muitos itens e títulos de até 3 palavras. Em SmartProducts os títulos são desconhecidos na montagem: use `three-columns` com `limit` 3 como padrão e troque para `two-columns` se a amostra do feed mostrar títulos com mais de ~40 caracteres.
- Botão: no celular, botão de largura total é o padrão de loja e aumenta a área de toque; use `fullWidth: true` em emails de um CTA (carrinho, promoção) e auto-largura centralizado em emails de conteúdo. Altura de toque mínima 44 px (`size: large`).
- Imagens bloqueadas (Gmail corporativo, Outlook): o email precisa continuar fazendo sentido só com Heading, Text e Button. Teste mentalmente removendo todas as Image.
- `deviceVisibility` para versões diferentes por dispositivo é opcional e dobra o trabalho; use só quando uma grade de 4 colunas fica realmente ruim no celular.

## 7. Rodapé

Ordem: Divider (neutro claro, 1 px) → Social (2 a 4 ícones, custom na primária ou `circle-black`) → Menu (até 4 links: conta, pedidos/rastreio, trocas, ajuda) → Text 12 px com razão social, CNPJ e endereço (se o site ou o usuário informam) e canal de atendimento → Text 12 px "Você recebe este email porque comprou ou se cadastrou na <Loja>." Cor cinza médio, centralizado. O backend acrescenta o link de descadastro depois disso; não escreva outro.

## 8. Blocos típicos de loja

**Barra de benefícios** (logo abaixo do logo): Text 12 a 13 px, cor secundária, centralizado, itens separados por " · ": "Frete grátis acima de R$ 199 · Troca em 30 dias · Até 6x sem juros". Com ícones da marca, ColumnsContainer de 3 colunas (Image 40 px + Text). Só benefícios reais do kit. É o primeiro remover de objeção do email e aparece em todo email promocional e de boas-vindas.

**Preço**: o componente Products mostra "De R$ X / Por R$ Y" quando há `salePriceAmount`. Logo abaixo da grade, um Text 12 px centralizado com o parcelamento da loja ("ou em até 6x sem juros") e, se houver, o limite de frete grátis. Nunca escreva preço no corpo que possa divergir do feed; o card é a fonte.

**Prova social** (um bloco, só com dado real):
- Nota + volume: Heading h3 "4,8 de 5 em 2.340 avaliações" + Text 1 frase.
- Depoimento: Text 15 px com a frase entre aspas e, abaixo, Text 13 px "Nome S., cidade". Em faixa `surface-muted`.
- Três depoimentos: ColumnsContainer de 3, cada um Heading h3 (nota) + Text (frase) + Text (nome).
- "Mais vendido": basta o Heading h2 da vitrine ("Os mais vendidos do mês") com SmartProducts `topSelling`.

**Selo de confiança**: Text 12 px perto do CTA ("Compra segura · Pagamento protegido · Entrega rastreada"); não use imagens de cadeado de banco de imagem.

## 9. Entregabilidade

O layout afeta se o email chega. Regras de loja:

- Nunca email só de imagem: Gmail e Outlook penalizam e, com imagens bloqueadas, a pessoa vê nada. Proporção saudável: a mensagem inteira legível em Heading/Text, imagens como reforço.
- Links: menos de ~20 destinos distintos (cada produto da vitrine conta um). Sem encurtadores, sem domínios diferentes do da loja além de redes sociais e WhatsApp.
- Imagens leves (logo até 100 KB, hero até 200 KB) e com `alt`.
- Assunto sem caixa alta, "!!!", "GRÁTIS", cifrão repetido ou emoji em sequência.
- Preheader preenchido; rodapé com identificação da loja e "por que você recebe".
- O renderer força `color-scheme: light only`; não se preocupe com dark mode, mas mantenha fundo claro e texto escuro sólidos.

## 10. Checklist visual

- [ ] Uma cor primária, uma de destaque no máximo, resto neutro
- [ ] Um h1, um botão primário (repetido no máximo uma vez)
- [ ] Padding lateral 24 em todos os blocos, nada encostado na borda
- [ ] Primeira dobra: logo, título, parágrafo, botão
- [ ] Contraste 4,5:1 em todo texto sobre fundo colorido
- [ ] Todas as Image com `alt`; mensagem principal fora das imagens
- [ ] Produtos em grade compatível com o tamanho dos títulos
- [ ] Barra de benefícios abaixo do logo (promo, boas-vindas, carrinho)
- [ ] Promoção e lançamento com hero de imagem e vitrine com fotos
- [ ] Parcelamento/frete em Text abaixo da vitrine
- [ ] Um bloco de prova social com dado real, ou nenhum
- [ ] Rodapé com identificação da loja e "por que você recebe", sem link de descadastro manual
- [ ] Menos de ~20 destinos de link; mensagem legível sem imagens
- [ ] Nenhum Html que um componente pudesse substituir
