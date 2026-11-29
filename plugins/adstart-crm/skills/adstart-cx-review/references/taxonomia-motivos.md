# Taxonomia de motivos de contato de e-commerce

Um motivo de contato bem classificado responde três perguntas: por que o cliente veio, se ele precisava ter vindo, e de quem é o conserto. A árvore abaixo é a que o script (`scripts/analyze_tickets.py`) usa por palavra-chave quando a exportação não tem tag; quando tem, mapeie a tag do helpdesk para um código desta árvore e diga no relatório qual mapeamento usou. O dicionário de palavras é compatível com o de `../adstart-voice-of-customer/references/temas-e-objecoes.md`, para que a contagem de objeções e a de contatos falem a mesma língua.

## Sumário

1. Árvore de motivos (código, o que o cliente diz, evitável, dono, base, SLA)
2. Como classificar
3. Evitabilidade: o que significa e como vira melhoria
4. Contato repetido e ruído

## 1. Árvore

Colunas: **Evitável** diz se o contato poderia não existir e **como** (comunicação proativa, transacional, autosserviço, site/PDP, sincronização CRM-atendimento, frequência de CRM, origem = conserto na operação). **Base** é a base de conhecimento mínima que responde o motivo (nomes de `../adstart-knowledge-base-curator/references/formato-base.md`). **SLA** é o tempo de resolução de referência da skill (p50), não um dado da loja.

### Pré-venda (PV): o cliente ainda não comprou

| Código | Motivo | O que o cliente diz | Evitável | Dono | Base | SLA |
|---|---|---|---|---|---|---|
| PV1 | Disponibilidade e informação de produto | "tem na cor X?", "quando volta?", "é de algodão?", "serve para…?", "é original?" | parcial (site/PDP: atributos, "avise-me") | produto, site | Informação de produto | 1 h |
| PV2 | Escolha de tamanho, medida ou modelo | "qual tamanho eu peço?", "qual modelo serve?", "é 110 ou 220?" | sim (site/PDP: guia de escolha) | produto | Escolha do produto | 1 h |
| PV3 | Frete e prazo antes da compra | "quanto é o frete para…?", "chega quando?", "tem frete grátis?" | sim (site/PDP: calculadora visível; barra de frete) | site, CRM | Frete e prazo | 1 h |
| PV4 | Pagamento e parcelamento | "parcela em quantas?", "aceita Pix?", "boleto parcelado?" | sim (site/PDP) | site | Pagamento e parcelamento | 1 h |
| PV5 | Cupom e promoção | "tem cupom?", "o cupom não funciona", "vale com frete grátis?" | sim (sincronização CRM-atendimento: base de promoção + regras na peça) | CRM | Cupom e promoção vigente | 1 h |
| PV6 | Confiança e institucional | "é confiável?", "tem CNPJ?", "tem loja física?", "que horas atendem?" | parcial (site: institucional; base de horário) | site, CX | Institucional; Horário e canais | 1 h |
| PV7 | Pedido assistido | "quero comprar pelo WhatsApp", "monta meu pedido", "orçamento" | não (é venda; medir conversão) | atendimento | — | 1 h |

### Pedido e entrega (PE)

| Código | Motivo | O que o cliente diz | Evitável | Dono | Base | SLA |
|---|---|---|---|---|---|---|
| PE1 | Status do pedido dentro do prazo (WISMO) | "cadê meu pedido?", "já foi enviado?", "código de rastreio" | sim (comunicação proativa: jornada de status) | CRM, logística | Rastreio e atraso | 4 h |
| PE2 | Atraso (fora do prazo) | "passou do prazo", "ainda não chegou" | parcial (comunicação proativa de atraso; origem: SLA com transportadora) | logística | Rastreio e atraso | 24 h para posição; prazo de solução explícito |
| PE3 | Extravio, não recebido, consta entregue | "consta entregue e não recebi", "sumiu" | não no contato; origem (transportadora, comprovante de entrega) | logística | Rastreio e atraso (seção extravio) | 48 h para posição |
| PE4 | Alteração de pedido ou endereço | "errei o endereço", "quero trocar o item antes de enviar" | parcial (autosserviço até faturar) | operação, site | Alteração e cancelamento | 4 h |
| PE5 | Nota fiscal, comprovantes, segunda via | "cadê a nota?", "preciso do comprovante" | sim (transacional: email com NF) | operação | Nota fiscal | 24 h |
| PE6 | Pedido pago aguardando aprovação | "já paguei e está aguardando", "pagamento em análise" | sim (transacional e jornada de pagamento) | financeiro, CRM | Pagamento e parcelamento (seção análise) | 4 h |

### Troca, devolução e garantia (TD)

| Código | Motivo | O que o cliente diz | Evitável | Dono | Base | SLA |
|---|---|---|---|---|---|---|
| TD1 | Troca por escolha errada ou arrependimento | "não serviu", "pedi o modelo errado", "quero trocar" | parcial (autosserviço de troca; na origem: PV2 bem resolvido) | CX, site | Troca e devolução | 24 h para instruções |
| TD2 | Devolução e reembolso | "quero devolver", "cadê meu estorno?" | parcial (prazo de estorno explícito + aviso proativo quando cair) | financeiro, CX | Troca e devolução; Cancelamento e reembolso | 24 h para instruções; estorno no prazo da política |
| TD3 | Defeito, avaria ou produto errado | "veio quebrado", "veio errado", "faltou item" | não no contato; origem (qualidade, embalagem, separação) | operação, fornecedor | Garantia e defeito | 24 h para solução proposta |
| TD4 | Garantia e assistência | "parou de funcionar", "tem garantia?" | parcial (base com passos) | produto | Garantia e defeito | 48 h |

### Pagamento e financeiro (PF)

| Código | Motivo | O que o cliente diz | Evitável | Dono | Base | SLA |
|---|---|---|---|---|---|---|
| PF1 | Pagamento recusado, não consegue finalizar | "cartão não passa", "dá erro no pagamento" | parcial (checkout; jornada de pagamento pendente) | site, pagamentos | Pagamento e parcelamento | 1 h |
| PF2 | Cobrança indevida ou estorno pendente | "cobraram duas vezes", "o estorno não caiu" | não no contato; origem (gateway, conciliação) | financeiro | Cancelamento e reembolso | 48 h |
| PF3 | Pix ou boleto expirado, segunda via | "o boleto venceu", "gera outro Pix" | sim (transacional: link de pagamento no email/WhatsApp) | CRM | Pagamento e parcelamento | 1 h |

### Conta e dados (CD)

| Código | Motivo | O que o cliente diz | Evitável | Dono | Base | SLA |
|---|---|---|---|---|---|---|
| CD1 | Login, senha e cadastro | "não consigo entrar", "esqueci a senha" | sim (autosserviço) | site | Conta e cadastro | 4 h |
| CD2 | Dados pessoais e LGPD | "apaguem meus dados", "de onde tiraram meu número?" | não (obrigação legal com prazo) | CX, jurídico | Privacidade e LGPD | 15 dias (prazo legal de resposta ao titular); confirmação em 24 h |

### Marketing e comunicação (MC)

| Código | Motivo | O que o cliente diz | Evitável | Dono | Base | SLA |
|---|---|---|---|---|---|---|
| MC1 | Descadastro, reclamação de mensagem | "parem de me mandar", "me tira da lista" | sim (frequência de CRM; opt-out claro; `hasOpenTicket`) | CRM | Descadastro e preferências | 24 h, e execução imediata |
| MC2 | Mensagem automática, fora de horário, auto-reply | "estamos fora do horário…", respostas automáticas de outros sistemas | ruído: não é contato; a IA não deve responder | atendimento (configuração) | Mensagens automáticas (como identificar e ignorar) | — |
| MC3 | Fornecedor, parceria, spam | "proposta comercial", "quero ser influenciador" | ruído: sai da análise | — | — | — |

### Reclamação e ouvidoria (RO)

| Código | Motivo | O que o cliente diz | Evitável | Dono | Base | SLA |
|---|---|---|---|---|---|---|
| RO1 | Reclamação formal, Reclame Aqui, Procon | "vou no Procon", "absurdo", "nunca mais" | não no contato; origem (qualquer motivo acima mal resolvido) | líder de CX | Reclamações (quem assume, prazo, alçada) | 24 h, com dono nomeado |
| RO2 | Elogio e feedback | "amei", "parabéns" | não (é prova social: `adstart-voice-of-customer`) | — | — | — |

### Outros (OU)

Residual. Se "outros" passar de 15% ou liderar, o dicionário não cobre a loja: leia 30 itens e proponha o motivo que falta (presente e embalagem, atacado, assinatura, retirada em loja, cashback). Registre como extensão desta sessão e acrescente as palavras no `map.json` ou no relatório.

## 2. Como classificar

1. **Tag do helpdesk primeiro**, quando existe e é usada (aderência ≥ 80% dos tickets): mapeie cada tag para um código; tags vagas ("dúvida", "outros", "geral") não contam como classificação.
2. **Palavra-chave** (o script): assunto com peso 2, primeira mensagem com peso 1; vence o código com mais ocorrências; empate vai para o mais específico (o script lista os específicos antes). Uma amostra de 30 tickets classificados por palavra-chave deve ser conferida à mão; abaixo de 80% de acerto, ajuste o dicionário antes de usar o Pareto.
3. **Um motivo principal por ticket.** Se a conversa muda de motivo ("cadê meu pedido" → "quero cancelar"), vale o que abriu o contato; o segundo vira nota ("TD2 derivado de PE2"), que é um sinal de processo por si só: atraso que vira cancelamento.
4. **Pré-venda x pós-venda** vem do código (PV = pré; PE, TD, PF2, CD2, RO = pós; PF1, PF3, CD1 = pré). Pré-venda alto é site que não responde, e também oportunidade de venda; pós-venda alto é operação ou comunicação.

## 3. Evitabilidade

Um contato é **evitável** quando uma mudança de processo faria o cliente não precisar perguntar. O tipo de evitabilidade decide a melhoria:

| Tipo | Motivos | Melhoria típica | Skill ou dono |
|---|---|---|---|
| Comunicação proativa | PE1, PE2 | jornada de status de pedido e de atraso (pago, enviado, saiu para entrega, atrasou: o que fazemos) | `adstart-journey-builder` (trigger `orderStatusChanged`) + logística |
| Transacional | PE5, PE6, PF3 | email ou WhatsApp com NF, link de pagamento, segunda via | `adstart-journey-builder`, operação |
| Autosserviço | TD1, TD2, PE4, CD1 | portal ou formulário de troca, alteração de endereço até faturar, recuperação de senha | site, CX |
| Site e PDP | PV1, PV2, PV3, PV4, PV6 | guia de medidas, calculadora de frete visível, parcelamento no PDP, institucional | produto, site; `adstart-onsite` para barra de frete |
| Sincronização CRM-atendimento | PV5 | base de promoção antes do disparo; regras do cupom na peça; teste do cupom no checklist | `adstart-knowledge-base-curator`, `adstart-journey-builder` |
| Frequência de CRM | MC1 | orçamento de toques, opt-out claro, `hasOpenTicket` nas campanhas | `adstart-crm-strategy`, `adstart-journey-builder` |
| Origem (operação) | PE3, TD3, PF2, RO1 | não some com comunicação: conserto na transportadora, qualidade, conciliação; o atendimento só reduz o dano | logística, fornecedor, financeiro |

Contatos "parcialmente evitáveis" contam pela metade na estimativa de impacto (premissa declarada).

## 4. Contato repetido e ruído

- **Repetido**: mesmo cliente (pseudônimo), mesmo código, novo ticket em até 7 dias. É o cliente que teve que voltar: falha de resolução, não de volume. Acima de 10% é crítico (`indicadores.md`).
- **Reaberto**: o próprio ticket volta a abrir. Entra no FCR.
- **Ruído** (MC2, MC3): sai do denominador de todos os indicadores, mas é reportado, porque auto-reply que a IA responde é falha da IA (a plataforma chega a registrar isso como sugestão pendente).
