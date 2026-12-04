# Como instalar o adstart-crm

O plugin traz a skill `adstart` (com as referências, scripts e assets dela) e o MCP da Adstart. O mesmo plugin serve para o Claude e para o ChatGPT/Codex. Depois de instalar, diga "oi" ou "monta meu CRM". Na primeira conversa a skill identifica a loja pelas lojas que o seu acesso libera (`list_businesses`), monta o contexto da loja pelo site e pela Adstart e entrega o arquivo `contexto-da-loja.docx` para você salvar no projeto; nas conversas seguintes ela parte desse arquivo.

## 1. O MCP da Adstart

A skill lê e cria coisas na Adstart pelo MCP, em `https://mcp.adstart.cloud/mcp`. O acesso é sempre por login OAuth com a sua conta da Adstart: cada pessoa entra com o próprio login e só enxerga as lojas que ele libera. Sem o MCP conectado a skill carrega, mas não tem de onde ler.

**Claude Code.** O MCP já vem no plugin, em `.mcp.json`. Depois de instalar, rode `/mcp`, escolha `plugin:adstart-crm:adstart` e faça login no navegador. O login vale para as próximas sessões. Se você já tinha um MCP `adstart` adicionado à mão, remova com `claude mcp remove adstart` para não ficar com duas conexões.

**Codex.** O plugin declara o servidor `adstart` em `mcp.json`. Depois de instalar, abra uma conversa nova, confira a conexão em `/mcp` no terminal ou nas configurações do app e faça login com a sua conta da Adstart.

**Claude e ChatGPT no navegador e no app.** O MCP entra como conector, nas configurações de conectores de cada um, com a mesma URL e o mesmo login.

A skill cita as ferramentas pelo nome curto (`list_businesses`, `search`, `get_schema`, `execute`), então funciona em qualquer uma dessas formas de conexão.

## 2. Claude

**Pela organização.** Quando o plugin está publicado na biblioteca de plugins da sua organização no Claude, instale por lá: ele aparece na lista de plugins da organização como Adstart CRM.

**Pelo GitHub.** O repositório `adstart-team/adstart-plugin` é um marketplace que o Claude Code lê direto:

```bash
claude plugin marketplace add adstart-team/adstart-plugin
```

```bash
claude plugin install adstart-crm@adstart
```

Para receber versões novas: `claude plugin marketplace update adstart`.

A skill entra com o prefixo do plugin: `adstart-crm:adstart`.

## 3. ChatGPT e Codex

O mesmo repositório é um marketplace para o Codex e para o app do ChatGPT. Clone e adicione a pasta:

```bash
git clone https://github.com/adstart-team/adstart-plugin.git
```

```bash
codex plugin marketplace add ./adstart-plugin
```

```bash
codex plugin add adstart-crm@adstart
```

No app do ChatGPT para computador, reinicie o app, abra Plugins, escolha a fonte Adstart e instale o Adstart CRM.

Para liberar o plugin para o workspace inteiro (só quem é admin do workspace): no ChatGPT, abra Plugins, entre em Personal, abra o menu de três pontos do plugin, escolha Publish e marque os papéis que terão acesso.

O envio ao [diretório público da OpenAI](https://platform.openai.com/plugins) usa um pacote próprio, montado fora deste repositório, com o `mcp.json` que declara o cliente OAuth da OpenAI. O marketplace local lê o `mcp.json` do repositório.

## 4. Em outros agentes

Qualquer agente que leia skills no formato Agent Skills (uma pasta com `SKILL.md`) usa o plugin: copie a pasta `plugins/adstart-crm/skills/adstart/` inteira. Ela é autocontida, não depende de nenhuma outra pasta do plugin.

## Pré-requisitos

- MCP da Adstart conectado com o seu login.
- Python 3 para os scripts (`contexto_docx.py`, `montar_plano.py`, `validate_document.py`), só com a biblioteca padrão. Em ambientes sem execução de código, a skill entrega o conteúdo na conversa e as análises ficam limitadas ao que o MCP agrega.
- Acesso web para montar o contexto e a voz da loja a partir do site.

## Regras

A skill só cria ou altera algo na Adstart com pedido e confirmação, sempre em rascunho (`in-edition`). Ela nunca ativa campanha, publica email ou popup nem envia disparo: colocar no ar fica com você, na interface da Adstart. A única exceção é o template de WhatsApp, que vai para aprovação da Meta ao ser criado.
