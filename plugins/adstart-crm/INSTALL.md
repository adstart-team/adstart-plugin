# Como instalar o adstart-crm

O plugin traz as 22 skills, as referências de `shared/` e o MCP da Adstart. O mesmo plugin serve para o Claude e para o ChatGPT/Codex. Depois de instalar, escreva `monta meu CRM` e aprove o primeiro portão. Na primeira vez a skill lista as lojas que o seu acesso libera, pergunta em qual ou quais você atua e salva a resposta em `adstart-lojas.md`, na pasta de trabalho; para mudar, diga "troca para a loja X" ou "adiciona a loja Y".

## 1. O MCP da Adstart

As skills leem e criam coisas na Adstart pelo MCP, em `https://mcp.adstart.cloud/mcp`. O acesso é sempre por login OAuth com a sua conta da Adstart: cada pessoa entra com o próprio login e só enxerga as lojas que ele libera. Sem o MCP conectado as skills carregam, mas não têm de onde ler.

**Claude Code.** O MCP já vem no plugin, em `.mcp.json`. Depois de instalar, rode `/mcp`, escolha `plugin:adstart-crm:adstart` e faça login no navegador. O login vale para as próximas sessões. Se você já tinha um MCP `adstart` adicionado à mão, remova com `claude mcp remove adstart` para não ficar com duas conexões.

**Codex.** Adicione o MCP; o Codex detecta o OAuth e abre o login no navegador na hora:

```bash
codex mcp add adstart --url https://mcp.adstart.cloud/mcp
```

Para refazer o login depois: `codex mcp login adstart`.

**Claude e ChatGPT no navegador e no app.** O MCP entra como conector, nas configurações de conectores de cada um, com a mesma URL e o mesmo login.

As skills citam as ferramentas pelo nome curto (`list_businesses`, `search`, `get_schema`, `execute`), então funcionam em qualquer uma dessas formas de conexão.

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

As skills entram com o prefixo do plugin: `adstart-crm:adstart-crm`, `adstart-crm:adstart-business-360` e assim por diante. Para testar sem instalar, a partir de um clone do repositório:

```bash
git clone https://github.com/adstart-team/adstart-plugin.git
```

```bash
claude --plugin-dir ./adstart-plugin/plugins/adstart-crm
```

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

## 4. Em outros agentes

Qualquer agente que leia skills no formato Agent Skills (uma pasta com `SKILL.md`) usa o plugin: copie `plugins/adstart-crm/skills/` e `plugins/adstart-crm/shared/` mantendo as duas pastas lado a lado, porque cada skill lê `../../shared/`.

## Pré-requisitos

- MCP da Adstart conectado com o seu login.
- Python 3 para os scripts (`analyze_store.py`, `analyze_performance.py`, `analyze_tickets.py`, `validate_document.py`). Em ambientes sem execução de código, as skills que calculam localmente (dossiê, performance, atendimento) ficam limitadas ao que o MCP agrega.
- Acesso web para montar o kit de marca e o guia de voz a partir do site da loja.

## Regras que valem para todas

Skills das camadas entender, decidir e aprender nunca executam actions do MCP (a curadoria de base cria bases só a pedido); as de produzir só com pedido explícito, sempre como rascunho; só `adstart-journey-builder` cria campanhas e nunca ativa sem pedido.
