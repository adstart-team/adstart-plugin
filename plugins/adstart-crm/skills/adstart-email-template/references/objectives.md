# Estrutura por objetivo

Cada email tem um objetivo, uma métrica e uma ação. Escolha o arquétipo, siga a estrutura e adapte à oferta. A ordem dos blocos importa: a pessoa decide em 3 segundos se continua lendo, então a promessa e o CTA aparecem antes da primeira dobra (logo + título + 1 parágrafo + botão).

## Sumário

1. Carrinho abandonado
2. Boas-vindas
3. Promoção com cupom
4. Lançamento / coleção
5. Recompra e cross-sell
6. Reativação (winback)
7. Pós-compra
8. Newsletter / conteúdo
9. Navegação abandonada
10. Volta ao estoque e queda de preço
11. Aniversário e fidelidade
12. Datas comerciais e sazonais
13. Ângulo por segmento de cliente
14. Supressões e frequência
15. Fluxos com mais de um email

Formato de cada arquétipo: objetivo e métrica, assunto e preheader, estrutura de blocos, componentes-chave, armadilhas. Todo arquétipo pressupõe a anatomia do `SKILL.md` (logo, barra de benefícios, hero, CTA, vitrine, prova social, objeções, rodapé); a estrutura abaixo diz o que muda.

## 1. Carrinho abandonado

**Objetivo**: a pessoa voltar e fechar o pedido. **Métrica**: clique no CTA e pedido em até 24h.

**Assunto**: lembrete concreto, sem culpa. "Seu carrinho está te esperando" · "{{first_name}}, ficou faltando pouco" · "Guardamos seus itens por mais 24h" (só se for verdade). **Preheader**: remove uma objeção: "Frete grátis acima de R$ 199" ou "Pagamento em até 6x".

**Estrutura**:
1. Image: logo + Text pequeno com a barra de benefícios (frete, troca, parcelamento)
2. Heading h1: "Seu carrinho ainda está aqui"
3. Text: 1 a 2 frases, tom de ajuda, não de cobrança
4. SmartProducts `abandonedCart` (fallback `topSelling`), limit 3, `three-columns` (ou `two-columns` se os títulos forem longos)
5. Button: "Finalizar compra" → URL fixa do carrinho da loja (pendência: link dinâmico no editor; `{{cartLink}}` derruba o backend)
6. Prova social (E2 em diante): Text com nota média e número de avaliações reais, ou "mais de N pedidos entregues este mês"
7. Text pequeno: objeções reais da loja (frete, troca, parcelamento, segurança) ou, se a loja não tem essas políticas, o canal de atendimento (WhatsApp, central de ajuda)
8. Rodapé: Divider, Social, Menu, Text com endereço e "por que você recebe"

**Componentes-chave**: SmartProducts com o carrinho real; Button para o carrinho.

**Armadilhas**: cupom no primeiro email ensina a abandonar para ganhar desconto (reserve para o 2º ou 3º email, e só se o usuário aprovar); urgência inventada ("últimas unidades") sem dado; mais de um botão.

## 2. Boas-vindas

**Objetivo**: primeira compra ou primeira ação (seguir, responder, completar perfil). **Métrica**: clique e primeira compra em 7 dias.

**Assunto**: promessa da marca, não "Bem-vindo". "Você chegou no lugar certo para [benefício]" · "Seu cupom de boas-vindas está aqui" (se houver cupom). **Preheader**: o que a pessoa ganha por ter entrado.

**Estrutura**:
1. Image: logo + barra de benefícios
2. Image: hero (se houver foto boa da marca; opcional)
3. Heading h1: a promessa
4. Text: quem é a loja em 2 frases, na voz dela
5. Coupon (se houver cupom) + Text com validade
6. Button: "Conhecer a loja" / "Usar meu cupom"
7. ColumnsContainer 3 colunas: três razões para comprar (frete, troca fácil, atendimento), cada uma Heading h3 + Text curto
8. SmartProducts `topSelling` (fallback `fallbackFeedTop`), limit 3, com Heading h2 "Os queridinhos de quem já comprou"
9. Rodapé

**Armadilhas**: contar a história da empresa em 5 parágrafos; três CTAs; prometer cupom que o usuário não confirmou.

## 3. Promoção com cupom

**Objetivo**: compra dentro do prazo. **Métrica**: uso do cupom e receita.

**Assunto**: benefício + prazo, concreto. "15% off até domingo" · "Só hoje: frete grátis em tudo" · "{{first_name}}, seu desconto vence amanhã". Nunca "IMPERDÍVEL", "!!!" ou caixa alta. **Preheader**: o código ou a regra ("Cupom VERAO15 no carrinho").

**Estrutura**:
1. Image: logo + barra de benefícios (+ Menu de categorias se a loja for de catálogo grande)
2. Image: hero da campanha ou do produto em destaque, largura 600, `linkUrl` para a coleção (obrigatório quando a loja tem foto; é o que faz o email parecer de loja e não de boleto)
3. Heading h1: a oferta em números ("15% off em toda a loja")
4. Text: uma frase com o prazo real
5. Coupon com o código, `url` para a coleção ou carrinho
6. Text pequeno: regras (validade, mínimo, exclusões, "enquanto durar o estoque" se for o caso)
7. Button: "Aproveitar a oferta"
8. Products (2 a 4 escolhidos) ou SmartProducts `offers` (fallback `topSelling`), com Heading h2; abaixo da grade, Text pequeno com parcelamento ("em até 6x sem juros")
9. Prova social: um bloco (nota, nº de avaliações ou depoimento real)
10. Button repetido (opcional, se o email ficou longo)
11. Rodapé

**Armadilhas**: cupom como texto solto em vez de Coupon; prazo diferente entre assunto, corpo e regras; cor de destaque "promoção" que não existe no kit da marca (use a primária e, no máximo, o destaque do kit); promoção só de texto quando a loja tem fotos; mandar para quem comprou nos últimos dias com preço cheio (supressão).

## 4. Lançamento / coleção

**Objetivo**: visita à coleção e primeira venda do produto novo. **Métrica**: clique e vendas do produto.

**Assunto**: o novo, nomeado. "Chegou: [produto/coleção]" · "A [coleção] que você pediu". **Preheader**: o diferencial em 6 palavras.

**Estrutura**:
1. Image: logo
2. Image: hero do produto (largura total), `linkUrl` para a coleção
3. Heading h1: nome do lançamento
4. Text: por que existe, em 2 frases
5. Button: "Ver a coleção"
6. Products `three-columns` ou `four-grid` com os destaques + Text pequeno com parcelamento
7. ColumnsContainer 2 colunas: imagem de detalhe + texto de material/benefício (opcional)
8. Prova social se já houver (avaliações do produto anterior da linha, "esgotou em 3 dias na última coleção")
9. Rodapé

**Armadilhas**: hero sem texto fora da imagem; descrição técnica longa; faltar o botão antes dos produtos.

## 5. Recompra e cross-sell

**Objetivo**: nova compra relacionada à anterior. **Métrica**: pedidos da audiência em 14 dias.

**Assunto**: ligado ao que a pessoa comprou. "Para combinar com o que você já tem" · "Hora de repor o [produto]" (consumíveis). **Preheader**: a sugestão concreta.

**Estrutura**:
1. Image: logo
2. Heading h1: "Pra completar o que você escolheu"
3. Text: referência ao pedido anterior sem inventar detalhes (só com variável/CDP confiável)
4. SmartProducts `similarToRecentlyViewed` (fallback `topSelling`), limit 3
5. Button: "Ver sugestões"
6. Rodapé

**Armadilhas**: afirmar "você comprou X" sem dado real; sugerir o mesmo produto já comprado (exceto consumível).

## 6. Reativação (winback)

**Objetivo**: trazer de volta quem não compra há meses. **Métrica**: clique e pedido em 30 dias.

**Assunto**: honesto e leve. "Sentimos sua falta (e temos novidades)" · "{{first_name}}, muita coisa mudou por aqui". **Preheader**: o incentivo, se houver.

**Estrutura**:
1. Image: logo
2. Heading h1: "Faz tempo, né?"
3. Text: o que há de novo em 2 frases (sem drama)
4. Coupon (opcional, com validade) ou Text com benefício
5. Button: "Ver o que mudou"
6. SmartProducts `recentlyViewed` (fallback `topSelling`), limit 3
7. Rodapé

**Armadilhas**: tom de culpa; cupom alto demais sem aprovação; não dar motivo além do desconto.

## 7. Pós-compra

**Objetivo**: confiança, uso do produto e próximo passo (avaliar, acompanhar, comprar acessório). **Métrica**: clique e avaliações.

**Assunto**: útil, não promocional. "Como cuidar do seu [produto]" · "Seu pedido está a caminho: o que vem agora". **Preheader**: a dica principal.

**Estrutura**:
1. Image: logo
2. Heading h1: a utilidade
3. Text: 2 a 3 parágrafos curtos ou ColumnsContainer com passos
4. Button: ação única (rastrear, avaliar, ver guia)
5. SmartProducts `similarToRecentlyViewed` (fallback `topSelling`), limit 2, com Heading h2 "Combina com o seu" (opcional)
6. Rodapé com canal de atendimento em destaque

**Armadilhas**: vender antes de ajudar; dados de pedido que o template não tem (número, prazo) sem variável.

## 8. Newsletter / conteúdo

**Objetivo**: relacionamento e tráfego. **Métrica**: abertura e cliques distribuídos.

**Assunto**: o tema mais forte da edição. **Preheader**: o segundo tema.

**Estrutura**:
1. Image: logo
2. Menu: 3 a 4 categorias (opcional)
3. Heading h1: tema principal + Image + Text + Button "Ler mais"
4. Divider ou espaço
5. ColumnsContainer 2 colunas: dois temas secundários (Image + Heading h3 + Text + link em Text)
6. Products ou SmartProducts `topSelling`, limit 3
7. Rodapé

**Armadilhas**: 6 seções do mesmo peso; botão em cada seção (só o principal é Button; os outros, link em Text com `isHtml`).

## 9. Navegação abandonada

**Objetivo**: quem viu produto e não colocou no carrinho voltar à página. **Métrica**: clique e adição ao carrinho em 48h. Mais leve que carrinho abandonado: sem urgência, sem cupom.

**Assunto**: curiosidade, não cobrança. "Ainda pensando nisso?" · "Dá uma segunda olhada". **Preheader**: o diferencial ou a objeção removida.

**Estrutura**: logo + benefícios → Heading h1 "O que você viu continua por aqui" → Text 1 frase → SmartProducts `recentlyViewed` (fallback `topSelling`), limit 3 → Button "Ver de novo" → SmartProducts `similarToRecentlyViewed` opcional com h2 "Parecidos" → rodapé.

**Armadilhas**: parecer vigilância ("vimos que você olhou"); mandar mais de um por semana; cupom (ensina a esperar).

## 10. Volta ao estoque e queda de preço

**Objetivo**: converter intenção já declarada (produto esgotado que voltou, preço que caiu). **Métrica**: compra do item em 24h. Depende de dado real do feed ou de audiência da CDP; sem isso, não existe.

**Assunto**: o fato + o produto. "Voltou: [produto]" · "[Produto] baixou de preço". **Preheader**: o preço novo ou "estoque limitado" só se for verdade.

**Estrutura**: logo → Heading h1 com o fato → Products `single-column` com o item (snapshot do feed; `showPriceComparison: true` na queda de preço) → Button "Comprar agora" → Text de garantia/objeção → rodapé.

**Armadilhas**: "últimas unidades" sem dado; mandar para quem já comprou o item.

## 11. Aniversário e fidelidade

**Objetivo**: recompra com sensação de reconhecimento. **Métrica**: uso do benefício em 30 dias.

**Assunto**: pessoal e direto. "Um presente de aniversário da [Loja]" · "Você é cliente Campeã: um mimo para você". **Preheader**: o benefício.

**Estrutura**: logo → Heading h1 com o reconhecimento → Text 2 frases, sem bajulação → Coupon com o benefício e validade → Button "Escolher meu presente" → SmartProducts `similarToRecentlyViewed` (fallback `topSelling`) → rodapé.

**Armadilhas**: benefício menor que a última promoção pública (vira insulto); emoji de bolo e confete sem o kit permitir; dado de aniversário sem campo preenchido na base.

## 12. Datas comerciais e sazonais

Black Friday, Dia das Mães, Dia dos Namorados, Natal, Dia do Consumidor, volta às aulas: a loja compete com todas as outras na mesma caixa de entrada. Regras:

- Sequência mínima: aquecimento (o que vem, sem preço), abertura (a oferta), lembrete (prazo), última chamada (horas). Cada um é um template.
- Hero por imagem é obrigatório; o assunto nomeia a data e o benefício ("Black Friday: até 50% off, só até domingo").
- Vitrine por categoria com Heading h2 por grupo ("Para ela", "Para a casa") e Products de 2 a 4 por grupo; no máximo 3 grupos.
- Guia de presentes = ColumnsContainer com 2 colunas de Image + Heading h3 + Text + link em Text.
- Prazo de entrega para chegar antes da data em Text destacado perto do CTA: é a objeção número um dessas datas.
- Suprima quem comprou na abertura ao enviar o lembrete e a última chamada.

## 13. Ângulo por segmento de cliente

A Adstart segmenta clientes em Campeão, Fiel, Novo, Em risco e Hibernando. O mesmo objetivo muda de ângulo e de oferta por segmento; nunca mande a mesma promoção para todos quando o segmento existe.

| Segmento | Ângulo | Oferta | Vitrine |
|---|---|---|---|
| Campeão | reconhecimento, acesso antecipado, novidades primeiro | benefício exclusivo, não desconto alto | `similarToRecentlyViewed`, lançamentos |
| Fiel | continuidade, recompra, complemento do que já tem | frete grátis, brinde, parcelamento | `similarToRecentlyViewed` |
| Novo | confiança, primeira recompra, mostrar o catálogo | cupom de 2ª compra moderado | `topSelling` |
| Em risco | lembrar o valor, remover atrito | desconto claro com prazo curto | `recentlyViewed` → `topSelling` |
| Hibernando | novidade real, motivo para voltar | incentivo maior com validade | `offers` → `topSelling` |

Assunto e primeira frase devem refletir o segmento; o resto do layout é o mesmo.

## 14. Supressões e frequência

Não é layout, mas um email certo para a pessoa errada custa descadastro e reputação do domínio. Registre na `description` do template e configure na campanha:

- Promoção: suprimir quem comprou nos últimos 7 a 14 dias (categoria ou loja), quem tem reclamação/troca aberta, e quem recebeu outra promoção nas últimas 48h.
- Carrinho e navegação: sair do fluxo ao comprar (`isCustomerPlacedOrder`) ou ao fechar o carrinho (`customerCartIsOpen`); no máximo um fluxo comportamental ativo por pessoa por vez.
- Reativação: um ciclo por trimestre; quem não reage em dois ciclos sai da base promocional (sunset).
- Frequência total: 2 a 3 emails por semana por pessoa no máximo, contando fluxos.

## 15. Fluxos com mais de um email (e de mais de um canal)

Cada passo abaixo é uma peça; a jornada completa, com esperas, decisões e os outros canais (WhatsApp para alta intenção, SMS para última chamada, push como reforço), é montada por `adstart-journey-builder` a partir do mesmo brief de mensagem. Aqui ficam só os ângulos de cada email.

Quando o pedido é um fluxo, cada email é um template separado com um ângulo diferente. Modelos prontos:

**Carrinho abandonado (3 emails)**
- E1, 1h: lembrete + itens do carrinho (sem cupom)
- E2, 24h: objeções (frete, troca, pagamento) + itens
- E3, 72h: incentivo (cupom aprovado pelo usuário ou frete) + prazo real

Entre cada email, nó `secondsToWait` e nó de decisão `customerCartIsOpen` (só continua se o carrinho segue aberto) ou `isCustomerPlacedOrder` (sai se comprou).

**Navegação abandonada (2 emails)**
- E1, 4h: o que viu + parecidos
- E2, 48h: prova social + objeções (sem cupom)

**Boas-vindas (3 emails)**
- E1, imediato: promessa + cupom (se houver)
- E2, 2 dias: os mais vendidos + razões para confiar
- E3, 5 dias: conteúdo útil ou história da marca + lembrete do cupom

**Pós-compra (2 emails)**
- E1, 3 dias após a entrega: como usar/cuidar
- E2, 10 dias: avaliação + cross-sell leve

Nomeie os templates com a posição: `<Loja> | Carrinho abandonado | E2 (24h)`.
