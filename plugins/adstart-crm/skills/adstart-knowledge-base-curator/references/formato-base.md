# Formato de uma boa base, bases mínimas e sincronização com campanhas

## Sumário

1. Anatomia de uma base que a IA responde bem
2. As bases mínimas de um e-commerce
3. Base de promoção: modelo sincronizado com a campanha
4. Como a nota de qualidade é lida (e o que a derruba)

## 1. Anatomia

A IA de atendimento usa a base como um atendente júnior usa uma ficha: lê, acha a regra, responde no tom da loja. Cada campo tem uma função; preencher todos é o que a nota de completude mede.

| Campo | O que é | Como escrever |
|---|---|---|
| `name` | O assunto, um por base | "Tema: recorte" (`Frete: prazos e frete grátis`, `Troca: prazo e condições`, `Cupom BF40: regras e validade`) |
| `purpose` | Quando a IA deve usar esta base | 1 a 2 frases: "Responder dúvidas sobre prazo de entrega, valor do frete e frete grátis antes e depois da compra." |
| `content` | A informação em si | Frases curtas, números e datas explícitos, sem siglas internas nem abreviações coladas. O que a loja promete e em que condição. |
| `mainRules` | O que a IA nunca faz e o que sempre faz | Lista: "Nunca prometer prazo menor que o do site. Sempre pedir o número do pedido antes de falar de atraso. Encaminhar para humano se o pedido passou 5 dias do prazo." |
| `stepByStep` | O roteiro da conversa | Numerado: 1. identificar o caso; 2. pedir dado; 3. responder com a regra; 4. próximo passo ou encaminhar. |
| `exceptions` | Onde a regra não vale | "Norte e Nordeste: +3 dias úteis. Marketplace: regras do marketplace. Produto em promoção: sem troca por arrependimento (só defeito)." |
| `expectedResponseExample` | Uma resposta pronta na voz da loja | Do tamanho que a IA deve responder (3 a 5 frases), com o tratamento e o tom do kit de marca; com número e próximo passo. |
| `keywords` | O que o cliente digita | Vírgulas, minúsculas, com gírias e erros comuns: "frete, quanto fica o frete, chega quando, prazo, demora, frete gratis, frete grátis" |

Regras que separam uma base boa de uma base de 5:

- **Uma regra por base.** Frete e troca em bases separadas; cupom A e cupom B em bases separadas. A IA mistura quando a base mistura.
- **Dado real ou nada.** Prazo, valor, código, condição vêm do site, do dossiê (seção 10), do brief ou do usuário. O que ninguém confirmou vira pergunta ao usuário, não texto com "aproximadamente".
- **Voz da loja.** O exemplo de resposta usa o tratamento ("você"/"tu"), o tom, a assinatura da IA e o jeito de pedir desculpa de `voz-<slug>.md` (formato em `../../../shared/brand-voice.md`; sem ele, a seção "Voz" de `adstart-brand-kit-<slug>.md`), não a voz da Adstart nem jargão de CRM. Estrutura da resposta em `../../../shared/copywriting.md`, seção "Atendimento com IA".
- **Termos do cliente, não da empresa.** "Rastreio" e "onde está meu pedido", não "tracking"; "cupom não funcionou", não "promotion rule".
- **Validade explícita** em tudo que vence (promoção, campanha, prazo sazonal), e o que responder depois de vencer.
- **Encaminhamento** sempre definido: quando a IA para e chama um humano (atraso acima de X, defeito, reclamação, pedido de cancelamento após envio).

## 2. Bases mínimas de um e-commerce

Se a loja não tem estas seis, elas vêm antes de qualquer refinamento. Para cada uma, a pergunta que o cliente faz, o que a base precisa conter e de onde tirar o dado.

| Base | Pergunta do cliente | Conteúdo mínimo | Fonte |
|---|---|---|---|
| **Frete e prazo** | "quanto é o frete?", "chega quando?", "tem frete grátis?" | prazo por região, valor ou como simular, frete grátis acima de X, prazo de postagem após pagamento, transportadoras | site (política de entrega), dossiê seção 10, `order_shipping_value` médio |
| **Troca e devolução** | "posso trocar?", "veio errado", "não gostei" | prazo de arrependimento (7 dias CDC) e de troca da loja, condições (etiqueta, uso), quem paga o frete, como iniciar, prazo de reembolso | site (política de trocas) |
| **Pagamento e parcelamento** | "parcela em quantas?", "aceita pix?", "boleto demora?" | formas aceitas, parcelas sem juros, desconto no Pix, prazo de compensação do boleto, pagamento recusado | site, `payment_method_name` e `installments` dos pedidos |
| **Rastreio e atraso** | "cadê meu pedido?", "código de rastreio", "atrasou" | onde achar o código, quando ele é gerado, o que fazer se atrasou (prazo de tolerância, abrir chamado), extravio | site, jornada de rastreio ativa (campanhas `orderStatusChanged`) |
| **Cupom e promoção vigente** | "o cupom não funciona", "tem desconto?", "vale com frete grátis?" | uma base por promoção ativa (seção 3) + uma base geral: onde aplicar o cupom, por que não funciona (mínimo, exclusão, vencido, não cumulativo), o que oferecer quando venceu | briefs, popups publicados, `adstart-offer-policy` |
| **Escolha do produto** (tamanho, medida, compatibilidade) | "qual tamanho?", "serve no meu modelo?", "é 110 ou 220?" | guia de escolha por categoria (medidas, compatibilidade, voltagem), o que observar nos produtos-herói, o que fazer se ficou errado (liga com troca) | site, dossiê seção 6 e 10 (objeção de tamanho) |

Depois delas, as mais pedidas: garantia e defeito, cancelamento e reembolso, horário e canais de atendimento, dados da empresa (CNPJ, endereço, loja física), programa de fidelidade/cashback (se existir), mensagens automáticas fora de horário (a IA não responder a auto-replies).

## 3. Base de promoção sincronizada com a campanha

Toda promoção que sai por email, WhatsApp, SMS, push ou popup precisa existir aqui **antes** de a campanha ser ativada, e ser atualizada no dia em que acaba. Preencha a partir do brief (`brief-<slug>-<campanha>.md`, seção Oferta):

```
name: Cupom <CÓDIGO>: regras e validade (<campanha>)
purpose: Responder dúvidas sobre o cupom <CÓDIGO> da campanha <nome> enquanto estiver válido, e orientar depois que vencer.
content:
  Cupom <CÓDIGO>: <N>% de desconto (ou R$ X) em <todo o site | categorias ...>.
  Válido de <dd/mm/aaaa> a <dd/mm/aaaa às hh:mm>, horário de Brasília.
  Pedido mínimo: <R$ X | nenhum>. Não vale para: <produtos/categorias excluídos | marketplace>.
  <Cumulativo | Não cumulativo> com frete grátis e outros cupons. Uso: <1 por cliente | ilimitado>.
  Onde aplicar: no campo "cupom" do carrinho, antes do pagamento.
  Quem recebeu: <segmento do brief: clientes que ..., visitantes do site pelo popup>.
mainRules:
  Nunca criar, estender ou aplicar o cupom manualmente; a IA não emite cupom.
  Nunca prometer que o desconto vale depois de <data>.
  Sempre perguntar o código digitado e o valor do carrinho antes de dizer por que não funcionou.
  Se o cliente recebeu o cupom por email e ele não funciona dentro da validade, encaminhar para humano com o número do pedido ou o email.
stepByStep:
  1. Confirmar o código e a data de hoje. 2. Checar mínimo e exclusões. 3. Explicar o motivo mais provável (vencido, mínimo, exclusão, já usado, não cumulativo). 4. Se válido e ainda assim falhou, encaminhar.
exceptions:
  <Produtos em liquidação não entram. Pedidos no marketplace seguem as regras do marketplace. Cupom de popup (<CÓDIGO2>) tem regras próprias: ver base ...>
  Após <data>: informar que encerrou, não aplicar, oferecer <condição vigente: frete grátis acima de X | parcelamento>.
expectedResponseExample:
  "<Tratamento da loja>! O cupom <CÓDIGO> dá <N>% em <escopo> até <data>, para compras a partir de R$ <mín>. É só digitar no campo de cupom do carrinho antes de pagar. Se não aplicou, me diz o valor do carrinho e o que tem nele que eu confiro o motivo. <Assinatura>"
keywords: cupom, <código em minúsculas>, desconto, cupom não funciona, cupom inválido, cupom vencido, promoção, <nome da campanha>
```

Quando a campanha for revisada (`adstart-campaign-review`) e aparecer dúvida recorrente sobre o cupom, volte aqui e acrescente o caso em `exceptions`. Quando acabar: `update_knowledge_base` acrescentando a linha "Encerrado em dd/mm; não aplicar" em `content` e `exceptions`, e troque o exemplo de resposta pelo pós-validade.

## 4. Como ler a nota de qualidade

`qualityHistory[0]` traz `score` (0 a 10), `dimensionScores` em cinco eixos e `issues`/`suggestions` em texto. Leitura prática, com os problemas mais comuns:

| Dimensão | Derruba a nota | Conserto |
|---|---|---|
| `clarity` | palavras coladas ("validade15dias"), siglas sem definição (CDP, D7, SKU), pontuação irregular | reescrever em frases curtas; definir ou tirar siglas |
| `consistency` | regra em `content` contradiz `exceptions`; datas diferentes em campos diferentes | uma fonte de verdade por número; reler os campos juntos |
| `completeness` | `fieldsMissing` não vazio; regra sem prazo, valor ou condição | preencher todos os campos; cada regra com número |
| `actionability` | diz o que é, não o que fazer; sem encaminhamento | `stepByStep` numerado + quando chamar humano |
| `examplesQuality` | exemplo genérico ou fora do tema da base | exemplo com a pergunta mais comum e a resposta completa na voz da loja |

Prioridade de trabalho: temas sem base > bases com nota < 6 nos temas mínimos > sugestões pendentes com `reason` de alta frequência > refino das demais.
