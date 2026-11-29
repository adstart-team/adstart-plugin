# Exemplos de EmailEditorDocument

Documents completos e válidos para uma loja fictícia, a Casa Verde (plantas e vasos). Cores do kit fictício: primária `#0F766E`, fundo suave `#F0FDF9`, texto `#1F2937`, texto secundário `#6B7280`, linha `#E5E7EB`. Troque tudo pelo kit da loja real antes de usar.

| Arquivo | Arquétipo | O que mostra |
|---|---|---|
| `carrinho-abandonado.json` | Carrinho abandonado, E1 | SmartProducts `abandonedCart`, Button para a URL fixa do carrinho (`{{cartLink}}` derruba o backend), texto de objeções com link inline, rodapé completo |
| `promocao-cupom.json` | Promoção com cupom | Coupon com regras, Products com snapshots (ids `FEED_ID`/`SKU-*` são placeholders), CTA repetido no fim |
| `boas-vindas.json` | Boas-vindas, E1 | Hero, ColumnsContainer de 3 benefícios em faixa colorida, SmartProducts `topSelling` |
| `navegacao-abandonada.json` | Navegação abandonada, E1 | SmartProducts `recentlyViewed` + `similarToRecentlyViewed`, sem cupom, tom leve |

Todos trazem a anatomia de loja: barra de benefícios sob o logo, vitrine com parcelamento, rodapé com identificação e "por que você recebe".

Os três usam `{{first_name}}` com a frase pensada para o fallback "Oi". Como o MCP hoje não persiste `variables`, crie sem o campo e registre na `description` que a variável precisa ser configurada no editor, ou remova o nome das frases.

Valide qualquer document com `python3 scripts/validate_document.py <arquivo.json> --variables variables.json`.
