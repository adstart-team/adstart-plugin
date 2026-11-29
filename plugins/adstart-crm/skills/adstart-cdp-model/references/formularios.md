# Formulários da CDP: modelos por momento

Um formulário da Adstart cria ou atualiza registros de um objeto a partir das respostas e é enviado por email, WhatsApp, link ou popup. A criação e o envio são na interface (o MCP não expõe); esta referência dá a especificação que a loja copia: perguntas na ordem, tipo de resposta, campo de destino, convite, consentimento e medição. Regras de ouro em `shared/cdp-modelo-de-dados.md`, seção 5.

## Modelo de especificação (um por formulário)

```markdown
### Formulário: <nome> · objeto `<objectApiName>` · momento: <pós-compra | boas-vindas | WhatsApp | quiz | popup>
Enviado por: <jornada ou campanha, nó e dia> · Incentivo: <cupom X / frete / nenhum> · Tempo de resposta: <1 min>
Convite (assunto / primeira linha, na voz da loja): "..."
Motivo que o cliente lê: "..." (o que ele ganha ao responder)
| # | Pergunta (como aparece) | Tipo de resposta | Campo de destino | Obrigatória |
|---|---|---|---|---|
| 1 | ... | escolha única (opções) | `campo` | sim |
Consentimento: "<texto>" (checkbox obrigatório quando o dado é de terceiro ou de criança)
Depois de responder: "<texto de agradecimento>" + <o que acontece: cupom, página, nada>
Meta: <% de resposta> · Mede: adstart-campaign-review (respostas ÷ envios; preenchimento do campo na CDP)
```

## 1. Pós-compra: "quem vai usar" (entidade, padrão B)

Momento: D+1 do pedido ou na jornada de status "entregue". Três perguntas, sem incentivo (o motivo já é o incentivo), com relacionamento automático ao cliente que respondeu.

Moda infantil (`crianca`):

| # | Pergunta | Tipo | Campo | Obrig. |
|---|---|---|---|---|
| 1 | "Como se chama quem vai usar a roupa?" | texto curto | `nome` | sim |
| 2 | "Mês e ano em que nasceu" | mês/ano | `nascimento_mes_ano` | sim |
| 3 | "Qual numeração veste hoje?" | escolha única (grade) | `numeracao_atual` | sim |
| 4 | "Você é..." | escolha única (mãe, pai, avó/avô, tio/tia, padrinho/madrinha, outro) | `grau_de_parentesco` (no relacionamento `responsavel`) | não |

Convite: "A gente avisa quando a numeração da <nome> mudar". Motivo: "Assim você não compra tamanho errado nem perde a troca de fase". Consentimento (obrigatório): "Sou responsável por esta criança e autorizo a <Loja> a guardar estes dados para avisar sobre tamanhos e novidades. Posso pedir a exclusão quando quiser." Agradecimento: "Combinado. Quando a <nome> estiver perto de mudar de numeração, a gente avisa primeiro."

Pet (`pet`): nome; "cão ou gato?"; porte (mini, pequeno, médio, grande, gigante); "qual ração e qual saco?" (escolha do produto do pedido, pré-marcado). Convite: "Quer que a gente avise antes de a ração do <nome> acabar?". Sem consentimento de terceiro (é dado do animal), mas com a linha de transparência.

Auto (`veiculo`): tipo; marca e modelo (lista); ano. Convite: "Só mostramos o que serve no seu carro".

## 2. Boas-vindas: uma pergunta de perfil (padrão A)

Momento: email 2 da jornada de boas-vindas, ou popup com o campo junto do email. Uma pergunta, escolha única, resposta em um clique quando o canal permitir (botões no WhatsApp; links por opção no email, cada link gravando a resposta).

| Vertical | Pergunta | Campo |
|---|---|---|
| Moda fitness | "Qual é o seu esporte principal?" | `esporte_favorito` |
| Beleza | "Sua pele é oleosa, mista, seca ou normal?" | `tipo_de_pele` |
| Moda | "Qual tamanho você usa em blusa?" | `tamanho_superior` |
| Suplementos | "Seu objetivo é hipertrofia, emagrecimento, performance ou saúde?" | `objetivo` |
| Vinhos | "Você prefere tinto, branco, espumante ou rosé?" | `preferencia` |

Convite: "Responde em um clique e a gente só te mostra o que faz sentido". Sem consentimento extra (dado da própria pessoa, finalidade dita na frase).

## 3. WhatsApp: uma pergunta por mensagem

Momento: atendimento com IA (quando o cliente pergunta algo que a resposta depende do dado) ou mensagem de campanha com botões de resposta rápida. A IA registra a resposta no campo (`adstart-knowledge-base-curator` escreve a base "o que perguntar e onde gravar").

Exemplo (pet): "Pra te indicar o saco certo: o <nome> é de porte pequeno, médio ou grande?" → botões → `porte`. Exemplo (moda): "Qual tamanho você usa? Assim eu já confiro o estoque" → `tamanho_superior`.

## 4. Quiz com incentivo: perfil completo

Momento: campanha pontual para a base ativa ou onsite para visitante que já viu 2 produtos. Cinco perguntas no máximo, incentivo claro no fim (cupom de reposição, amostra, frete), resultado que vale por si ("sua rotina ideal", "seu kit de treino").

Beleza: tipo de pele; preocupação principal; tipo de cabelo; rotina (mínima, básica, completa); "quer receber dicas por WhatsApp?" (opt-in de canal, grava `whatsapp_optin` com origem `customer`). Resultado: a rotina montada com 3 produtos e o cupom.

Moda fitness: esporte; treinos por semana; objetivo; tamanho de top; tamanho de calça. Resultado: "seu look de treino" com os produtos no tamanho.

## 5. Popup onsite com um campo da vertical

`adstart-onsite` monta o popup de captura com o campo mais barato da vertical ao lado do email: porte (pet), tamanho (moda), tipo de pele (beleza), esporte (fitness). Um campo só; o resto fica para o formulário. O popup grava no objeto do nicho (quando a interface permitir mapear) ou o email leva ao formulário de 1 pergunta.

## Textos de consentimento e transparência

- Dado da própria pessoa, finalidade na frase: não precisa de checkbox além do de marketing já existente; a frase diz o uso ("para mostrar só o que serve no seu tamanho").
- Dado de terceiro adulto (presenteado): "Vou usar só para lembrar você das datas; a pessoa não recebe mensagens nossas."
- Dado de criança: checkbox obrigatório do responsável (modelo acima), mês e ano por padrão, nunca contato da criança.
- Campo sensível (não proposto pelo plugin): se o usuário insistir, consentimento destacado e específico, finalidade única, e a base legal que ele escreveu registrada em `cdp-<slug>.md`.

## Medição (`adstart-campaign-review`)

Por formulário: envios, aberturas, respostas, taxa de resposta, tempo até responder; por campo: preenchimento na CDP antes e depois (`references/inventario.md`), e a receita das audiências que o campo criou contra as de RFM equivalentes. Meta não atingida em 60 dias: trocar o momento ou o incentivo, não acrescentar perguntas.
