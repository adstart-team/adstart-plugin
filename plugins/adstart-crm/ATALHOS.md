# Atalhos para quem já roda CRM

Este plugin foi escrito para que um dono de loja monte o CRM do zero. Quem já opera CRM, com ou sem outra ferramenta, não precisa do caminho inteiro: o orquestrador reaproveita o que existe na pasta, aceita os seus segmentos e os seus documentos, e para nos mesmos quatro portões em versão curta. Esta página diz como entrar por esse caminho.

## 1. Diga que você já roda CRM

Uma frase basta, na primeira mensagem: "já rodo CRM, estou migrando do Klaviyo", "conheço a loja, não preciso de diagnóstico", "usa os meus segmentos", "não refaz o que já existe". O orquestrador registra `perfil: experiente` no estado e, a partir daí:

- portões em 5 linhas + as perguntas, sem explicar o básico;
- seus nomes de segmento e de jornada em tudo que você lê;
- o raio-x calculado vira uma oferta ("quando quiser"), não uma etapa.

Para voltar ao passo a passo: "me explica como se eu fosse novo nisso".

## 1b. Quem atende mais de uma loja

As skills funcionam para qualquer loja que o seu acesso à Adstart libera. Na primeira vez elas listam as lojas, perguntam em qual ou quais você atua e salvam a resposta em `adstart-lojas.md`, na pasta de trabalho. Depois disso:

- sem nomear a loja no pedido, vale a loja padrão do registro;
- "troca para a loja X", "adiciona a loja Y" e "tira a loja Z" mudam o registro;
- "faz para as duas" ou "em todas" roda uma loja por vez, com arquivos separados pelo nome de cada uma; nada de uma loja (audiência, template, voz, oferta) é usado na outra.

## 2. Traga o que você já tem: o plugin pula a etapa

Envie em qualquer formato (texto colado, Word, Excel, CSV, PDF, link). A skill `adstart-crm-import` converte para os arquivos do plugin, marca o que veio de você, o que foi inferido e o que faltou, e escreve `importacao-<loja>.md` dizendo o que foi pulado.

| Você já tem | Vira | O plugin pula | O que ele ainda ofereceria |
|---|---|---|---|
| Conhecimento da loja (números de cabeça) | `dossie-<loja>.md` declarado (10 perguntas) | `adstart-business-360` | coortes, afinidades, sazonalidade por hora, ruptura por SKU |
| Estratégia de CRM (objetivos, prioridades, jornadas, frequência) | `estrategia-<loja>.md` | `adstart-crm-strategy` | metas com baseline calculado |
| Segmentação própria (nomes e regras) | tabela "Segmentos do usuário" no dossiê + `segment-rules.json` | nada; todas as skills passam a usar os seus nomes | tamanho real de cada segmento na Adstart (`adstart-audience-explorer`, 10 min) |
| Calendário de campanhas | `calendario-<loja>.md` + um brief por campanha futura | `adstart-campaign-calendar` (só completa as fases, se faltarem) | datas fortes do varejo que o seu calendário não usa |
| Réguas, fluxos, automações | ficha de jornada na estratégia + `brief-<loja>-<jornada>.md` | a parte de desenho da jornada | o grafo na Adstart (`adstart-journey-builder`, sempre a pedido) |
| Resultados e benchmarks de outra ferramenta | linha de base externa no dossiê e na estratégia | metas chutadas | comparação com o benchmark do setor na Adstart |
| Manual de marca, tom de voz | `voz-<loja>.md` + kit visual | `adstart-brand-voice` | voz por canal e checagem contra templates publicados |
| Política de desconto, cupons, regras de frequência | `ofertas-<loja>.md` | `adstart-offer-policy` | tetos ajustados à margem, se você informar |
| FAQ, objeções, promessas da loja | seção 10 do dossiê | parte de `adstart-voice-of-customer` | bases de conhecimento para a IA de atendimento |

Regras da importação: o sentido é o seu (o plugin não "melhora" a sua estratégia; o que ele faria diferente vai para "Observações do plugin"); os nomes de segmento são os seus; números de outra ferramenta entram com ferramenta e período; nenhum dado pessoal de exportação de contatos é copiado; nada é criado na Adstart.

## 3. Chame a skill certa direto

Cada skill funciona sozinha, sem o orquestrador, quando o pedido é um artefato só. Nenhuma das camadas entender, decidir e aprender executa ações na Adstart; as de produzir criam só a pedido e como rascunho.

| Pedido | Skill | Entrega |
|---|---|---|
| "importa isso" / "parte do que eu sei" | `adstart-crm-import` | arquivos do plugin + `importacao-<loja>.md` |
| "raio-x completo da loja" | `adstart-business-360` | `dossie-<loja>.md` calculado (completa o declarado, se houver) |
| "quantos clientes tem em X" | `adstart-audience-explorer` | tamanhos reais e filtros prontos |
| "quais produtos para a campanha de X" | `adstart-catalog-intel` | heróis por objetivo com estoque conferido |
| "define o tom de voz" / "as peças parecem de IA" | `adstart-brand-voice` | `voz-<loja>.md` |
| "plano do trimestre" | `adstart-crm-strategy` | `estrategia-<loja>.md` (com o orquestrador, também `plano-<loja>.html` na marca da loja) |
| "quais datas aproveitar" / "planeja a Black Friday" | `adstart-campaign-calendar` | calendário + briefs |
| "quanto de desconto cabe" | `adstart-offer-policy` | `ofertas-<loja>.md` |
| "o que coletar dos clientes" / "como usar a CDP para o meu nicho" | `adstart-cdp-model` | `cdp-<loja>.md` (entidades, formulários, uso) |
| "cria a audiência X" | `adstart-audience-builder` | audiência na Adstart (preview antes, sem duplicar) |
| "escreve o email / WhatsApp / SMS / push / popup de X" | skill de peça do canal | rascunho na Adstart + brief parcial |
| "monta a jornada de carrinho" / "liga o WhatsApp 24 h depois" | `adstart-journey-builder` | campanha em rascunho + checklist pré-ativação |
| "como foi a campanha X" | `adstart-campaign-review` | review com manter / ajustar / parar |
| "como está o atendimento" | `adstart-cx-review` | indicadores, QA e melhorias |
| "como foi o mês da loja inteira" | `adstart-performance-review` | ponte de receita e plano de ação |
| "a IA não sabe do cupom" | `adstart-knowledge-base-curator` | bases propostas; cria só a pedido |

Com o orquestrador (`adstart-crm`): "importa e liga o carrinho", "campanha de Natal com o meu calendário", "review do semestre contra a minha linha de base". Ele encadeia, registra o estado e para nos portões.

## 4. O que não dá para pular, e por quê

- **Portão 2 (plano)**: margem (ou "tetos padrão"), cupons que existem (ou "sem cupom") e canais com consentimento. É o que custa dinheiro e reputação de domínio; se o seu material já responde, o portão é uma linha de confirmação.
- **Preview antes de criar audiência** e **lista antes de criar campanha**: audiência e template criados não se apagam pelo MCP.
- **Portão 4 (ativação)**: só com o seu pedido por escrito depois do checklist. "Liga" no começo da conversa é intenção, não aprovação.
- **Guia de voz antes das peças**: se você não trouxe o seu, `adstart-brand-voice` leva 10 a 15 minutos e evita que email e WhatsApp saiam como lojas diferentes. Dá para recusar por pressa; fica como pendência.
- **O que o MCP não faz**: publicar email, aprovar WhatsApp na Meta, criar cupom, ativar e configurar cooldown. O orquestrador avisa uma vez no início.

## 5. Como fica a pasta de uma loja importada

```
crm-estado-casa-verde.md            perfil: experiente; arquivos com origem "importado de ..." ou "declarado"
importacao-casa-verde.md            o que veio de onde, inferências a confirmar, o que foi pulado
dossie-casa-verde.md                origem: declarado (depois: declarado + calculado)
estrategia-casa-verde.md            importado de estrategia-crm-2026.docx
calendario-casa-verde.md            importado de calendario-q4.xlsx
brief-casa-verde-black-friday.md    um por campanha futura e por jornada
ofertas-casa-verde.md               tetos declarados; margem informada no portão 2
voz-casa-verde.md                   importado do manual da marca; voz por canal a inferir
adstart-crm-workspace/casa-verde/
  segment-rules.json                cortes e nomes dos seus segmentos (usado pelo dossiê calculado)
  importado/                        textos originais das réguas, para referência das peças
```
