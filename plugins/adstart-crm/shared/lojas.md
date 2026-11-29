# Lojas: em qual e-commerce a skill atua

As skills deste plugin servem para qualquer loja a que a pessoa tenha acesso na Adstart: uma, várias ou todas. Nenhuma skill conhece uma loja de antemão. O business vem de `list_businesses` do MCP da Adstart, que devolve só o que o acesso da pessoa libera; a escolha é dela; e a escolha fica salva na pasta de trabalho, para a sessão seguinte não perguntar de novo. Toda skill resolve a loja por este arquivo antes do primeiro passo.

## 1. O registro: `adstart-lojas.md`

Fica na raiz da pasta de trabalho, ao lado dos dossiês e dos estados. É o índice das lojas em que a pessoa atua; o detalhe de cada loja continua em `crm-estado-<slug>.md`.

```markdown
# Lojas da Adstart nesta pasta

atualizado em <dd/mm/aaaa>

| Loja | slug | businessId | Site | Padrão | Último uso |
|---|---|---|---|---|---|
| <name devolvido pelo MCP> | <slug> | <id devolvido pelo MCP> | <websiteUrl> | sim | dd/mm/aaaa |
| <outra loja> | <slug> | <id> | <url> | | dd/mm/aaaa |
```

Regras do registro:

- **Só entra o que o MCP devolveu.** Nome, id e site são copiados da resposta de `list_businesses`, nunca digitados de memória, de um exemplo ou de outra pasta.
- **Ter acesso não é atuar.** Quem enxerga 40 lojas e trabalha em 3 salva 3. As outras continuam a uma pergunta de distância.
- **No máximo uma linha com "Padrão: sim".** É a loja usada quando o pedido não nomeia nenhuma. Sem padrão e com mais de uma loja salva, a skill pergunta.
- **Slug**: o nome do business em minúsculas, sem acentos, com hífens. Dois businesses com o mesmo slug: o segundo ganha os 4 últimos caracteres do id (`casa-verde-x7k2`). O slug não muda depois que existe arquivo com ele; se a loja mudar de nome, atualize a coluna Loja e mantenha o slug.
- **Nada sensível.** Sem token, senha ou dado de cliente. O registro circula entre pessoas.

## 2. Como resolver a loja

Na ordem; pare no primeiro que resolver.

1. **O pedido nomeia a loja** ("para a Casa Verde", "nas duas lojas", "em todas as minhas lojas"). Procure no registro por nome ou slug. Não está lá: `list_businesses` e procure na resposta; achou, use e acrescente ao registro; não achou, mostre a lista e pergunte. Nome parecido não é nome igual: com dois candidatos, pergunte.
2. **O pedido não nomeia.** Registro com uma loja: é ela. Com várias: a que a conversa já vinha usando; senão, a padrão; sem padrão, pergunte mostrando as salvas.
3. **Não há registro.** `list_businesses`. Um business: use e salve. Mais de um: mostre nome e site de cada um, pergunte em qual ou quais a pessoa vai atuar e qual é a padrão, e salve a resposta. Nunca presuma pela ordem da lista, pelo nome parecido com o da empresa da pessoa nem pela loja de um exemplo.
4. **Diga com qual loja vai trabalhar**, em uma linha, antes de começar: "Loja: Casa Verde (padrão do registro)". Custa uma linha e evita um dossiê inteiro da loja errada.
5. **Confira o acesso uma vez por sessão.** O registro substitui a pergunta, não a conferência: se a loja veio do registro, chame `list_businesses` e confirme que o `businessId` ainda está na resposta. Sumiu: avise, anote "sem acesso desde dd/mm" na linha e não opere nela. O nome mudou: atualize a coluna Loja.

Guarde `businessId`, `name`, `websiteUrl` e `slug` da loja resolvida e atualize "Último uso" no registro ao terminar.

## 3. Mais de uma loja no mesmo pedido

- **Uma loja por vez**, do começo ao fim da skill; depois a seguinte. Cada uma com os próprios arquivos: `<slug>` em todo nome de arquivo e `adstart-crm-workspace/<slug>/` para os dados.
- **Dados não se misturam.** Clientes, pedidos, audiências e métricas de lojas diferentes nunca entram no mesmo cálculo. Comparação entre lojas só a pedido, lado a lado, lendo o arquivo de cada uma.
- **Ids não atravessam lojas.** Audiência, template, campanha, popup, base de conhecimento e feed pertencem a um business. Para repetir uma peça em outra loja, crie de novo nela, com a voz, o kit de marca e o catálogo dela.
- **Nada se herda.** Estratégia, voz, política de oferta, margem, cupons e consentimento são por loja, mesmo quando as lojas são do mesmo grupo. Reaproveitar só quando a pessoa pedir, e dizendo o que foi copiado.
- **Actions em mais de uma loja**: confirme a lista de lojas antes da primeira criação e relate o resultado por loja. Uma falha numa loja não cancela as outras, e não é escondida.
- **Portões são por loja.** No orquestrador, aprovar o plano de uma loja não aprova o da outra.

## 4. Mudar o registro

| A pessoa diz | O que fazer |
|---|---|
| "troca para a loja X", "agora é a X" | use X nesta conversa; vira a padrão só se ela disser ("a partir de agora", "sempre") |
| "adiciona a loja Y" | `list_businesses`, confira que Y está na resposta e acrescente a linha |
| "tira a loja Z", "não atendo mais a Z" | remova a linha; os arquivos da loja ficam na pasta, nunca apague |
| "quais lojas eu tenho?" | mostre o registro; se ela pedir, liste também as lojas com acesso que não estão nele |
| "qual loja está ativa?" | responda com a loja em uso e de onde veio a escolha |

## 5. Sem pasta para escrever

Num chat sem pasta de trabalho (um Projeto, um app sem arquivos) o registro não persiste. Resolva pelo passo 3 no começo da conversa, mantenha a escolha até o fim e diga uma vez que a pessoa pode escrever nas instruções do projeto "Minhas lojas na Adstart: X (padrão), Y" para não ser perguntada de novo. As instruções nomeiam a loja; o id sempre vem de `list_businesses`.

## 6. O que nenhuma skill presume

- **Nenhum dado de loja vem escrito nas skills.** Id de business, nome de loja, setor, plataforma de e-commerce, ticket, volume ou quantidade de templates e bases são sempre lidos da loja atual. Os números de exemplo são ilustração, e as lojas dos exemplos ("Casa Verde", "Loja Exemplo") são fictícias.
- **Nicho e tipo de operação também não se presumem.** O que a loja vende e como o cliente compra (reposição, coleção, ticket alto, B2B, assinatura) vêm do dossiê ou do usuário; o que muda em cada caso está em `tipos-de-operacao.md`.
- **"Verificado em <data>" fala do MCP, não de uma loja.** Essas notas dizem como o MCP respondeu numa conta de teste naquela data: valem para o contrato (nomes de campo, formatos, limites), não para o conteúdo de loja alguma. Se a loja atual responder diferente, vale a loja atual, e a diferença entra no relatório.
- **Loja sem dado se reconhece pelos dados, não pelo nome.** Zero pedidos, feed só com itens de teste, `ltv` zerado em todos os clientes: nesse caso as skills entregam um relatório de prontidão (o que integrar, em que ordem) e dizem isso na primeira linha.
- **O que foi aprendido numa loja não é premissa para outra.** Voz, oferta que converteu, segmento que respondeu: tudo se mede de novo na loja seguinte.
