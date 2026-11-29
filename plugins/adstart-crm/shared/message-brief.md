# Message brief

Uma campanha na Adstart é multicanal: um grafo de nós de email, WhatsApp, SMS, push, esperas e decisões. Para que todos os canais digam a mesma coisa, cada campanha nasce de **um único brief**, escrito pela camada "decidir" (estratégia e calendário) e lido por todas as skills de peça (`adstart-email-template`, `adstart-whatsapp-template`, `adstart-sms-template`, `adstart-push-template`, `adstart-onsite`) e pelo `adstart-journey-builder`, que monta o grafo. Arquivo: `brief-<slug>-<campanha>.md` na pasta de trabalho.

Regra de ouro: a peça muda de tom e de tamanho por canal, nunca de oferta, prazo ou promessa.

## Nomenclatura padrão na Adstart

Tudo que uma skill cria na plataforma segue o padrão `<Loja> | ... | ...`, para que a conta continue legível com dezenas de audiências e campanhas:

- **Audiência** (`adstart-audience-explorer` propõe, `adstart-audience-builder` cria): `<Loja> | <Segmento ou gatilho> | <recorte>`. Exemplos: `Casa Verde | Em risco | alto valor ≥ R$ 500`, `Casa Verde | Novo | 2ª compra 8-45d`, `Casa Verde | Supressão | sem opt-in email`.
- **Campanha** (`adstart-journey-builder`) e **template de peça** (email, WhatsApp, SMS, push, onsite): `<Loja> | <Objetivo> | <Variante ou data>`. Exemplos: `Casa Verde | Carrinho abandonado | 1h email, 24h WhatsApp`, `Casa Verde | Dia das Mães | A: 10%`, `Casa Verde | SMS última chamada | 30/11`.

O recorte, a variante ou a data carregam o que diferencia o objeto (janela, valor, etapa, canal), para que o nome continue verdadeiro depois. Nome técnico de template WhatsApp é a exceção (a Meta exige `snake_case`): `casaverde_carrinho_e2_2026_10`.

## Template

```markdown
# Brief: <Loja> | <Campanha> | <data ou gatilho>

## Objetivo
Uma frase com o resultado esperado e a métrica (ex.: "recuperar 5% dos clientes Em risco em 30 dias; métrica: pedidos atribuídos").

## Segmento e audiência
- Segmento do dossiê: <Campeão | Fiel | Novo | Em risco | Hibernando | Lead> (ou gatilho: carrinho, status de pedido, navegação)
- Audiência na Adstart: `<Loja> | <Segmento ou gatilho> | <recorte>` / <id> · tamanho estimado: <n> · tamanho real: <n> (<data>)
- Supressões: comprou nos últimos 7 dias; pedido com problema aberto; descadastrados; bounce; reclamação; <outras>

## Oferta (conforme shared/politica-de-oferta.md)
- O que: <frete grátis acima de R$ X | cupom CÓDIGO N% | brinde | acesso antecipado | nenhuma>
- Teto do segmento: <%> · teto aplicado: <%> · aprovado por: <nome | pendente>
- Prazo: <dd/mm a dd/mm> · regras: <mínimo, exclusões, não cumulativo>
- Preço de referência: menor preço dos 30 dias anteriores · congelado desde <dd/mm>
- Custo estimado da oferta: <audiência> × <conversão %, origem> × <custo por pedido R$> = R$ <c> (premissas ao lado; modelo completo em `skills/adstart-offer-policy/references/template-ofertas.md`)

## Mensagem central
- Promessa em uma frase (o que o cliente ganha): ...
- Motivo (por que agora): ...
- Prova (dado real: avaliações, best-seller, promessa da loja do dossiê seção 10): ...
- Objeção a responder (dossiê seção 10): ...
- Produtos-herói (dossiê seção 6, conferidos com estoque): <até 4, com ids do feed>
- CTA e destino: <texto do botão> → <URL>

## Mix de canal por etapa (decidido pela estratégia)
| Etapa | Quando | Canal | Condição | Peça |
|---|---|---|---|---|
| E1 | D0 9h | email | hasCustomerEmail | <id do template> |
| E2 | D1 | WhatsApp | não abriu E1 e isInBusinessHours | <id do template> |
| E3 | D3 | SMS | não comprou (isCustomerPlacedOrder = não) | <id> |
| onsite | D0 a D7 | popup | visitou a loja e está na audiência | <id> |

## Tom por canal (derivado de `voz-<slug>.md`, seção 9; a voz completa não se copia para cá)
- Email: <1 linha: o que a data ou o arquétipo pede nesta campanha, ex.: "gratidão, não liquidação">
- WhatsApp: <1 linha: pergunta ou botão; assinatura do guia>
- SMS: <1 linha: só o essencial; sem acento; opt-out se houver fluxo>
- Push: <1 linha: título no espírito do assunto do email do dia>
- Popup: <1 linha: título com número; recusa sem culpa>

## Rastreamento
- UTM: utm_source=<canal> · utm_medium=crm · utm_campaign=<slug-da-campanha> · utm_content=<etapa>
- Métrica de sucesso e data do review (`adstart-campaign-review`): <dd/mm>

## Pendências
- <o que ainda depende do usuário: cupom, link, aprovação de margem>
```

## Quem escreve o quê

| Seção | Quem preenche | Fonte |
|---|---|---|
| Objetivo, Segmento, Mix de canal | `adstart-crm-strategy` e `adstart-campaign-calendar` | dossiê (seções 4, 5, 9, 11) |
| Oferta | `adstart-offer-policy` | `shared/politica-de-oferta.md` + margem informada |
| Mensagem central, Tom por canal | a primeira skill de peça a rodar (em geral `adstart-email-template`), e as demais reaproveitam | `voz-<slug>.md` (voz) + `shared/copywriting.md` (método) + kit de marca + dossiê (6 e 10) |
| Audiência (id), Peça (ids) | `adstart-audience-builder` e as skills de peça, ao criar | MCP |
| Grafo | `adstart-journey-builder`, que lê a tabela de mix e cria os nós | MCP |

Se uma skill precisar de algo que o brief não tem, ela pergunta ao usuário e **escreve a resposta no brief**, para que a próxima skill não pergunte de novo.
