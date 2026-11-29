# Aprovação da Meta e boas práticas de WhatsApp no CRM brasileiro

Duas peneiras decidem se um template de WhatsApp funciona: a Meta, que aprova ou rejeita o texto antes do primeiro envio, e o cliente, que lê, ignora ou bloqueia. Esta referência cobre as duas. Nada daqui é verificável pelo MCP (a rejeição chega só como `templateStatus: rejected`, sem motivo), então o pré-voo é humano.

## Sumário

1. O que a Meta rejeita
2. Categoria certa
3. Exemplos que a Meta avalia
4. O que o cliente brasileiro bloqueia
5. Pressão de contato e horário
6. Checklist de pré-voo

## 1. O que a Meta rejeita

Regras de formatação e conteúdo que levam a `rejected` (práticas publicadas pela Meta para templates; a Adstart não as valida antes de enviar):

- **Placeholder no início ou no fim do body**. "{{1}}, seu carrinho está aqui" e "Finalize aqui: {{2}}" são os dois erros mais comuns; o exemplo do catálogo termina em `{{2}}` e por isso esta skill prefere o botão dinâmico ao link no texto.
- **Placeholders consecutivos** (`{{1}} {{2}}`, `{{1}}{{2}}`) ou sem texto suficiente em volta (template "só variável").
- **Numeração fora de ordem** (`{{1}}`, `{{3}}`) ou repetida.
- **Caixa alta em excesso, "!!!", "$$$", sequência de emoji**: tratado como spam. Código de cupom em maiúsculas (`VERAO15`) é aceito, é um código; "GRÁTIS", "ÚLTIMA CHANCE" não.
- **Conteúdo proibido**: produtos restritos (bebida alcoólica, tabaco, suplementos com promessa de saúde, armas, jogos de azar), pedido de dado sensível, link encurtado de terceiros (bit.ly) no body ou botão (a Meta não vê o destino).
- **Texto vago ou genérico** ("Olá, temos novidades. Clique aqui."): a Meta pede que o template deixe claro quem envia e por quê.
- **Erros de gramática e ortografia**: revisores humanos rejeitam texto que parece gerado às pressas.
- **Nome técnico** com maiúscula, espaço ou hífen: só `a-z`, `0-9` e `_`.
- **Categoria incompatível** com o texto (ver seção 2).

Regras de tamanho (Meta): body até 1.024 caracteres, texto de botão até 25, até 2 botões de URL; esta skill usa bem menos (até ~400 caracteres, 1 botão) porque é o que o cliente lê.

## 2. Categoria certa

| Categoria | Serve para | Nunca para |
|---|---|---|
| `marketing` | qualquer mensagem com oferta, cupom, lembrete comercial, lançamento, boas-vindas, reativação, carrinho | — (é o padrão de CRM) |
| `utility` | atualização de um pedido ou conta que o cliente já tem: pagamento confirmado, pedido enviado, rastreio, boleto a vencer, troca aprovada | qualquer frase promocional, cross-sell, cupom; a Meta recategoriza para marketing (muda o preço) ou rejeita |
| `authentication` | código de verificação | CRM, sempre |

Por que `marketing` é o padrão: quase tudo que o CRM manda tem um incentivo ou um convite para comprar, e uma `utility` com "aproveite 10% na próxima" vira rejeição. A diferença de custo entre as categorias não compensa o risco; use `utility` só no pós-compra puramente informativo, que no plugin é a peça transacional (pedido enviado, rastreio), em geral da plataforma e não desta skill.

## 3. Exemplos que a Meta avalia

Os `example` de `body_variables` entram na revisão. Use valores realistas e do mesmo tipo que o campo: nome próprio (`Maria`), URL completa da loja com `https://` (`https://casaverde.com.br/carrinho`), id numérico de pedido (`12345`), categoria real da CDP (`Vestidos`). "teste", "xxx", "link" ou URL de outro domínio fazem o revisor rejeitar.

## 4. O que o cliente brasileiro bloqueia

O bloqueio é pior que a rejeição: derruba a nota de qualidade do número, e a Meta reduz o limite diário de conversas da loja inteira. Padrões que o CRM brasileiro aprendeu:

- **Opt-in de verdade.** Só receba WhatsApp quem aceitou (checkbox no checkout ou cadastro, pedido pelo WhatsApp). A audiência da campanha deve carregar essa condição; sem dado de consentimento, o WhatsApp fica para carrinho e pós-compra, que o cliente entende como continuação de algo que ele começou.
- **Nome da loja na primeira linha, e de preferência uma pessoa.** "Oi, aqui é a Ana, da Casa Verde" é lido; "Olá! Temos uma oferta especial para você" é bloqueado.
- **Uma mensagem por jornada.** Um WhatsApp por campanha, no máximo (carrinho E2, última chamada da promoção). Dois WhatsApps na mesma semana para a mesma pessoa é o limiar de bloqueio observado em lojas brasileiras.
- **Nunca promoção genérica para a base inteira.** O custo por conversa e o risco de bloqueio só se pagam em alta intenção (carrinho, Em risco de alto valor, Campeões com lançamento) ou em datas ★★★ do calendário.
- **Pergunta curta ou um botão.** Uma pergunta ("Quer que eu separe no seu tamanho?") abre conversa e, se a loja tem atendimento, converte mais que botão. Um botão fecha a venda sem atendente. Os dois juntos confundem.
- **Sem urgência inventada.** "Últimas unidades" e "oferta por tempo limitado" sem data real são o que o cliente mais denuncia como spam. Prazo real do brief ("até domingo, 23h59").
- **Saída honesta.** Uma linha final como "Se não fizer sentido, é só ignorar" reduz bloqueio; o rodapé "Desinscrever" o backend adiciona.
- **Tom de conversa**: frases curtas, "você", emoji só se o kit da loja usa (e no máximo 2), sem negrito em parágrafos inteiros.

## 5. Pressão de contato e horário

- Limite de `../../shared/politica-de-oferta.md`: 1 WhatsApp promocional por semana por cliente; respostas de atendimento à parte.
- Horário comercial: 9h às 20h no fuso do cliente, nunca domingo de manhã. Na campanha, `adstart-journey-builder` usa o nó de decisão `isInBusinessHours`; registre no brief que a peça de WhatsApp exige esse nó.
- Carrinho: 1 a 4 h após o abandono, dentro do horário; se cair de madrugada, espera até as 9h (nó de decisão + espera).
- Supressões obrigatórias: comprou nos últimos 7 dias, pedido com problema aberto, reclamação, bloqueou ou pediu para parar (o rodapé "Desinscrever" é a saída), e quem já recebeu WhatsApp na semana.

## 6. Checklist de pré-voo

- [ ] Loja (e pessoa, se o kit tem) na primeira linha
- [ ] Oferta, cupom e prazo iguais ao brief e ao email da campanha
- [ ] Até 6 linhas; uma ideia por linha
- [ ] Nenhum placeholder no início ou no fim; nenhum consecutivo; numeração 1, 2, 3
- [ ] Um item em `body_variables` por placeholder, tipo conhecido, exemplo realista
- [ ] Nenhuma palavra em caixa alta além de código de cupom; sem "!!!"
- [ ] Categoria `marketing` se há oferta; `utility` só informativo puro
- [ ] Uma pergunta ou um botão, não os dois; texto do botão verbo + objeto
- [ ] URL estática limpa (sem UTM, sem encurtador), existe e abre
- [ ] Nada sobre Adstart, IA, "sistema"; nada de "lead", "régua", "fluxo"
- [ ] Nome técnico `snake_case` com loja, arquétipo, etapa e data
- [ ] Brief atualizado com: exige `isInBusinessHours`, supressões, opt-in da audiência
