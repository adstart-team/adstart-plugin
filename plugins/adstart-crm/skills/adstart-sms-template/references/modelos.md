# Modelos de SMS por arquétipo

Um SMS por arquétipo, contado com o exemplo no lugar da variável (`{{1}}` → "Maria"), sem acento (ASCII) e com o opt-out "Sair: responda SAIR" (20 caracteres incluindo o espaço antes); sem o fluxo de SAIR, retire a frase e a contagem cai 20. Loja de exemplo "Casa Verde"; oferta, cupom, prazo e link são ilustrativos e **vêm do brief**. Contagens conferidas por script em 16 out 2026.

Convenção de nome do template: `<Loja> | SMS <arquétipo> | <etapa ou data>`.

## Sumário

1. Carrinho abandonado (última janela)
2. Boas-vindas
3. Promoção com cupom (última chamada)
4. Lançamento / coleção
5. Recompra
6. Reativação
7. Pós-compra (transacional)
8. Navegação abandonada (não recomendado)
9. Ângulo por segmento

## 1. Carrinho abandonado (última janela)

Posição: E3 (72 h), só se o carrinho segue aberto; email E1 e WhatsApp E2 já passaram. Sem cupom, a não ser que o brief o traga.

```
Casa Verde: {{1}}, seu carrinho fecha hoje. Frete gratis acima de R$199 ate 23h59: https://casaverde.com.br/carrinho Sair: responda SAIR
```

136 caracteres · ASCII · `bodyVariables: [{ order: 1, type: "customerFirstName", example: "Maria" }]`. Link: URL fixa do carrinho da loja (a variável `cartLink` não foi verificada em SMS). Sem o nome: "Casa Verde: seu carrinho fecha hoje..." (129).

## 2. Boas-vindas

Posição: só se a loja coleta celular com opt-in de SMS no cadastro e tem cupom de primeira compra; senão, não existe SMS de boas-vindas.

```
Casa Verde: bem-vinda! Seu cupom BEMVINDA10 vale 10% na 1a compra ate 20/10: https://casaverde.com.br Sair: responda SAIR
```

121 caracteres · ASCII · `bodyVariables: []`. Gênero: use a forma do kit de marca ou neutra ("boas-vindas!").

## 3. Promoção com cupom (última chamada)

Posição: dia final da promoção, para quem recebeu o email e não comprou (supressão: comprou desde a abertura).

```
Casa Verde: ultimas horas. 15% off com o cupom VERAO15 so ate hoje 23h59: https://casaverde.com.br/verao Sair: responda SAIR
```

124 caracteres · ASCII · `bodyVariables: []`.

## 4. Lançamento / coleção

Posição: só para Campeões e Fiéis com opt-in, no dia do acesso antecipado; o resto da base recebe email.

```
Casa Verde: chegou a linha Terra. Veja antes de todo mundo, ate domingo: https://casaverde.com.br/terra Sair: responda SAIR
```

123 caracteres · ASCII · `bodyVariables: []`.

## 5. Recompra

Posição: consumível de ciclo curto, no fim do ciclo (C do dossiê), para Fiéis; sem cupom (frete é a oferta).

```
Casa Verde: hora de repor seu cafe? Frete gratis acima de R$149 ate 25/10: https://casaverde.com.br/cafes Sair: responda SAIR
```

125 caracteres · ASCII · `bodyVariables: []`. O produto ("cafe") vem da audiência (quem comprou a categoria); não afirme compra que o template não sabe.

## 6. Reativação

Posição: toque único de última chamada para Em risco (depois do email); Hibernando não recebe SMS.

```
Casa Verde: faz tempo! Volte com 20% off usando VOLTEI20 ate 25/10: https://casaverde.com.br Sair: responda SAIR
```

112 caracteres · ASCII · `bodyVariables: []`.

## 7. Pós-compra (transacional)

Sem oferta, sem opt-out (é informativo e esperado). Se a plataforma já envia a notificação transacional, não duplique.

```
Casa Verde: seu pedido saiu para entrega. Acompanhe em Minha conta: https://casaverde.com.br/conta Duvidas: (11) 4000-0000
```

122 caracteres · ASCII · `bodyVariables: []`. Com `platformOrderId` e `orderTrackingLink` confirmados na conta: "Casa Verde: pedido {{1}} saiu para entrega. Rastreie: {{2}}" (conte com um link de exemplo real da loja; links de rastreio costumam ter 40 a 60 caracteres).

Pagamento pendente: "Casa Verde: seu pedido esta reservado ate amanha 23h59. Pague em Minha conta: https://casaverde.com.br/conta" (108).

## 8. Navegação abandonada (não recomendado)

Quem só olhou um produto não espera SMS; o custo e a reclamação não compensam. Se a estratégia insistir (alto ticket, opt-in, histórico de compra):

```
Casa Verde: o que voce viu continua por aqui, com frete gratis acima de R$199: https://casaverde.com.br/terra Sair: responda SAIR
```

129 caracteres · ASCII · `bodyVariables: []`. Nunca "vimos que você olhou".

## 9. Ângulo por segmento

| Segmento | SMS | Observação |
|---|---|---|
| Campeão | lançamento (acesso antecipado), transacional | nunca cupom |
| Fiel | recompra com frete, última chamada em data ★★★ | 1 por mês no máximo |
| Novo | última chamada do incentivo de 2ª compra | prazo dentro de 1,5 × C |
| Em risco | última chamada da reativação | 1 toque; depois só email |
| Hibernando | nenhum | custo sem retorno; sunset por email |
| Lead | boas-vindas só com opt-in de SMS | senão, nenhum |
