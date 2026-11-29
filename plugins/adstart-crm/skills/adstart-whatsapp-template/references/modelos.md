# Modelos de WhatsApp por arquétipo

Cada modelo traz posição típica no fluxo, categoria, body pronto, `body_variables` e botão. A loja de exemplo é "Casa Verde" com a vendedora "Ana" (troque pelo kit de marca); oferta, cupom e prazo são ilustrativos e **vêm do brief**: nunca copie o valor daqui. Os bodies passam no checklist de `aprovacao-meta.md` (loja na primeira linha, nenhum placeholder nas pontas, até 6 linhas, um botão ou uma pergunta).

Convenção de nome: `<loja>_<arquetipo>_<etapa>_<aaaa_mm>`, por exemplo `casaverde_carrinho_e2_2026_10`.

## Sumário

1. Carrinho abandonado
2. Boas-vindas
3. Promoção com cupom
4. Lançamento / coleção
5. Recompra e cross-sell
6. Reativação (winback)
7. Pós-compra
8. Navegação abandonada
9. Ângulo por segmento

## 1. Carrinho abandonado

Posição: E2 do fluxo (email em E1, 1 h; WhatsApp 24 h depois se o carrinho segue aberto e `isInBusinessHours`). Categoria `marketing`. Sem cupom no primeiro toque de WhatsApp; a oferta, se o brief trouxer, é frete ou um benefício já existente.

```
Oi, {{1}}! Aqui é a Ana, da Casa Verde.
Seu carrinho continua guardado, com frete grátis acima de R$ 199.
Se quiser, finalizo para você: é só tocar no botão.
Qualquer dúvida de tamanho ou prazo, me responde por aqui.
```

- `body_variables`: `[{ order: 1, type: "customerFirstName", example: "Maria" }]`
- `buttons`: `[{ text: "Finalizar compra", dynamic: { type: "cartLink", order: 1 } }]`
- Variante com pergunta (loja com atendimento humano, sem botão): troque a 3ª linha por "Quer que eu separe no seu tamanho?" e envie `buttons: []`.
- Variante E3 com incentivo aprovado: "Para fechar hoje, o cupom VOLTA10 dá 10% até 23h59." (só com o cupom no brief).

## 2. Boas-vindas

Posição: E2 (email imediato; WhatsApp no dia seguinte, só para quem deu opt-in no cadastro). Categoria `marketing`.

```
Oi, {{1}}! Ana aqui, da Casa Verde. Que bom ter você por perto.
Para a primeira compra, o cupom BEMVINDA10 dá 10% até 20 out.
Se quiser uma dica do que mais sai por aqui, me responde "dica".
```

- `body_variables`: `[{ order: 1, type: "customerFirstName", example: "Maria" }]`
- `buttons`: `[{ text: "Ver a loja", static: { url: "https://casaverde.com.br" } }]` ou `[]` se a estratégia prefere a pergunta.
- Sem cupom no brief: troque a 2ª linha pela promessa da marca ("Tudo aqui é feito em pequenos lotes, com troca grátis em 30 dias").

## 3. Promoção com cupom

Posição: última chamada (D-1 ou dia final), só para a audiência de alta intenção (Em risco de alto valor, clicou no email e não comprou). Categoria `marketing`. Mídia: imagem da campanha, se houver `file_id`.

```
Casa Verde: a Semana do Verão termina hoje.
15% off em toda a loja com o cupom VERAO15, até 23h59.
Frete grátis acima de R$ 199 e troca em 30 dias, como sempre.
Se já comprou, pode ignorar esta mensagem.
```

- `body_variables`: `[]` (promoção sem nome funciona e evita o erro do nome vazio)
- `buttons`: `[{ text: "Usar o cupom", static: { url: "https://casaverde.com.br/verao" } }]`
- Com nome: comece por "Oi, {{1}}! Casa Verde aqui." e adicione a variável 1.

## 4. Lançamento / coleção

Posição: D0 para Campeões e Fiéis (acesso antecipado é a oferta; não precisa de cupom). Categoria `marketing`. Mídia: foto do produto.

```
Oi, {{1}}! Ana, da Casa Verde.
Chegou a linha Terra, e você vê antes de todo mundo: só amanhã ela entra no site.
São 6 peças em algodão orgânico, de R$ 149 a R$ 289.
Quer que eu reserve alguma no seu tamanho?
```

- `body_variables`: `[{ order: 1, type: "customerFirstName", example: "Maria" }]`
- `buttons`: `[{ text: "Ver a coleção", static: { url: "https://casaverde.com.br/terra" } }]` (se usar o botão, tire a pergunta da última linha)

## 5. Recompra e cross-sell

Posição: ciclo de recompra do produto (C do dossiê), para Fiéis; email primeiro, WhatsApp só em consumíveis de ciclo curto e ticket relevante. Categoria `marketing`.

```
Oi, {{1}}! Ana, da Casa Verde.
Seu café costuma durar uns 30 dias, então deve estar perto de acabar.
Reponho com frete grátis até sexta, 25 out, sem cupom nem pegadinha.
Quer o mesmo moído ou prefere em grão desta vez?
```

- `body_variables`: `[{ order: 1, type: "customerFirstName", example: "Maria" }]`; com categoria favorita da CDP, `{ order: 2, type: "cdp", metadata: { fieldApiName: "favorite_category" }, example: "Cafés" }` no lugar de "café".
- `buttons`: `[]` (a pergunta é a conversão) ou `[{ text: "Repor agora", static: { url: "https://casaverde.com.br/cafes" } }]`.
- Nunca afirme "você comprou X" sem a variável ou a audiência garantirem.

## 6. Reativação (winback)

Posição: toque único para Em risco de alto valor (`high_value_at_risk`), depois do email; Hibernando recebe só email (custo). Categoria `marketing`.

```
Oi, {{1}}! Ana, da Casa Verde. Faz um tempo, né?
Muita coisa mudou: nova coleção, troca grátis e entrega em 2 dias para SP.
Para voltar, o cupom VOLTEI20 dá 20% até 25 out.
Se não fizer sentido agora, tudo bem, é só ignorar.
```

- `body_variables`: `[{ order: 1, type: "customerFirstName", example: "Maria" }]`
- `buttons`: `[{ text: "Ver o que mudou", static: { url: "https://casaverde.com.br/novidades" } }]`

## 7. Pós-compra

Dois casos. O **informativo** (pedido enviado, rastreio) é `utility` e, se a loja já tem a notificação transacional da plataforma, não duplique. O **útil** (como usar, avaliar) é `marketing` se tiver qualquer convite comercial.

Rastreio (`utility`, zero oferta):

```
Casa Verde: seu pedido {{1}} saiu para entrega.
Acompanhe pelo botão abaixo. Se precisar de algo, é só responder.
```

- `body_variables`: `[{ order: 1, type: "platformOrderId", example: "12345" }]`
- `buttons`: `[{ text: "Rastrear pedido", dynamic: { type: "orderTrackingLink", order: 1 } }]`

Pagamento pendente (`utility`):

```
Casa Verde: seu pedido {{1}} está reservado, mas o pagamento ainda não entrou.
O link abaixo vale até amanhã, 23h59. Depois disso, o estoque é liberado.
```

- `body_variables`: `[{ order: 1, type: "platformOrderId", example: "12345" }]`
- `buttons`: `[{ text: "Pagar agora", dynamic: { type: "paymentLink", order: 1 } }]` (boleto: `invoiceLink`, "Ver boleto")

Avaliação (D+10, `marketing`):

```
Oi, {{1}}! Ana, da Casa Verde.
Seu pedido chegou há alguns dias. Como está sendo usar?
Sua avaliação ajuda a próxima pessoa a escolher, e leva 1 minuto.
```

- `buttons`: `[{ text: "Avaliar", static: { url: "https://casaverde.com.br/conta/avaliacoes" } }]`

## 8. Navegação abandonada

Em geral **não use WhatsApp**: quem só olhou um produto não espera mensagem, e o bloqueio é alto. Se a estratégia insistir (produto de alto ticket, cliente com opt-in e histórico), só com pergunta, sem oferta, e nunca "vimos que você olhou":

```
Oi, {{1}}! Ana, da Casa Verde.
Ficou alguma dúvida sobre a linha Terra? Tamanho, tecido, prazo?
Me responde por aqui que eu ajudo.
```

- `body_variables`: `[{ order: 1, type: "customerFirstName", example: "Maria" }]`
- `buttons`: `[]`

## 9. Ângulo por segmento

A mesma campanha muda a primeira frase e a oferta por segmento (tetos em `../../shared/politica-de-oferta.md`):

| Segmento | Primeira linha | Oferta no WhatsApp |
|---|---|---|
| Campeão | "você vê antes de todo mundo" | acesso antecipado, brinde; nunca cupom |
| Fiel | "chegou o complemento do que você já tem" | frete grátis, reposição |
| Novo | "para a segunda compra" | cupom moderado com prazo dentro de 1,5 × C |
| Em risco (alto valor) | "faz um tempo, né?" com o que mudou | benefício médio, prazo de 7 dias |
| Hibernando | não usar WhatsApp (custo e bloqueio); só email | — |
| Lead | só com opt-in explícito de WhatsApp no cadastro | promessa da marca; cupom se a loja já usa |
