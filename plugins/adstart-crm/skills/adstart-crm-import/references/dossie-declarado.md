# Dossiê declarado

Um dossiê declarado é o `dossie-<slug>.md` escrito a partir do que o usuário sabe, sem exportar pedidos. Serve para quem conhece a loja e quer começar pela campanha, não pelo diagnóstico. Tem as mesmas 12 seções de `shared/formato-dossie.md`, para que as skills da camada decidir leiam sem saber se foi calculado ou declarado; a diferença está no cabeçalho (`origem: declarado`), nas marcas "(declarado)" e nas seções "Não disponível: não declarado".

## As 10 perguntas

Faça só as que o material enviado não respondeu, todas de uma vez, nesta ordem. Aceite "não sei": vira "(não informado)" com o padrão do plugin e entra na lista de pendências. Ao lado de cada pergunta, o que ela destrava, para o usuário decidir se vale responder.

| # | Pergunta | Seção do dossiê | O que destrava |
|---|---|---|---|
| 1 | Qual é a vertical da loja e o que ela mais vende (3 a 5 categorias ou linhas)? | 3, 6 | coluna "quem vende mais" do calendário; modelos de peça; heróis por objetivo |
| 2 | Tamanho da operação: pedidos por mês, ticket médio, receita mensal aproximada (últimos 3 meses) | 3 | ordem de grandeza das estimativas; limiar de "base pequena" |
| 3 | Quanto da receita vem de quem já comprou antes (recompra)? Se não souber, quantos % dos clientes compram 2 vezes ou mais? | 3, 4 | prioridade entre 2ª compra, reativação e aquisição |
| 4 | Em quantos dias, em média, um cliente volta a comprar (ciclo de recompra)? Há produtos de reposição (ração, suplemento, cosmético) e com que ciclo? | 4, 5, 6 | C do plugin (cortes de Em risco e Hibernando), janelas da 2ª compra, jornada de reposição |
| 5 | Como você segmenta a base hoje: nomes dos segmentos e a regra de cada um (dias sem comprar, nº de pedidos, gasto, tags)? Tamanho aproximado de cada um? | 4 | tabela "Segmentos do usuário"; `segment-rules.json`; nomes que as skills vão usar |
| 6 | Cobertura de canal: % da base com email válido, com telefone, com opt-in de WhatsApp, com push (app?) | 4 | mix de canal por etapa; WhatsApp como E1 ou E2; push no mix ou fora |
| 7 | Quais datas comerciais pesam para a loja (as 3 a 5 maiores) e quais meses são fracos? Há lançamentos previstos? | 7 | sazonalidade própria; ★ do calendário; o que não planejar no mês fraco |
| 8 | Estoque: há produtos parados que valem queima? Há best-sellers em ruptura? O feed da Adstart está completo e com imagens? | 8, 6 | heróis permitidos; queima de estoque; aviso de feed inutilizável |
| 9 | Jornadas e campanhas que já rodam (na Adstart ou na ferramenta anterior) e o resultado que você tem (abertura, clique, receita por envio, ferramenta e período) | 9 | linha de base externa; o que não recriar; metas realistas |
| 10 | As 3 reclamações ou dúvidas mais comuns no atendimento e as promessas da loja (frete grátis acima de X, troca em Y dias, parcelamento) | 10 | objeções que as peças respondem; prova social; bases de conhecimento |

Margem, cupons e consentimento não entram aqui: são do portão 2 do orquestrador (e de `adstart-offer-policy`). Se o usuário já respondeu no material, registre em `ofertas-<slug>.md` e avise o orquestrador para não perguntar de novo.

## Template

Cabeçalho e marcas; o corpo segue `shared/formato-dossie.md` seção por seção.

```markdown
# Dossiê 360: <Nome da loja>

origem: **declarado** por <nome ou "usuário"> em dd/mm/aaaa (adstart-crm-import) · business `<id>` · site <url> · material: <lista das fontes, com data> · completar com adstart-business-360: ainda não

## 1. Resumo executivo
5 a 8 frases com o que o usuário declarou (tamanho, recompra, segmentos, datas fortes, o que já roda) e as oportunidades que ele mesmo apontou ou que o material deixa evidentes, cada uma com "(declarado)" ou "(inferido)". Nada de valor estimado em R$ sem base declarada: "receita potencial: a estimar com o dossiê calculado".

## 2. Fontes disponíveis
A tabela padrão com status "não consultado (dossiê declarado)" em todas as linhas do MCP e uma linha por material do usuário: fonte · tipo · período · ferramenta.

## 3. Operação em números
Vertical (declarado). Pedidos/mês, ticket, receita/mês, % recompra: o que foi declarado, com "(declarado, aproximado)"; o resto "Não disponível: não declarado".

## 4. Base de clientes: RFM e segmentos
C: "<n> dias (declarado)" ou "60 dias (padrão do plugin; não declarado)".
### Segmentos do usuário
| Segmento (nome do usuário) | Regra, como o usuário define | Tamanho declarado | Como montar na Adstart | Segmento do plugin mais próximo |
|---|---|---|---|---|
(tabela de `references/segmentos-do-usuario.md`; sem segmentação própria: "a loja não tem segmentação própria; o plugin usa os cinco segmentos de shared/rfm-e-segmentos.md")
Cobertura de canal: % email, telefone, WhatsApp opt-in, push (declarado / não informado).

## 5. Recompra e coortes
Ciclo declarado e produtos de reposição com ciclo (declarado). Coortes: "Não disponível: não declarado; adstart-business-360 calcula".

## 6. Produtos e categorias
Categorias e best-sellers declarados; produtos de entrada e de recompra se declarados. Afinidades: "Não disponível (só com exportação)".

## 7. Sazonalidade própria
Datas fortes e meses fracos declarados, cruzados com shared/calendario-varejo-br.md. Índices por mês/dia/hora: "Não disponível".

## 8. Estoque
Parados, ruptura e estado do feed, como declarado.

## 9. Funil e navegação
Funil: "Não disponível". Jornadas e campanhas que já rodam (declarado), com status e ferramenta. **Linha de base externa**: métricas da ferramenta anterior com ferramenta, período e nº de campanhas.

## 10. Voz do cliente e atendimento
As reclamações, dúvidas e promessas declaradas.

## 11. Oportunidades ranqueadas
Tabela com as oportunidades que o usuário apontou ou que o material evidencia, coluna "receita potencial" = "a estimar", premissa = "declarado pelo usuário", esforço e skill que executa. Sem ranking por valor: a ordem é a que o usuário deu, ou a do plugin (always-on antes de calendário) se ele não deu.

## 12. Fontes e premissas
Cada campo não informado e o padrão usado; cada inferência; o que adstart-business-360 acrescentaria. Quando o calculado rodar, esta seção recebe a lista de divergências (declarado × calculado).
```

## Quando o calculado roda depois

`adstart-business-360` sobre um dossiê declarado **completa**, não substitui: os números calculados entram nas seções, as declarações ficam onde não houver dado (vertical, promessas, datas que o usuário citou), a tabela "Segmentos do usuário" fica e ganha a coluna "tamanho calculado", e a seção 12 lista cada divergência relevante (ex.: "C declarado 45 dias, observado 71"). O cabeçalho muda para `origem: declarado em dd/mm, calculado em dd/mm`.
