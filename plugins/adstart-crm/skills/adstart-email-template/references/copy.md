# Texto do email

O método de copy é comum a todos os canais e mora em `../../../shared/copywriting.md`: a estrutura promessa → motivo → prova → ação, as aberturas por arquétipo, a hierarquia de prova, a urgência honesta, a personalização, os formatos em português do Brasil, o teste "serve para qualquer loja?" e a lista do que nunca escrever. A voz da loja mora em `voz-<slug>.md` (formato em `../../../shared/brand-voice.md`): tratamento, assinatura, vocabulário, emoji, exclamação, frases certas e erradas. Leia os dois antes deste arquivo; aqui fica só o que é **específico do email**: onde cada elemento da estrutura cai no template, os limites de cada campo e as regras do builder.

## Sumário

1. Onde a estrutura cai no email
2. Assunto
3. Preheader
4. Título (h1)
5. Corpo
6. CTA
7. Texto de apoio e rodapé
8. Variáveis no builder
9. Pré-voo de texto

## 1. Onde a estrutura cai no email

| Elemento (`copywriting.md`, seção 1) | No email |
|---|---|
| Promessa | assunto e `Heading` h1 |
| Motivo | preheader e primeiro `Text` |
| Prova | um bloco só (`Text` com nota e contagem, depoimento, "mais vendido" com `SmartProducts topSelling`), depois da vitrine |
| Ação | um `Button` na primeira dobra, repetido no máximo uma vez no fim de emails longos |
| Texto de apoio | `Text` pequeno depois do botão: frete, troca, parcelamento, prazo do cupom, atendimento |

O email é o único canal com espaço para os quatro elementos por extenso; mesmo assim a pessoa escaneia título, negritos e botão, e lê o corpo só depois de decidir.

## 2. Assunto

- Até 45 caracteres: o celular corta aí. Fórmulas por arquétipo em `copywriting.md`, seção 2, e em `objectives.md`.
- Um gancho só. Sem caixa alta, "!!!", "GRÁTIS", "URGENTE", cifrão repetido ou emoji em sequência: pesam no filtro. Emoji único só se `voz-<slug>.md` permite, e nunca no assunto.
- `{{first_name}}` no assunto funciona em lembrete e reativação; em promoção soa forçado.

## 3. Preheader

- 40 a 90 caracteres. Traz a segunda informação (código, prazo, objeção removida). Nunca repete o assunto, nunca "Visualize no navegador", nunca vazio: o cliente de email mostra o começo do corpo no lugar, em geral "Olá, {{first_name}}".

## 4. Título (h1)

- A promessa em até 8 palavras; quem lê só o título entende a oferta.
- Caixa de frase, sem ponto final, sem "Olá!" como título.
- Promoção: número + escopo ("15% off em toda a loja"). Carrinho: estado + convite ("Seu carrinho ainda está aqui"). Lançamento: nome ("Chegou a linha Terra").

## 5. Corpo

- 1 a 3 parágrafos curtos antes do CTA. Cada parágrafo, uma ideia. Frases de até 20 palavras (ou o limite do guia de voz, se menor).
- Ordem: por que estou recebendo isso → o que ganho → o que fazer.
- Voz ativa, "você" (ou o tratamento do guia), presente. "Separamos tudo" > "Os itens foram separados".
- Números, não adjetivos: "Entrega em 2 dias para SP" > "Entrega rápida".
- A mensagem principal fica em `Heading` e `Text`, nunca só dentro de um banner: com imagens bloqueadas o email precisa continuar dizendo o que promete.
- Assinatura do guia de voz no fim do corpo, antes do rodapé, quando o guia a prevê para email.

## 6. CTA

- Verbo no infinitivo + objeto, 2 a 4 palavras: "Finalizar compra", "Ver a coleção", "Usar meu cupom", "Rastrear pedido".
- O texto do botão diz o que acontece ao clicar, não o que a pessoa sente ("Quero!" não).
- Um botão por email, na cor primária do kit. Em newsletter, os outros destinos são texto ou `Menu`.
- Botão e assunto apontam para a mesma ação.

## 7. Texto de apoio e rodapé

- Depois do botão, `Text` pequeno com o que tira a última dúvida, só com o que a loja oferece (kit de marca e voz do cliente): frete, troca, parcelamento, prazo e regras do cupom, canal de atendimento. Loja sem política de troca não tem a linha de troca.
- Rodapé: razão social, CNPJ e endereço quando existem; a linha "Você recebe este email porque comprou ou se cadastrou na <Loja>." O descadastro o backend adiciona; não escreva outro.

## 8. Variáveis no builder

- `{{first_name}}` no máximo uma vez no corpo e opcionalmente no assunto, e só se o usuário for configurar a variável no editor: o MCP não persiste `variables` (ver `mcp-workflow.md`, seção 4). Na dúvida, escreva sem o nome.
- Declare `fallback` com texto que caiba no mesmo lugar da frase: "{{first_name}}, separamos tudo" com fallback "Oi" vira "Oi, separamos tudo". Teste mentalmente a frase com o fallback antes de fechar.
- Campos da CDP só quando o usuário confirmar que o campo existe e está preenchido.
- Produtos vêm de `Products`/`SmartProducts`, não do texto: não escreva "o tênis azul que você deixou" se o template não sabe qual é.

## 9. Pré-voo de texto

Além do validador (`scripts/validate_document.py`), confira à mão:

- Assunto ≤ 45, preheader 40 a 90, h1 ≤ 8 palavras, um botão.
- Promessa, oferta, prazo, destino, tratamento, assinatura e vocabulário iguais ao brief e às outras peças da campanha (`copywriting.md`, seção 10).
- Tratamento, emoji, exclamação e palavras conforme `voz-<slug>.md`; nenhuma palavra da lista "nunca escrever" de `copywriting.md`.
- Prova só com dado real; urgência só com data.
- O teste "serve para qualquer loja?" no assunto e no h1.

## Personalização com dados da CDP

Quando `cdp-<slug>.md` existe (de `adstart-cdp-model`) e o campo tem preenchimento razoável, o email fala da entidade, não do genérico: "a numeração da {{crianca.nome}}" em vez de "o tamanho do seu filho", "a ração do {{pet.nome}}" em vez de "a ração do seu pet", "seu treino de {{perfil_fitness.esporte_favorito}}". Variável de tipo `cdp` com `metadata.fieldApiName` (shape em `mcp-workflow.md`), **sempre com `fallback` que caiba na frase** ("da sua pequena", "do seu pet", "seu treino") porque parte da base não respondeu. Pelo MCP as `variables` não persistem: registre na `description` quais variáveis configurar no editor. Não use o dado para "mostrar que sabe" (ver `shared/cdp-modelo-de-dados.md`, seção 6): use para acertar o produto, o tamanho e o momento.

