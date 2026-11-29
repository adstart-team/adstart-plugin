# Mecânicas de oferta e regras de cupom

As formas de oferta, da mais barata à mais cara, estão em `../../../shared/politica-de-oferta.md`. Aqui está o detalhe operacional de cada uma: como nomear, por quanto tempo, com que mínimo, para quem, e o que precisa estar escrito na peça. A plataforma de e-commerce cria o cupom; a Adstart só o comunica, então tudo aqui é decisão, não execução.

## Cupons

**Nomenclatura**: `<USO><VALOR>-<MMMAA>`, em maiúsculas, sem espaço, até 15 caracteres, legível em SMS. `USO` diz o segmento ou o gatilho; `VALOR` o percentual ou o R$; `MMMAA` o mês de validade, que impede reuso em outro mês e facilita a atribuição.

| Uso | Exemplo | Segmento |
|---|---|---|
| 1ª compra (Lead) | `BEMVINDO10-NOV26` | Lead |
| 2ª compra (Novo) | `VOLTA10-NOV26` | Novo, E3/E4 da jornada |
| Reativação (Em risco) | `SAUDADE15-NOV26` | Em risco, E3 |
| Sunset (Hibernando) | `ULTIMA20-NOV26` ou `VALE30-NOV26` | Hibernando, uma vez |
| Data ★★★ | `BLACK15-NOV26`, `MAES10-MAI27` | por segmento, com teto |
| Frete | `FRETEGRATIS-NOV26` | Novo, Em risco |

Um código por campanha e por segmento quando os tetos diferem (`BLACK15-NOV26` para Em risco e `BLACK5-NOV26` para Fiel); sem isso o review não sabe quem usou o quê.

**Validade**: jornadas, 7 dias a partir do envio (a plataforma precisa aceitar validade relativa; se só aceitar data fixa, 15 dias e registrar); campanhas de data, a janela da campanha e nada mais; sunset, 7 dias. Cupom sem prazo não existe nesta política.

**Mínimo de pedido**: ≥ ticket médio do segmento (dossiê §4) para percentual; ≥ 2 × valor para vale em R$; frete grátis tem o próprio limiar. O mínimo é o que faz o cupom subir o ticket em vez de só cortar margem.

**Exclusões padrão**: lançamentos dos últimos 30 dias; combos e kits que já têm desconto automático (dossiê §10: "o desconto aparece no carrinho"); itens em saldão; atacado (CNPJ); cartão-presente. Acrescente as da loja.

**Não cumulativo**: com outro cupom, com Pix (quando a loja dá desconto no Pix, §10), com cashback e com frete grátis promocional (frete grátis por limiar permanente do site pode coexistir, porque já é regra da loja). A peça escreve "não cumulativo com outras promoções" em texto, não só no rodapé.

**Preço de referência**: desconto anunciado sobre o menor preço dos 30 dias anteriores (`calendario-varejo-br.md`, regras legais). A política registra a data a partir da qual o preço dos heróis não pode subir antes de cada ★★★.

**Cupons já em circulação**: liste os que o usuário informou (código, valor, canal, validade). Um cupom público de 10% sem prazo torna inútil qualquer cupom de CRM de 10%; a política recomenda encerrá-lo ou subir o mínimo.

## Frete grátis

Limiar recomendado = **ticket médio × 1,2** (regra do plugin), arredondado para um valor redondo acima (R$ 160 → R$ 199). Compare com a promessa do site (dossiê §10) e com o frete médio (§3):

- Site sem frete grátis: proponha o limiar como regra permanente, com custo estimado = frete médio × % de pedidos que passam a cruzar o limiar (premissa: 20% dos pedidos entre 1,0 e 1,2 × T sobem; registrar como premissa).
- Site com limiar abaixo de 1,0 × T: avise que o frete grátis não está puxando ticket e proponha subir; a mudança é da loja, não do CRM.
- Site com limiar por região ("a partir de [valor]" sem valor, como na seção 10 do dossiê de exemplo): a peça não pode prometer valor; a política marca como pendência.

Frete grátis promocional (por tempo, sem limiar) só para Novo (E3 da 2ª compra), Em risco (E2 da reativação) e Dia do Frete Grátis (28/04); nunca para Campeão e Fiel, que já cruzam o limiar.

## Brinde

Custo fixo, percepção alta. Regras: mínimo de pedido ≥ ticket médio do segmento; brinde com relação com o que o cliente compra (afinidade da seção 6: o item barato do par de maior lift é o brinde natural); estoque do brinde conferido na seção 8; "surpresa" para Campeão (não anunciado; chega no pedido) e "anunciado" para Em risco e alto valor (é o gatilho). Nunca brinde + cupom na mesma peça.

## Cashback

Desconto que só custa se o cliente voltar. Para Fiel (3 a 5%, premissa do plugin) e para o esquenta de Black Friday ("cashback antecipado"). Prazo de uso de 30 a 60 dias; não cumulativo com cupom; precisa de carteira na plataforma (pergunte se existe; sem carteira, não entra).

## Vale-compra em R$

Melhor que percentual em ticket baixo e para Hibernando de alto valor (o valor absoluto fala mais que "20%"). Mínimo de pedido ≥ 2 × vale; validade 7 dias; um por cliente; nomenclatura `VALE<R$>-<MMMAA>`.

## Parcelamento e Pix

Não custam ao CRM: a loja já oferece (dossiê §10: "6x sem juros, parcela mínima R$ 29,90", "3% no Pix"). A política lista o que a loja oferece e manda as peças destacarem antes de qualquer desconto, sobretudo em ticket alto e em maio (restituição do IR) e novembro/dezembro (13º).

## Acesso antecipado

Custo zero, valor de status. Campeões e Fiéis recebem a oferta da data ★★★ em T-7 (3 dias antes da base). Regra inegociável: a oferta do VIP nunca é menor que a da base no dia D. Estoque dos heróis reservado para o período (seção 8); sem reserva, o acesso antecipado vira frustração.

## Saldão de estoque parado

Para os SKUs parados da seção 8, em janeiro, julho e pós-Natal. O desconto pode passar do teto do segmento porque o custo real é o caixa parado; ainda assim: preço de referência honesto, "até acabar o estoque", exclusão dos heróis, e Hibernando como audiência principal (é a única oferta forte que eles recebem). Registre o valor desovado em R$ (saldo × preço de feed, §8) como métrica, não a margem.

## Regras legais que a peça precisa cumprir

Preço de referência de 30 dias; direito de arrependimento de 7 dias (CDC art. 49); validade, mínimo, exclusões e "não cumulativo" escritos na peça; opt-in para email e WhatsApp e descadastro fácil. Uma política que ignora isso vira reclamação no Procon e complaint na base.
