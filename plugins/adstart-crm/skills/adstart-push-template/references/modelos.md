# Modelos de push por arquétipo

Título (≤ 40), corpo (≤ 90) e URL por arquétipo, com as contagens conferidas por script em 16 out 2026. Loja de exemplo "Casa Verde"; oferta, cupom, prazo e links são ilustrativos e **vêm do brief**. Todos sem variável (`bodyVariables: []`), porque o nome raramente compensa os caracteres e não há fallback; para usar `{{1}}` (`customerFirstName`), reconte com "Maria" e garanta que a frase sobrevive vazia.

UTM padrão na `url`: `?utm_source=push&utm_medium=crm&utm_campaign=<slug-da-campanha>&utm_content=<etapa>` (do brief). Ícone e badge vêm do kit de marca e são os mesmos em todos os templates da loja.

Convenção de nome: `<Loja> | Push <arquétipo> | <etapa ou data>`.

## Sumário

1. Carrinho abandonado
2. Boas-vindas
3. Promoção com cupom
4. Lançamento / coleção
5. Recompra
6. Reativação
7. Pós-compra
8. Navegação abandonada
9. Ângulo por segmento

## 1. Carrinho abandonado

Posição: 1 a 2 h após o abandono (antes do email E1 ou junto), sem oferta; ou reforço do E3 com o incentivo do brief.

- Título: `Seu carrinho ainda está aqui` (28)
- Corpo: `Separamos tudo. Frete grátis acima de R$ 199, só até hoje 23h59.` (64)
- URL: `https://casaverde.com.br/carrinho?utm_source=push&utm_medium=crm&utm_campaign=carrinho&utm_content=push-1h` (URL fixa do carrinho; link dinâmico na `url` não verificado)

Sem prazo real, corte "só até hoje 23h59" e termine em "R$ 199." (45).

## 2. Boas-vindas

Posição: mesmo dia do email de boas-vindas, à tarde, para quem aceitou push no cadastro.

- Título: `Bem-vinda à Casa Verde` (22)
- Corpo: `Seu cupom BEMVINDA10 dá 10% na primeira compra até 20 out.` (58)
- URL: `https://casaverde.com.br/?utm_source=push&utm_medium=crm&utm_campaign=boas-vindas&utm_content=reforco-d0`

Sem cupom: corpo `Troca grátis em 30 dias e entrega em 2 dias para SP. Dá uma olhada.` (67), só com dados reais do kit.

## 3. Promoção com cupom

Posição: reforço do email de abertura (D0, tarde) e do email de última chamada (último dia, 18h).

- Título: `15% off até domingo` (19)
- Corpo: `Use o cupom VERAO15 em toda a loja. Vale até 19 out, 23h59.` (59)
- URL: `https://casaverde.com.br/verao?utm_source=push&utm_medium=crm&utm_campaign=semana-do-verao&utm_content=reforco-d0`

Última chamada: título `Últimas horas: 15% off` (22), corpo `O cupom VERAO15 vence hoje às 23h59. Frete grátis acima de R$ 199.` (66).

## 4. Lançamento / coleção

Posição: reforço do email de lançamento no mesmo dia; para Campeões, pode anteceder o email em 1 h (acesso antecipado).

- Título: `Chegou a linha Terra` (20)
- Corpo: `Nova coleção no ar. Veja antes de todo mundo.` (45)
- URL: `https://casaverde.com.br/terra?utm_source=push&utm_medium=crm&utm_campaign=lancamento-terra&utm_content=reforco-d0`

## 5. Recompra

Posição: reforço do email de reposição, no fim do ciclo (C), para Fiéis.

- Título: `Hora de repor o seu café?` (25)
- Corpo: `Frete grátis acima de R$ 149 até 25 out para quem já é cliente.` (63)
- URL: `https://casaverde.com.br/cafes?utm_source=push&utm_medium=crm&utm_campaign=recompra-cafe&utm_content=reforco-d0`

O produto vem da audiência (comprou a categoria); não afirme compra que o template não sabe.

## 6. Reativação

Posição: reforço do email de winback, mesmo dia; Hibernando raramente tem push ativo, então o alcance é pequeno e o custo zero.

- Título: `Faz tempo, né?` (14)
- Corpo: `Muita coisa mudou por aqui. 20% off com VOLTEI20 até 25 out.` (60)
- URL: `https://casaverde.com.br/novidades?utm_source=push&utm_medium=crm&utm_campaign=reativacao&utm_content=reforco-d0`

## 7. Pós-compra

Posição: informativo (enviado, entregue) se a plataforma não manda a notificação transacional; útil (como usar, avaliar) como reforço do email de pós-compra.

- Título: `Seu pedido saiu para entrega` (28)
- Corpo: `Acompanhe o rastreio em Minha conta. Dúvidas? Fale com a gente.` (63)
- URL: `https://casaverde.com.br/conta/pedidos?utm_source=push&utm_medium=crm&utm_campaign=pos-compra&utm_content=enviado`

Avaliação (D+10): título `Como está sendo usar?` (21), corpo `Sua avaliação ajuda a próxima pessoa a escolher. Leva 1 minuto.` (63), URL da página de avaliações.

## 8. Navegação abandonada

Posição: 2 a 4 h depois da visita, sem oferta, 1 vez por semana no máximo; é o canal mais adequado para este arquétipo (leve e silencioso).

- Título: `Ainda pensando nisso?` (21)
- Corpo: `O que você viu continua por aqui. Dá uma segunda olhada.` (56)
- URL: a página da coleção ou do produto visto (fixa, do brief), com UTM.

Nunca "vimos que você olhou".

## 9. Ângulo por segmento

| Segmento | Push | Oferta |
|---|---|---|
| Campeão | lançamento 1 h antes do email (acesso antecipado) | nunca cupom |
| Fiel | recompra, promoção em data ★★★ | frete, reposição |
| Novo | pós-compra útil; reforço do incentivo de 2ª compra | cupom moderado com prazo |
| Em risco | reforço da reativação | benefício médio, prazo de 7 dias |
| Hibernando | reforço da oferta única de winback (alcance baixo) | uma vez |
| Lead | boas-vindas, navegação abandonada | promessa da marca |
