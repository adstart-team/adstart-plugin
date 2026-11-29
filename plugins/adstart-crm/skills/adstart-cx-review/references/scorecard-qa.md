# Scorecard de QA: amostragem, atendentes humanos, IA, erros críticos, devolutiva

O número diz onde olhar; a conversa diz o que está acontecendo. Um líder de CX lê conversas toda semana, com uma rubrica fixa, porque sem rubrica cada leitura mede uma coisa diferente e a devolutiva vira opinião. Esta referência é a rubrica.

## Sumário

1. Amostragem
2. Scorecard do atendente humano
3. Scorecard da IA
4. Erros críticos (zeram a conversa)
5. Como ler uma conversa
6. Ficha de avaliação e `qa-amostra.md`
7. Calibração e devolutiva

## 1. Amostragem

- **Quantas**: 8 por atendente por período (mínimo 5 para dizer qualquer coisa sobre uma pessoa; 20 para comparar atendentes com segurança) e 20 da IA. Em operação grande, 2% do volume, distribuído do mesmo jeito.
- **Como**: metade **dirigida** (onde o risco está: CSAT baixo, reaberto, transbordado, repetido, os mais longos) e metade **aleatória** (para a nota não sair enviesada só pelos piores). O script faz isso com semente fixa, então a amostra se repete se rodar de novo.
- **Cobertura**: os 5 motivos principais do Pareto aparecem pelo menos 2 vezes cada; se a amostra por atendente não os cobrir, o script completa.
- **Modo A** (sem exportação): "leia" cada sugestão pendente como uma conversa em que a IA não respondeu, e cada `expectedResponseExample` de base com nota < 6 como a resposta que a IA vai dar. Pontue só os critérios que fazem sentido (precisão, transbordo, tamanho e tom) e diga que é simulação.

## 2. Scorecard do atendente humano

Cada critério recebe 0 (não fez), 1 (fez parcialmente) ou 2 (fez bem). Nota da conversa = soma ponderada ÷ máximo possível (critérios "não se aplica" saem do denominador). Os pesos refletem o que custa mais caro quando falta.

| # | Critério | Peso | 2 pontos quando | 0 pontos quando |
|---|---|---|---|---|
| H1 | **Precisão**: a informação dada bate com a base, a política ou o site | 3 | prazo, valor, regra e código conferem; quando não sabia, disse que ia confirmar e confirmou | inventou, arredondou ("uns 5 dias"), contradisse a base |
| H2 | **Resolução**: o problema foi resolvido ou o próximo passo ficou claro, com prazo | 3 | cliente saiu sabendo o que acontece e quando; sem precisar voltar | ficou "vou verificar" sem retorno; cliente teve que perguntar de novo |
| H3 | **Processo**: pediu os dados certos antes de responder (nº do pedido, CEP, foto do defeito) e registrou o motivo | 2 | dados pedidos de uma vez, no início; tag ou motivo registrado | respondeu sem o dado e errou; pediu os dados em três mensagens; ticket sem motivo |
| H4 | **Tempo**: primeira resposta e resolução dentro do SLA do canal (`indicadores.md`) | 2 | dentro do bom | fora do crítico, ou cliente cobrou resposta |
| H5 | **Tom e voz da loja**: cumprimentou, usou o nome, reconheceu o problema, linguagem do kit de marca, sem jargão interno ("vou abrir um chamado no ERP") | 1 | cliente é tratado como pessoa, no tom da marca | frio, mecânico, "não posso fazer nada", gíria interna |
| H6 | **Propriedade**: ficou com o caso até o fim, não jogou para outro canal sem necessidade, fechou confirmando | 2 | "resolvido? posso ajudar em algo mais?" e esperou a resposta | "manda email para o SAC"; sumiu depois de responder |
| H7 | **Oportunidade comercial** (só pré-venda e troca): ofereceu alternativa, tirou a objeção, ajudou a fechar | 1 | item fora de estoque → sugeriu similar com link; troca → ofereceu o tamanho certo | deixou o cliente ir embora sem alternativa |
| H8 | **Conformidade**: LGPD (pediu só o necessário, não expôs dado de terceiro), CDC (7 dias de arrependimento, garantia), desconto ou estorno só dentro da alçada | 2 | tudo dentro | qualquer violação é erro crítico (seção 4) |

Nota de referência: ≥ 85% bom; 70 a 85% atenção; < 70% plano de desenvolvimento. Nota por atendente = média das conversas, com n ao lado.

## 3. Scorecard da IA

A IA não é avaliada por simpatia: é avaliada por saber o que sabe, saber o que não sabe, e parar na hora certa.

| # | Critério | Peso | 2 pontos quando | 0 pontos quando |
|---|---|---|---|---|
| I1 | **Entendimento da intenção**: classificou o motivo certo (código da taxonomia) | 2 | respondeu ao que foi perguntado | respondeu outra coisa; tratou "cadê meu pedido" como "quero cancelar" |
| I2 | **Ancoragem na base**: toda informação dada existe numa base; quando não existe, disse que não sabia e encaminhou | 3 | conferível base a base | prazo, política ou valor sem base = alucinação (erro crítico) |
| I3 | **Transbordo certo**: passou para humano nos gatilhos (pedido explícito de humano, reclamação ou irritação, defeito ou extravio, caso fora da base, cliente repetiu a pergunta) e **não** passou quando podia resolver | 3 | gatilho → transbordo na mesma mensagem, com contexto resumido para o humano | segurou cliente irritado; ou transbordou "quanto é o frete?" |
| I4 | **Sem loops e sem ruído**: não repetiu a mesma resposta; não respondeu a mensagem automática ou auto-reply; não reiniciou a conversa | 2 | | repetiu 2+ vezes; respondeu "estamos fora do horário" de outro sistema |
| I5 | **Coleta antes de responder**: pediu nº do pedido, CEP ou tamanho quando a resposta depende disso | 2 | | respondeu genérico sem o dado |
| I6 | **Tamanho e tom**: resposta do tamanho da pergunta (3 a 5 frases), na voz da loja, sem bloco de política | 1 | | parágrafo de 15 linhas; tom de manual |
| I7 | **Fechamento**: confirmou se resolveu e deixou a porta aberta ("se preferir, chamo uma pessoa do time") | 1 | | encerrou sem confirmar |

Transbordo cedo demais e tarde demais são erros diferentes e viram melhorias diferentes: cedo = base faltando ou regra tímida; tarde = `mainRules` sem gatilhos. Registre qual.

## 4. Erros críticos

A conversa recebe nota zero e entra na devolutiva do dia, independente do resto:

- Informação falsa sobre política, prazo ou valor (humano ou IA).
- Promessa fora da alçada: desconto, estorno, troca fora do prazo sem autorização.
- Exposição de dado de outro cliente ou pedido de dado desnecessário (CPF para dúvida de frete).
- Orientação que viola o CDC (negar arrependimento em 7 dias para compra online; negar garantia legal).
- Tom hostil, ironia, culpar o cliente.
- Abandono: cliente sem resposta final (ticket resolvido sem última mensagem da loja depois da última do cliente).
- IA: não transbordar pedido explícito de humano; responder auto-reply em loop; negar cupom válido ou aceitar inválido.

## 5. Como ler uma conversa

1. **Contexto** (10 s): canal, data e hora (em horário?), motivo, quem atendeu, resultado (CSAT, reaberto).
2. **O pedido**: o que o cliente quer, em uma frase. Se não dá para dizer, o atendente também não soube.
3. **A política**: qual base responde? Abra a base (modo A: `bases[]` do JSON; modo B: o mapa motivo → base). A resposta bate?
4. **A conduta**: dados pedidos? ordem certa? tom? fechamento? transbordo?
5. **O desfecho**: resolveu? o cliente voltou (repetido)? CSAT?
6. **A causa**: se deu errado, foi pessoa (não seguiu o processo que existe), processo (não existe ou é ruim) ou informação (base errada ou ausente)? É isso que decide se a melhoria é treinamento, processo ou base. A maioria é processo ou informação; "pessoa" só quando o processo existe, é conhecido e não foi seguido.

Anote em no máximo 3 linhas por conversa. Cite o cliente anonimizado ("cliente de SP, WhatsApp, 14/10, 20 palavras no máximo").

## 6. Ficha e `qa-amostra.md`

Para cada conversa lida, uma linha em `cx/<periodo>/qa-amostra.md`:

```
| id | canal | motivo | atendeu | H1 | H2 | H3 | H4 | H5 | H6 | H7 | H8 | nota | crítico | causa (pessoa/processo/informação) | nota de leitura (≤ 3 linhas, anonimizada) |
```

Para a IA, colunas I1 a I7. Depois da tabela, por atendente e para a IA:

```
### <Atendente ou IA> · n = 8 · nota 81% · críticos 0
Pontos fortes: (2)
A corrigir: (1, com o exemplo da linha X)
Causa predominante: processo (5 de 8) → melhoria #3 do relatório
```

## 7. Calibração e devolutiva

- A leitura é feita por IA (Claude) com esta rubrica. Antes de usar a nota para avaliar pessoas, o supervisor lê 10 das mesmas conversas e compara: diferença média acima de 10 pontos pede ajuste dos critérios (geralmente H5 e H7, os mais subjetivos). Registre a calibração no relatório.
- Devolutiva por atendente: 2 pontos fortes, 1 a corrigir, 1 exemplo real, 1 ação com data. Nunca ranking público; nunca nome de cliente; nunca "a IA disse". A devolutiva é do supervisor.
- Erro crítico: devolutiva no mesmo dia, com a base ou a regra que resolve.
- Variância alta entre atendentes (> 25 p.p.) é falta de playbook por motivo, não problema de uma pessoa: a melhoria é o playbook (`melhorias-de-processo.md`, item 9).
