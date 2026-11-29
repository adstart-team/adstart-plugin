# `plano-<slug>.json`: os dados da página do plano

A página `plano-<slug>.html` é um documento de leitura na marca da loja (a Adstart só como logo no cabeçalho) gerado por `scripts/render_plano.py` a partir de um JSON que **você escreve** com o que está nos `.md` (dossiê, estratégia, calendário, ofertas, audiências, briefs) e, nos portões 3 e 4, nas peças criadas. Nada entra no JSON que não esteja num arquivo ou numa decisão registrada no estado; o HTML é apresentação, os `.md` são o contrato.

Todas as chaves são opcionais: a página só mostra as seções que existem. Ordem na página: resumo (título, destaques e o card "Próximo passo" com o portão atual) → partida (números em extrato) → estratégia (diagramas) → feito (checklist) → combinado (decisões numeradas) → públicos (tabela com barra de tamanho) → matriz (chips) e limite semanal (mapa de calor) → agenda semana a semana com filtros por tema e canal (cada envio abre com ficha + prévia) → automações (sanfona com diagrama) → visual → extras → confirmações (formulário: respondido em / aguardando) → depois → rodapé. A barra lateral traz o logo da loja, o andamento dos 4 portões (`plano.portao`) e as seções numeradas. Texto em HTML simples é aceito onde indicado (`<b>`, `<a>`); o resto é texto.

```json
{
  "loja": { "nome": "Casa Verde", "site": "https://casaverde.com.br", "logo": "https://casaverde.com.br/logo.png",
            "cor_primaria": "#2E7D32", "cor_texto": "#1B1B1B", "fonte": "Nunito, Helvetica, Arial, sans-serif" },
  "plano": {
    "etiqueta": "Adstart · Plano de CRM · versão 1 · 16/11/2026",
    "titulo": "Black Friday e Natal com a base que já compra.",
    "titulo_dim": "Montado a partir do raio-x de 10/11 e das decisões do portão 2.",
    "lead": "Cada envio nasce do público: o que a pessoa comprou define o tema e a oferta. Abra um envio na agenda para ver o que sai, para quem e como chega.",
    "destaques": ["11 envios de 17/11 a 24/12", "3 automações em rascunho", "cupom BF30 confirmado em 15/11"],
    "ano": 2026, "portao": 2,
    "cta": { "t": "Para aprovar", "p": "Responda o bloco de confirmações. Nada é criado na Adstart antes disso." },
    "rodape": "Adstart · plano versão 1 · nada é criado ou enviado antes da aprovação."
  },
  "partida": { "etiqueta": "Ponto de partida", "titulo": "Como a conta estava em 10/11", "lead": "...",
    "stats": [ { "v": "6.120", "l": "clientes compraram em 24 meses (R$ 1,84 mi)" }, { "v": "31%", "l": "da receita vem de recompra; ciclo de 71 dias" } ],
    "fonte": "Fontes: dossiê de 10/11 (pedidos e navegação lidos pelo MCP)." },
  "estrategia_fluxo": { "etiqueta": "A estratégia em um desenho", "titulo": "Como o CRM vai funcionar", "lead": "...",
    "fluxos": [ { "titulo": "Do segmento à mensagem", "nos": [
        { "tipo": "segmento", "t": "Novo", "s": "1.100 pessoas · 1 compra" },
        { "tipo": "canal", "t": "2ª compra", "s": "email D+7 e D+21" },
        { "tipo": "decisao", "t": "Comprou?", "sim": [ { "tipo": "tag", "t": "vira Fiel" } ], "nao": [ { "tipo": "canal", "t": "Reativação", "s": "após 1,5 × C" } ] } ] } ] },
  "feito": { "etiqueta": "Já feito", "titulo": "O que já mudou na conta", "itens": [ { "t": "<b>Kit de marca</b> montado pelo site; logo e cores conferidos.", "status": "ok" }, { "t": "<b>Audiências</b> medidas, nenhuma criada ainda.", "status": "pendente" } ] },
  "combinado": { "etiqueta": "Portão 2", "titulo": "O que combinamos", "decisoes": [ { "t": "Sem cupom no carrinho", "p": "O E1 e o E2 lembram; só o E3 oferece frete." } ] },
  "publicos": { "lead": "...", "colunas": ["Público", "Regra", "Compradores", "Recebem"], "linhas": [ ["Novos", "1 pedido, até 1,5 × C", "1.100", "980"] ], "nota": "Fontes: preview das audiências em 15/11." },
  "matriz": { "lead": "...", "colunas": ["Tema", "Campeão", "Fiel", "Novo", "Em risco"], "linhas": [ ["Black Friday", "✔ acesso antecipado", "✔", "✔", "✔ cupom"] ],
    "limite_semanal": { "colunas": ["Semana", "Campeão", "Fiel", "Novo", "Em risco"], "linhas": [ ["16–22/11", "1", "1", "1", "0"] ] }, "nota": "Nunca dois envios no mesmo dia." },
  "temas": [ { "cod": "bf", "nome": "Black Friday", "cor": "#111111" }, { "cod": "natal", "nome": "Natal", "cor": "#c0392b" } ],
  "envios": [ {
    "id": "E01", "data": "17/11", "dia": "ter", "hora": "09:00", "canal": "email",
    "tema": "Black Friday", "tema_cod": "bf", "publico": "Campeão e Fiel", "publico_cod": "CAMP", "tamanho": "1.540", "status": "rascunho",
    "ideia": "Acesso antecipado sem desconto: reconhecimento.",
    "assuntos": [ { "t": "Você vê primeiro: a Black da Casa Verde", "rec": true }, { "t": "Antes de todo mundo" } ],
    "pre": "24 horas antes de abrir para a base.", "botao": "Ver a seleção", "link": "https://casaverde.com.br/black",
    "oferta": "nenhuma (acesso antecipado)", "vitrine": "4 heróis do catálogo com estoque", "banner": { "rotulo": "Acesso antecipado", "titulo": "Você vê primeiro" },
    "corpo_html": "<p>Oi!</p><p>...</p>", "img": null, "preview_html": null, "pendencia": "publicar o email na interface"
  } ],
  "automacoes": { "etiqueta": "Rodam sozinhas", "titulo": "Automações", "lead": "...",
    "itens": [ { "titulo": "Carrinho abandonado", "status": "rascunho", "lead": "Email em 1 h, WhatsApp em 24 h, email em 72 h sem cupom.",
      "nos": [ { "tipo": "inicio", "t": "Carrinho aberto", "s": "gatilho cart" }, { "tipo": "espera", "t": "1 h" }, { "tipo": "decisao", "t": "Ainda aberto?", "nao": [ { "tipo": "fim", "t": "comprou: sai" } ] }, { "tipo": "canal", "t": "Email E1", "s": "lembrete, sem cupom" }, { "tipo": "espera", "t": "24 h" }, { "tipo": "decisao", "t": "Ainda aberto?" }, { "tipo": "canal", "t": "WhatsApp E2", "s": "só com opt-in, em horário comercial" }, { "tipo": "espera", "t": "72 h" }, { "tipo": "canal", "t": "Email E3", "s": "frete" } ],
      "nota": "Cooldown e entryMode na interface antes de ativar." } ] },
  "visual": { "etiqueta": "Artes", "titulo": "Padrão visual dos emails", "lead": "...", "modelos": [ { "img": "img/modelo-a.png", "legenda": "A · destaque com foto" } ] },
  "extras": [ { "titulo": "Política de oferta", "nav": "Ofertas", "etiqueta": "Regras", "lead": "...", "md": "ofertas-casa-verde.md" } ],
  "confirmacoes": { "etiqueta": "Para você confirmar", "titulo": "O que precisa da sua resposta", "itens": [ { "q": "Margem mínima depois do desconto: 22%?", "r": "Sim, 22%.", "quando": "15/11" }, { "q": "WhatsApp só para quem deu opt-in no checkout?" } ] },
  "depois": { "etiqueta": "Depois do Natal", "titulo": "Fica para a próxima rodada", "itens": [ { "t": "<b>Reposição</b> para Fiéis, quando os produtos de recompra estiverem marcados.", "status": "depois" } ] }
}
```

## Regras de preenchimento

- **Tipos de nó dos diagramas**: `inicio` (gatilho ou entrada, na cor da loja), `segmento` (um grupo de clientes), `canal` (email, WhatsApp, SMS, push, popup), `espera`, `decisao` (com `sim` e `nao` opcionais, cada um uma lista de nós), `tag`, `fim`. `t` é o rótulo curto (até 4 palavras), `s` o detalhe (até 8). Um diagrama por jornada; um ou dois para a estratégia (do segmento à mensagem; o ciclo always-on → calendário → review).
- **Quando desenhar**: toda automação (jornada) tem o seu diagrama; a estratégia ganha um quando há mais de um segmento com caminhos diferentes; uma campanha de calendário com fases (aquecimento → abertura → lembrete → última chamada) pode ter um. Não desenhe o óbvio (um envio só).
- **`envios`**: uma linha por envio de campanha (não por automação). `data` em `dd/mm` (o ano vem de `plano.ano`), `dia` abreviado, `hora` local. `status`: `rascunho`, `programado`, `enviado`, `pendente`. Até o portão 3 os campos de texto (`assuntos`, `pre`, `corpo_html`, `botao`) vêm do brief ("Mensagem central") e `banner` substitui a arte; a partir do portão 3, `preview_html` recebe o HTML devolvido pela criação do template e `img` a arte real. A prévia real é renderizada em 600 px e escalada para a coluna da ficha na agenda, cortada em 820 px com os botões "Ver o email inteiro" e "Abrir em tamanho real"; `<script>` é removido do `preview_html` ao gerar. Até lá a prévia mostra o logo da loja, o `banner` ou a `img`, o `corpo_html` e o `botao`. WhatsApp e SMS usam `canal` e `corpo` (texto); a prévia vira um balão.
- **`publicos` e `matriz`**: nomes de segmento como o dossiê os chama (os do usuário, se houver tabela "Segmentos do usuário"). Números com a fonte na `nota`.
- **`confirmacoes`**: o bloco de perguntas do portão; `r` e `quando` entram quando o usuário responder (a página seguinte mostra as respostas, como no exemplo).
- **`extras`**: seções que não têm componente próprio (política de oferta inteira, audiências com filtros): `md` aponta para um arquivo que o script converte, ou `html` traz o conteúdo pronto.
- **Nunca**: dado pessoal de cliente; número sem fonte; promessa que não está no `.md`; cor ou logo que não estão no kit de marca.
