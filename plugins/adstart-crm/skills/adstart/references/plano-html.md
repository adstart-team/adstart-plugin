# Plano interativo em HTML

Quando ler: no portão 2 de um pedido amplo (o plano), nos portões 3 e 4 (o mesmo plano, atualizado) e quando o usuário pedir para "ver o plano", "ver os emails antes de criar" ou uma prévia de uma ou mais peças.

O plano que o dono da loja lê é uma página HTML **na marca da loja**: barra lateral com os quatro portões e as seções, ponto de partida em números, a estratégia e cada automação desenhadas como fluxo, decisões, públicos com barra de tamanho, matriz tema × público, galeria com **todas as peças em prévia**, agenda semana a semana com filtros (cada envio abre com a ficha e a prévia de como chega), confirmações e o que fica para depois. Funciona no navegador, no celular, em modo claro e escuro, e offline (só logo, fotos e a fonte da loja vêm da internet).

O resumo do portão continua na conversa (`estrategia.md`, seção 2); a página carrega o detalhe. Nada entra na página que não esteja decidido na conversa, no `contexto-da-loja` ou lido na Adstart.

## 1. Como gerar (Claude e ChatGPT)

A página é um template fixo (`assets/plano.html`) que se monta sozinho no navegador a partir de um JSON. Gerar é só escrever o JSON e trocar o marcador, o que o script faz e confere:

1. **Escreva `plano.json`** no esquema da seção 2, no sandbox de código.
2. **Rode** `python3 <pasta-desta-skill>/scripts/montar_plano.py plano.json -o plano-<loja>.html`. O script não acessa a rede. Ele confere o JSON (cores em hex, datas, ids repetidos, o documento de cada email com as mesmas regras do backend) e para com a lista de erros. Corrija e rode de novo. Avisos não param.
3. **Entregue o arquivo** com um resumo de até 6 linhas na conversa:
   - **Claude** (claude.ai, app, Cowork): salve em `/mnt/user-data/outputs/` (ou na pasta de saída que a plataforma indicar) e entregue o arquivo. Diga: "abra no navegador para ver as prévias com as imagens".
   - **ChatGPT**: salve em `/mnt/data/` e entregue o link de download (`sandbox:/mnt/data/plano-<loja>.html`).
   - **Claude Code ou Codex**: salve na pasta do projeto e diga o caminho.

A pasta desta skill no sandbox: procure por `montar_plano.py` se não souber (`find / -name montar_plano.py 2>/dev/null | head -1`). Python 3.8+, só biblioteca padrão.

**Sem execução de código** (raro: as duas plataformas rodam skills com sandbox): entregue o plano em markdown, como antes, e diga numa linha que a versão interativa precisa da execução de código ligada nas configurações. Não tente escrever a página inteira na mão.

**Entregue o arquivo, não um artifact ou canvas**: neles o logo, as fotos e os emails costumam não carregar, e o arquivo fica com o usuário. Não publique em página pública.

## 2. O JSON

Todas as chaves são opcionais, menos `loja.nome`: a página mostra só as seções que existem. O exemplo completo e válido está em `assets/plano-exemplo.json` (`montar_plano.py --exemplo` gera a página dele); copie a forma de lá. Texto simples em tudo; `<b>`, `<i>` e `<a>` são aceitos em `lead`, `p`, `l`, `t` de itens, `nota`, `fonte`, `q` e `r`.

| Chave | O que leva | De onde vem |
|---|---|---|
| `loja` | `nome`, `site`, `logo` (URL PNG ou JPG), `cor_primaria`, `cor_texto`, `cor_secundaria` (hex), `fonte` (pilha do kit), `icone` (opcional, para o push) | o kit de marca (`email.md`, seção 3) ou o `contexto-da-loja`, seção 4. Nunca invente: sem cor, a página sai no azul da Adstart e avisa no topo |
| `agencia` | `nome`, `logo` | só quem opera loja de cliente (`carteira.md`). Aparece no cabeçalho ao lado da Adstart; não muda cor nem fonte |
| `plano` | `etiqueta` (barra de cima), `versao` (rodapé da barra lateral), `titulo`, `titulo_dim`, `lead`, `destaques[]`, `ano`, `portao` (1 a 4), `cta {t, p}`, `rodape`, `galeria: false` para esconder a galeria | o portão atual |
| `partida` | `titulo`, `lead`, `stats[] {v, l}`, `fonte` | diagnóstico (`analises.md`), com o modo de dados na `fonte` |
| `estrategia_fluxo` | `fluxos[] {titulo, lead, nos[]}` | a estratégia: do segmento à mensagem |
| `feito` | `itens[] {t, status}`; status `ok`, `pendente`, `alerta`, `depois` | o que já existe na Adstart (lido pelo MCP) e o que foi criado nesta conversa |
| `combinado` | `decisoes[] {t, p}` | as decisões aprovadas nos portões |
| `publicos` | `colunas[]`, `linhas[][]`, `nota` | audiências com tamanho real do preview. A coluna com "clientes", "pessoas", "tamanho" ou "recebem" no nome ganha barra |
| `matriz` | `colunas[]`, `linhas[][]` (✔, texto ou —), `limite_semanal {colunas, linhas}`, `nota` | calendário e orçamento de frequência |
| `temas` | `{cod, nome, cor}` | um por campanha; a cor só pinta o ponto na agenda |
| `envios[]` | mensagens de campanha com data (seção 3) | calendário e briefs |
| `automacoes` | `itens[] {titulo, status, lead, nos[], mensagens[], nota}` | jornadas (`jornadas.md`); `mensagens` usa o formato da seção 3, com `quando` ("1 h", "D+7") no lugar de `data` |
| `visual` | `modelos[] {img, legenda}` | artes de referência, se houver |
| `extras[]` | `{titulo, nav, etiqueta, lead, md}`, com `md` em markdown (tabelas e listas viram HTML) | política de oferta inteira, filtros das audiências, o que não tem seção própria |
| `confirmacoes` | `itens[] {q, r, quando}` | as perguntas do portão; `r` e `quando` entram quando o usuário responde |
| `depois` | `itens[] {t}` | o que ficou para a próxima rodada |

**Nós dos fluxos**: `{tipo, t, s}`, com `tipo` `inicio` (gatilho, na cor da loja), `segmento`, `canal`, `espera`, `decisao` (com `sim` e `nao` opcionais, listas de nós; o que vem depois da decisão vira o ramo que faltar), `tag` ou `fim`. `t` com até 4 palavras, `s` com até 8. Um nó de canal pode ter `msg: "<id>"`: clicar nele abre a mensagem. Desenhe toda automação; não desenhe o óbvio (um envio só).

## 3. Mensagens e prévias

Cada mensagem (em `envios` ou em `automacoes.itens[].mensagens`) tem `id` único, `canal` (`email`, `whatsapp`, `sms`, `push`), `tema`, `tema_cod`, `titulo` (opcional, para as de automação), `nome` (o nome exato que terá na Adstart), `publico`, `tamanho`, `status` (`a criar`, `rascunho`, `em aprovação`, `aprovado`, `programado`, `enviado`, `pendente`, `bloqueada`), `ideia`, `oferta`, `vitrine`, `pendencia`. Campanha tem `data` (`dd/mm`, ou `dd/mm/aaaa` quando virar o ano) e `hora`; automação tem `quando`.

### 3.1 O modelo de email da loja (`loja.email`)

Email de e-commerce não é carta. Desde o portão 2, todo email sem `documento` é montado pelo script como um email de loja de verdade, no modelo da loja: barra de benefícios, logo, menu, banner (foto ou faixa na cor da loja com o título), texto curto, cupom, botão, vitrine com foto, preço De/Por e botão de compra, selos de confiança, bloco de ajuda, redes e rodapé. É a mesma estrutura dos emails que convertem (`email.md`, seções 4 e 5), e o resultado é um EmailEditorDocument válido, que o portão 3 refina em vez de começar do zero.

O modelo é montado **uma vez por loja** em `loja.email`, com o kit de marca, o `contexto-da-loja` e o site (nada inventado; o que faltar fica de fora do email):

```json
"email": {
  "beneficios": "Até 7 dias para devolver · Enviamos para todo o Brasil · Em até 10x sem juros",
  "menu": [ { "label": "Máquinas", "url": "https://{site}/maquinas" } ],
  "selos": [ { "t": "Revenda autorizada", "s": "Nota fiscal e garantia do fabricante" }, { "t": "10x sem juros", "s": "ou à vista no Pix" }, { "t": "Frete grátis", "s": "acima de R$ 599,90" } ],
  "ajuda": { "titulo": "Dúvida de voltagem ou modelo?", "texto": "Responda no WhatsApp, seg. a sex., 8h às 18h.", "botao": "Chamar no WhatsApp", "url": "https://wa.me/55..." },
  "redes": [ { "network": "instagram", "url": "https://instagram.com/{loja}" } ],
  "rodape": "Razão social · desde 1978<br>Endereço · CNPJ<br>Telefone · email",
  "porque": "Você recebe este email porque comprou ou se cadastrou na {Loja}.",
  "cor_escura": "#010101", "botao": "rectangle", "logo_largura": 160, "feed_id": "<id do feed ativo>",
  "nota_precos": "Preços à vista no Pix. No cartão, em até 10x sem juros.",
  "produtos_exemplo": [ /* 4 a 8 itens reais do feed, no formato de selectedProducts */ ]
}
```

- `beneficios` e `selos` vêm da seção 5 do contexto (frete, parcelamento, troca) e do que o site promete; `ajuda` e `rodape`, da seção 6 e do rodapé do site; `menu`, das categorias do site (até 5); `botao`, da forma do botão do site (`email.md`, seção 3).
- `produtos_exemplo`: itens reais do feed (`list_product_feed_items`, `email.md` 6.4). Preenchem a prévia dos emails com vitrine automática (SmartProducts), com o aviso de que no envio entra o produto de cada pessoa.

Campos do rascunho de cada email (todos opcionais, além do que a tabela abaixo pede):

| Campo | Vira |
|---|---|
| `banner {rotulo, titulo}` ou `eyebrow` + `titulo_email` | faixa na cor da loja com o título (sem foto) |
| `hero` (URL de imagem real) | banner com foto; o título vai embaixo |
| `texto` (1 ou 2 frases) ou `corpo_html` | o texto curto; da carta, o script tira saudação e assinatura e junta a lista numa linha de condições |
| `cupom {codigo, regras, url}` | bloco de cupom e as regras embaixo |
| `botao`, `link` | botão principal (repetido depois da vitrine) |
| `produtos` (até 4, no formato de `selectedProducts`) | vitrine fixa com os produtos da campanha |
| `vitrine_modelo` | vitrine automática (`abandonedCart`, `recentlyViewed`, `similarToRecentlyViewed`, `topSelling`, `offers`); sem ele, o script deduz pelo tema (carrinho, navegação, pós-compra, oferta) |
| `vitrine_titulo`, `nota_precos` | título da vitrine e a nota de preços |

**Produtos da vitrine no portão 2**: numa campanha (Natal, Black, lançamento), busque os produtos da vitrine no feed numa chamada só para todos os emails e ponha até 4 em `produtos`, com estoque conferido. É o que faz a prévia mostrar o que o cliente vai ver. Em automação, deixe a vitrine automática.

No portão 3, comece cada peça pelo documento que o script montou: `montar_plano.py plano.json --exportar-documentos docs/` grava `docs/<id>.json`. Refine pelo `email.md` (arquétipo, voz, pré-voo) e ponha o resultado em `documento` (sem `documento_auto`). `--sem-modelo` desliga a montagem e volta à prévia de texto.

### 3.2 A prévia por portão

A prévia muda com o portão. Use sempre a melhor que existir:

| Canal | Até o portão 2 (rascunho) | Portão 3 (peça montada, antes de criar) | Depois de criar na Adstart |
|---|---|---|---|
| Email | `assuntos[] {t, rec}`, `pre` e os campos de rascunho da seção 3.1; o script monta o email no modelo da loja | **`documento`**: o EmailEditorDocument que passou no pré-voo (`email.md`, seções 6 a 9). A página desenha o email como ele vai sair: blocos, cores, botões, cupom, produtos, colunas, redes e o rodapé de descadastro | **`preview_html`**: o `res.html` que `create_email_template_from_builder_document` devolve, e `template_id`. Tem prioridade sobre o `documento` |
| WhatsApp | `whatsapp {corpo}` | `whatsapp {categoria, header {texto} ou {url}, corpo, rodape, botoes[] {texto, url}}`; `*negrito*` e `_itálico_` como no WhatsApp | o mesmo, com `template_id` e `status` (`em aprovação`, `aprovado`) |
| SMS | `corpo` | `corpo`, `remetente` | o mesmo |
| Push | `push {titulo, corpo}` | `push {titulo, corpo, img}` | o mesmo |

- O `documento` vai inteiro, exatamente o que será enviado à Adstart: o script confere as mesmas regras do backend (todo id citado existe, um pai por bloco, sem órfãos, colunas com 4 itens, produtos na mesma ordem). Erro aqui é erro na criação: corrija antes.
- SmartProducts aparece como cartões vazios com a regra ("na hora do envio entram os itens do carrinho de cada pessoa"): o produto real só existe no envio.
- Variáveis (`{{first_name}}`) aparecem como estão, para o usuário ver onde entram.
- Prévia de peça avulsa ("me mostra o email antes de criar"): o mesmo script, com um JSON só de `loja`, `plano {titulo}` e `envios` (ou `automacoes`) com as peças. Não precisa de plano inteiro.

## 4. Atualizar nos portões

Um arquivo por plano, sempre o mesmo nome (`plano-<loja>.html`); guarde o `plano.json` no sandbox enquanto a conversa durar.

- **Portão 2**: tudo que o plano decide, prévias em rascunho, `confirmacoes` com as perguntas, `portao: 2`.
- **Portão 3**: `documento` em cada email montado, WhatsApp, SMS e push completos, `confirmacoes` com as respostas (`r`, `quando`), novas decisões em `combinado`, `portao: 3`.
- **Depois de criar**: `preview_html`, `template_id` e `status` em cada peça criada; audiências criadas com id em `feito`; `portao: 4` quando chegar ao checklist de ativação, com os bloqueantes em `feito` como `alerta` e o que o usuário faz na interface no `cta`.
- Numa conversa nova, o JSON não existe mais: monte de novo a partir do que a Adstart mostra (`list_*`) e do contexto. Não peça o arquivo antigo.

## 5. Armadilhas

- Número sem fonte, cor ou logo inventados, promessa que não foi decidida.
- Dado pessoal de cliente (nome, email, telefone) em qualquer campo. A página só tem contagens.
- `preview_html` de um template que não é desta loja ou desta conversa.
- Dizer que a página "salvou", "enviou" ou "ativou" algo: ela só mostra.
- Gerar a página a cada mensagem: gere no fim de cada portão e quando o usuário pedir.
