# Extração: site, templates e avaliações

O que ler, em que ordem, o que anotar e o código das chamadas. Tudo aqui é leitura; nenhuma action.

## Sumário

1. Páginas do site e o que anotar em cada uma
2. Texto da loja versus texto da plataforma
3. Templates de email publicados (código projetado)
4. Templates de WhatsApp aprovados (código projetado)
5. Separar templates da loja de modelos da plataforma
6. Avaliações e voz do cliente
7. Ficha de anotação

## 1. Páginas do site

Leia com WebFetch (ou browser quando o site exigir JavaScript). Prioridade e o que cada página entrega:

| Ordem | Página | Como achar | O que anotar |
|---|---|---|---|
| 1 | Sobre / nossa história / quem somos | link no rodapé ou no menu; `/sobre`, `/quem-somos`, `/nossa-historia`, `/about` | a frase de identidade; pronome da loja ("a gente", "nós", "a <Loja>", "eu" do fundador); o que ela diz que a diferencia; palavras repetidas |
| 2 | Home | `websiteUrl` | títulos do hero e das seções (são a voz no modo "manchete"); CTAs dos banners (verbo + objeto? "Compre já"? "Conheça"?); presença de emoji e exclamação; como anuncia promoção e frete |
| 3 | Duas páginas de produto | pelo menu ou pelos links do hero; prefira um best-seller do catálogo | a descrição em prosa (não a ficha técnica): registro, tamanho das frases, como justifica o preço, termos da categoria, "como usar" |
| 4 | FAQ / ajuda / central de atendimento | `/faq`, `/ajuda`, `/duvidas`, `/atendimento` | tratamento ao responder ("você", "o cliente"), como explica regra chata (prazo, frete), assinatura ou nome do atendimento |
| 5 | Trocas e devoluções / entrega | `/trocas`, `/trocas-e-devolucoes`, `/politica-de-entrega`, `/frete` | como a loja fala de erro e de limite ("não aceitamos" versus "a gente não consegue"); promessas concretas (prazo, frete grátis); tom jurídico ou humano |
| 6 | Rodapé | em qualquer página | slogan, assinatura, redes, "fale com a gente" ou "SAC", razão social |

Pare em 5 a 6 páginas ou quando começarem a repetir. Se o site for só catálogo (descrições do fornecedor, sem "sobre", sem FAQ), anote "site sem texto próprio" e siga: é informação, não falha.

Sinais que valem anotar em qualquer página: palavras em caixa alta (fora de título de seção), número de exclamações por tela, emoji e quais, "você" versus "tu" versus "senhor(a)", gênero marcado ("bem-vinda", "cliente querida"), inglês misturado ("sale", "new in", "best seller": define o eixo vocabulário), menções a origem, processo, sustentabilidade, família, tempo de mercado.

## 2. Texto da loja versus texto da plataforma

Lojas em Shopify, VTEX, Nuvemshop, Tray, Loja Integrada e similares têm texto fixo da plataforma que não diz nada sobre a marca. Ignore:

- Botões e rótulos padrão: "Adicionar ao carrinho", "Comprar", "Minha conta", "Entrar", "Finalizar compra", "Calcular frete", "Ver mais", "Carregando".
- Avisos legais e de cookie, texto do checkout, mensagens de erro de formulário.
- Descrições de produto idênticas às do fabricante ou do fornecedor (ficha técnica em lista, sem prosa): mostram a categoria, não a voz.
- Textos em inglês de tema não traduzido.

Conta como voz da loja: tudo que alguém da loja escolheu escrever: hero, banners, "sobre", descrição em prosa, FAQ, política em linguagem própria, slogan, assinatura do atendimento.

## 3. Templates de email publicados

Uma chamada, projetada. `list_email_templates` não pagina e cada template traz `document` e `html` inteiros; sem projeção a resposta passa de 1 MB em contas com dezenas de templates.

```js
const r = await tools.call_tool({ capabilityId: "list_email_templates", input: {} });
const all = r.emailMessageTemplates || [];
const strip = s => (s || "").replace(/<style[\s\S]*?<\/style>/gi, " ").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const textOf = t => {
  // tenta extrair Heading/Text do document; cai para o html sem tags
  try {
    const d = typeof t.document === "string" ? JSON.parse(t.document) : t.document;
    const out = [];
    const walk = n => { if (!n) return; if (Array.isArray(n)) return n.forEach(walk);
      if (typeof n === "object") { if (n.type === "Heading" || n.type === "Text") { const v = n.data?.props?.text || n.props?.text; if (v) out.push(strip(v)); } Object.values(n).forEach(walk); } };
    walk(d);
    if (out.length) return out.join(" · ");
  } catch (e) {}
  return strip(t.html);
};
const pub = all.filter(t => t.status === "published")
  .sort((a, b) => String(b.updatedAt || b.createdAt || "").localeCompare(String(a.updatedAt || a.createdAt || "")))
  .slice(0, 10)
  .map(t => ({ id: t.id, name: t.name, subject: t.subject, preheader: t.preheader, text: textOf(t).slice(0, 300) }));
return { total: all.length, published: all.filter(t => t.status === "published").length, sample: pub };
```

O shape do `document` varia (templates feitos no editor visual versus pelo builder do MCP); o `walk` acima é melhor esforço e cai para o `html` sem tags. Se `text` vier vazio para todos, repita a chamada devolvendo `strip(t.html).slice(0, 300)` direto. Se não houver nenhum `published`, use os `draft` mais recentes com a ressalva de que nunca foram enviados.

Anote de cada template da loja: assunto (tamanho, caixa, emoji, número), preheader, tratamento no corpo, assinatura, formato de preço e desconto, palavras da marca, exclamações.

## 4. Templates de WhatsApp aprovados

```js
const r = await tools.call_tool({ capabilityId: "list_whatsapp_templates", input: {} });
const all = r.whatsappMessageTemplates || [];
const byStatus = {}; for (const t of all) byStatus[t.templateStatus] = (byStatus[t.templateStatus] || 0) + 1;
const ok = all.filter(t => t.templateStatus === "approved")
  .map(t => ({ id: t.id, name: t.name, category: t.templateCategory || t.category, body: (t.body || "").slice(0, 300), buttons: (t.buttons || []).map(b => b.text), vars: (t.bodyVariables || []).map(v => v.type) }));
return { total: all.length, byStatus, approved: ok.slice(0, 15) };
```

Anote: primeira linha (a loja aparece? com nome de pessoa?), tratamento, emoji, exclamação, pergunta ou botão, texto do botão, saída honesta, assinatura. Templates `pending` e `rejected` não entram como voz (não foram enviados), mas um `rejected` com caixa alta ou "!!!" é um sinal do que a loja tentou e vale uma linha na seção 10 do guia.

## 5. Separar templates da loja de modelos da plataforma

Toda conta tem modelos padrão da plataforma e acumula testes. Exclua da amostra (e conte na seção 10 do guia) o que tiver qualquer um destes sinais:

| Sinal | Exemplo |
|---|---|
| Nome com "Teste", "Test", "E2E", "Modelo", "Padrão", "Template", "Exemplo", "Copy of" | `Template padrão - Carrinho`, `E2E welcome` |
| Placeholder nomeado fora do contrato do MCP | `{{nome_loja}}`, `{{cupom_valor}}`, `{{store_name}}` |
| Assunto ou body em inglês numa loja brasileira | `Your cart is waiting` |
| Texto que serve para qualquer loja (sem nome de produto, categoria, cidade, promessa própria) | "Olá! Temos novidades para você. Confira!" |
| Imagem `placehold.co` ou link `example.com` no html | — |
| Criado pela própria skill de email nesta sessão | nome no padrão `<Loja> \| <Objetivo> \| ...` de hoje |

O que sobrar é a amostra da loja. Com zero templates da loja, registre "nenhum template da loja publicado" e a voz vem do site e do usuário.

## 6. Avaliações e voz do cliente

Se `voz-do-cliente-<slug>.md` existir, leia as partes (b) e (c): objeções por arquétipo e frases de prova social. De lá saem as **palavras do cliente** por tema e as **promessas confirmadas**. Não refaça a classificação; a `adstart-voice-of-customer` já fez.

Se o usuário fornecer avaliações (CSV ou texto), leia à mão 20 a 30 de 5 estrelas e 10 de 1 a 3 estrelas, e anote:

- As expressões de elogio mais repetidas ("chegou rapidinho", "cheiro de café de verdade", "atendimento humano"): vocabulário do cliente e matéria-prima para prova social.
- Como o cliente chama o produto e a loja (apelidos, diminutivos, nome da categoria).
- Nas negativas: o que a loja prometeu e não cumpriu, e se houve resposta da loja (muitas plataformas mostram a resposta pública): a resposta é evidência direta de como a marca pede desculpa.

Privacidade: nenhum nome completo, email, telefone, CPF ou número de pedido vai para o guia. Avaliação pública pode ser citada por primeiro nome e cidade; exportação privada, anonimizada ("cliente de SP, 5 estrelas, out/2026").

## 7. Ficha de anotação

Preencha enquanto lê; é o que vira a seção 10 do guia:

```
Fonte · página ou template · o que mostrou · implica em (traço / eixo / seção do guia)
site · /sobre · "a gente torra toda terça, direto do produtor" · pronome "a gente"; traço Direta; vocabulário "torra", "produtor"
site · /produto/lote-minas · descrição em prosa, 4 frases curtas, "coado ou espresso?" · energia 3; Curiosa; termo "coado" sem explicação
email · "Casa Verde | Semana do café | abertura" · assunto "15% off na Semana do Café", 1 exclamação no fim, assinatura "Equipe Casa Verde" · formato "15% off"; energia 3-4; assinatura email
whatsapp · casaverde_carrinho_e2 · "Oi, {{1}}! Ana, da Casa Verde." · assinatura com pessoa (confirmar); proximidade 4
avaliações · 24 de 5★ · "chegou rapidinho" (9×), "cheiro de café de verdade" (6×) · palavras do cliente; prova social
avaliações · 8 de 1-3★ · atraso de entrega (5×); resposta da loja: "Pedimos desculpas pelo transtorno" · erro: a loja hoje responde em tom jurídico; propor "a gente errou"
```
