# adstart-crm

Plugin para que um cliente da Adstart monte e opere o CRM da loja ponta a ponta com o mínimo de esforço, olhando a operação inteira (pedidos, clientes, produtos, estoque, navegação, campanhas, atendimento) como uma gestora sênior de CRM de e-commerce faria. Tudo passa pelo MCP da Adstart (`list_businesses`, `search`, `get_schema`, `execute` em Code Mode).

A partir da versão 1.3.3, o plugin traz **uma skill só**, `adstart`, no lugar das 22 skills e da pasta `shared/` das versões anteriores. A skill é autocontida: a `SKILL.md` diz como começar, as regras e onde está cada assunto, e o detalhe fica em `references/`, lido sob demanda conforme o pedido.

## Estrutura

```
adstart-crm/
├── README.md                 # este arquivo
├── INSTALL.md                # como instalar no Claude e no ChatGPT/Codex
├── LICENSE
├── plugin.json               # manifesto para o diretório (com a extensão com.openai)
├── .claude-plugin/           # manifesto e ícone do Claude
├── .codex-plugin/            # manifesto do Codex/ChatGPT
├── .mcp.json                 # MCP da Adstart (https://mcp.adstart.cloud/mcp) para o Claude Code e o Codex
├── mcp.json                  # MCP da Adstart com login OAuth, para o pacote do diretório
├── mcp.openai.json           # MCP com o cliente OAuth da OpenAI, para o pacote do diretório público da OpenAI
├── assets/icon.png
└── skills/
    └── adstart/
        ├── SKILL.md              # regras, começo de cada conversa, mapa de assuntos, entregas
        ├── references/           # um arquivo por assunto (ver abaixo)
        ├── scripts/
        │   ├── contexto_docx.py      # gera o contexto-da-loja.docx
        │   ├── montar_plano.py       # gera o plano-{loja}.html interativo
        │   └── validate_document.py  # pré-voo dos templates de email
        └── assets/
            ├── plano.html            # template da página do plano
            └── plano-exemplo.json    # exemplo de entrada do plano
```

## O que a skill cobre

| Assunto | Referência |
|---|---|
| Contexto da loja (primeira conversa, material de outra ferramenta) | `contexto.md` |
| Estratégia, metas, quais automações ligar, cadeia de pedidos amplos | `estrategia.md` |
| Calendário comercial, briefs, ofertas, cupons, frequência | `calendario-e-ofertas.md` |
| Audiências, segmentos, RFM nativo | `audiencias.md` |
| Automações e campanhas multicanal | `jornadas.md` |
| Email (com exemplos de boas-vindas, navegação e promoção) | `email.md`, `email-exemplo-*.json` |
| WhatsApp, SMS, push do site e do app | `whatsapp-sms-push.md` |
| Popups e peças no site | `onsite.md` |
| Tom de voz e copy | `voz-e-copy.md` |
| Catálogo, mais vendidos, estoque, CDP | `catalogo-e-cdp.md` |
| Atendimento: conversas, CSAT, QA, motivos, respostas prontas | `atendimento.md` |
| Bases de conhecimento da IA e voz do cliente | `bases-de-conhecimento.md` |
| Diagnóstico, vendas, recompra, coortes, resultado de campanhas, A/B, atribuição | `analises.md` |
| Várias lojas (agência ou grupo), auditoria, relatório executivo | `carteira.md` |
| Plano interativo em HTML com prévia das peças | `plano-html.md` |
| Uso do MCP, exportações, leitura de CSV, limites | `mcp.md` |

## Como funciona

- **Contexto primeiro.** Toda conversa começa pelo contexto da loja: o arquivo `contexto-da-loja` do projeto ou, se não houver, um contexto montado pela skill a partir do site e da Adstart, entregue como `contexto-da-loja.docx` para o usuário salvar no projeto.
- **Uma loja por vez.** O `businessId` vem do contexto ou de `list_businesses`; dados de lojas diferentes nunca se misturam, exceto em pedidos de carteira.
- **Pedidos amplos em portões.** "Monta meu CRM" segue diagnóstico → estratégia → calendário e oferta → audiências → peças → automação → review, parando em quatro portões de aprovação: plano, oferta e regras, peças, criação na Adstart. A partir do portão 2 o plano vai também como página HTML interativa na marca da loja.
- **Nada vai ao ar pela skill.** Toda alteração na Adstart exige pedido e confirmação e nasce como rascunho ou `in-edition`. Ativar campanha, publicar email ou popup e enviar disparo ficam sempre com o usuário, na interface da Adstart. A única exceção é o template de WhatsApp, que vai para aprovação da Meta ao ser criado (aprovação não é envio).
- **Dados pessoais protegidos.** A skill trabalha com contagens e agregados; nome, email, telefone e CPF não voltam para a conversa.

## Quem já roda CRM

Não precisa do caminho inteiro: diga na primeira mensagem que já opera CRM (ou de qual ferramenta está vindo) e traga o material que tiver. A skill aproveita esse material para montar o contexto, consulta na Adstart o que já existe (automações, campanhas, audiências, templates) antes de propor algo, e não recria o que já roda. Para uma peça só ("escreve um email de carrinho abandonado"), ela vai direto à peça, sem estratégia.

## Pré-requisitos

- MCP da Adstart conectado com o login de quem usa (ver `INSTALL.md`).
- Python 3 para os scripts (`contexto_docx.py`, `montar_plano.py`, `validate_document.py`). Sem execução de código, a skill entrega o conteúdo na conversa e as análises ficam no modo leve, com o que o MCP agrega.
- Acesso web para montar o contexto e a voz da loja a partir do site.
