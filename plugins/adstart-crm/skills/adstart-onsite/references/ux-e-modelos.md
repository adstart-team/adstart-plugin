# UX de onsite em e-commerce e modelos de `draftConfig`

## Sumário

1. Regras de UX (e por que cada uma existe)
2. Modelo A: captura de lead com cupom
3. Modelo B: aviso de oferta (barra)
4. Modelo C: exit intent / recuperação de carrinho
5. Modelo D: aviso de frete
6. Copy: fórmulas por tipo

## 1. Regras de UX

| Regra | Por quê |
|---|---|
| **Um popup por página.** Antes de criar, veja no inventário o que está `published` com `locationMode: "all"` ou nas mesmas `pages`. | Dois popups no mesmo pageview competem, e o segundo costuma fechar a aba, não converter. Se precisar de dois, separe por página ou por dispositivo. |
| **Nunca no checkout**, pagamento ou confirmação de pedido. Carrinho só com `exit` (nunca `immediately`/`delay`). | Qualquer interrupção no checkout derruba a conversão da loja inteira, que vale mais que qualquer lead. |
| **Mobile não cobre o CTA de compra.** Avisos em `top`; captura em `center` com no máximo 3 campos e botão largo; nunca `bottom` em página de produto. | Muitas lojas fixam "Comprar" no rodapé do celular; um popup em `bottom` esconde o botão que paga a conta. |
| **Frequência sempre definida** (`frequencyCap`). Captura: 1 vez por 72 a 168 h. Exit: 1 por 12 a 24 h. Aviso: 1 por 24 h. | Sem cap, o popup reaparece a cada página. O visitante que fechou já disse não. |
| **Gatilho dá tempo de ver a loja.** Captura com `delay` 5 a 8 s (ou scroll, quando o backend confirmar o formato), nunca `immediately` na home. | Pedir email antes de a pessoa ver um produto é pedir sem oferecer nada. `immediately` fica para avisos curtos sem formulário. |
| **Consentimento no formulário.** `checkbox` com texto que diga o uso ("ofertas e novidades por email; cancele quando quiser") + `link` da política de privacidade. Um checkbox por canal quando houver telefone. `required: false` no checkbox de marketing. | LGPD: consentimento específico e informado. Sem ele o lead não pode entrar em campanha, e a audiência de boas-vindas nasce suja. |
| **O cupom do popup é o cupom do brief.** Mesmo código, valor, validade, mínimo e exclusões do email/WhatsApp da campanha. Cupom só no step `success`. | O cliente compara canais. Um cupom diferente, ou vencido, vira ticket e reclamação; a IA de atendimento precisa de uma base para ele (`adstart-knowledge-base-curator`). |
| **Agenda igual ao prazo.** `scheduleEndAt` no fim da validade da oferta. | Popup sem agenda sobrevive à oferta. |
| **Um CTA por step**, em verbo, na cor primária da marca. Links secundários como `link`. | Dois botões dividem o clique; o catálogo recomenda o mesmo. |
| **Fechar fácil.** Overlay translúcido, botão de fechar visível (`closeButton*`), sem `required: true` em campos que o cliente não precisa dar. | Popup difícil de fechar é penalizado pelo Google em mobile e irrita quem já é cliente. |
| **Sem prova ou promessa inventada.** Frete, prazo, troca, "mais vendido" só com dado do dossiê/site. | Regra do plugin: nada inventado. |
| **Suprimir quem já converteu** quando a plataforma permitir (hoje não há filtro por audiência no popup): compense com agenda curta e `frequencyCap` alto. | Popup de 1ª compra para cliente fiel desvaloriza a marca. |

## 2. Modelo A: captura de lead com cupom (`lead_capture` + `coupon_offer`)

Campos de criação: `deviceTarget: "both"`, `positionDesktop: "center"`, `positionMobile: "center"`, `triggerConfig: { type: "delay", value: 6, frequencyCap: { maxViews: 1, windowHours: 168 } }`, `locationMode: "all"` (ou `pattern` só em coleções), agenda = validade do cupom.

```json
{
  "style": { "width": "440px", "padding": "28px", "borderRadius": "12px", "backgroundColor": "#ffffff", "overlayColor": "#00000066", "contentAlignX": "left", "contentAlignY": "center" },
  "steps": [
    { "id": "form", "type": "form", "elements": [
      { "id": "brand", "type": "text", "variant": "caption", "content": "<p><strong>LOJA</strong></p>", "style": { "color": "#6b7280", "fontSize": "12px" } },
      { "id": "headline", "type": "text", "variant": "title", "content": "<p>10% na sua primeira compra</p>", "style": { "fontSize": "26px", "fontWeight": "700", "color": "#111827" } },
      { "id": "intro", "type": "text", "content": "<p>Deixe seu email e receba o cupom agora. Vale até 30/11 em todo o site.</p>" },
      { "id": "email", "type": "email", "label": "Email", "placeholder": "seu@email.com", "required": true },
      { "id": "consent", "type": "checkbox", "label": "Quero receber ofertas e novidades por email. Posso cancelar quando quiser.", "required": false },
      { "id": "privacy", "type": "link", "content": "Política de privacidade", "style": { "linkUrl": "https://www.loja.com.br/politica-de-privacidade", "linkOpenNewTab": "true", "fontSize": "12px" } },
      { "id": "cta", "type": "button", "content": "Quero meu cupom", "style": { "buttonFullWidth": "true", "backgroundColor": "#COR_PRIMARIA", "color": "#ffffff", "borderRadius": "8px", "padding": "14px" } }
    ] },
    { "id": "success", "type": "success", "elements": [
      { "id": "success-title", "type": "text", "variant": "title", "content": "<p>Seu cupom chegou</p>", "style": { "fontSize": "24px", "fontWeight": "700" } },
      { "id": "coupon", "type": "couponText", "content": "BEMVINDO10", "style": { "borderStyle": "dashed", "borderColor": "#e5e7eb", "copyButtonLabel": "Copiar" } },
      { "id": "success-body", "type": "text", "content": "<p>Use no carrinho até 30/11. Não cumulativo com outras promoções.</p>" }
    ] }
  ]
}
```

Variante com WhatsApp: acrescente `{ "id": "phone", "type": "phone", "label": "WhatsApp (opcional)", "required": false }` e um segundo checkbox (`whatsapp_consent`) com texto próprio. Em mobile, se ultrapassar 3 campos, deixe só email.

## 3. Modelo B: aviso de oferta (barra)

Sem captura: `positionDesktop: "topRight"` (ou `bottomRight`), `positionMobile: "top"`, `triggerConfig: { type: "immediately", frequencyCap: { maxViews: 1, windowHours: 24 } }`, `locationMode: "all"` ou `pattern` nas coleções da oferta, agenda = prazo. `style.width` 360 px, sem overlay escuro (`overlayColor: "#00000000"`).

Elementos: `text` título (`"Black Friday: até 40% off até domingo"`), `couponText` quando a oferta é por cupom (`"BF40"`), `button` com o destino (`style.linkUrl` não existe em `button`; use `link` estilizado como botão, ou `button` + `link` "Ver ofertas" → URL da coleção; confira o eco), `text` caption com regras ("em produtos selecionados").

## 4. Modelo C: exit intent / recuperação de carrinho

`locationMode: "specific"`, `pages: ["/carrinho"]` (confira o formato no eco), `triggerConfig: { type: "exit", frequencyCap: { maxViews: 1, windowHours: 12 } }`, `deviceTarget: "desktop"` (exit intent por mouse não existe em touch; para mobile use `inactivity` só depois de confirmar o formato) e `positionDesktop: "center"`.

Elementos: `text` título ("Seu carrinho ainda está aqui"), `text` objeção do dossiê (frete, troca, parcelamento: só o que a loja promete), `couponText` **apenas** se o brief tiver cupom de recuperação (desconto automático no exit ensina o cliente a abandonar; prefira frete ou prazo), `button` "Finalizar compra" e `link` "Falar no WhatsApp" quando a loja atende. Sem formulário: quem está no carrinho já é identificado ou será no checkout.

## 5. Modelo D: aviso de frete

`positionDesktop: "bottomRight"`, `positionMobile: "top"`, `triggerConfig: { type: "delay", value: 3, frequencyCap: { maxViews: 1, windowHours: 24 } }`, `locationMode: "pattern"` em produto/coleção ou `all`. Elementos: `text` ("Frete grátis acima de R$ 199 para todo o Brasil") e `link` ("Ver prazos" → página de entrega). Valor e condição vêm do dossiê (seção 10) ou do site, nunca de memória.

## 6. Copy

- Título: a promessa com número (`10% off`, `frete grátis acima de R$ 199`), até 7 palavras.
- Linha de apoio: o motivo e o prazo (`só até domingo`, `para a primeira compra`).
- CTA: verbo + ganho (`Quero meu cupom`, `Finalizar compra`, `Ver ofertas`). Nunca `Enviar`, `OK`, `Cadastrar`.
- Fechar: se houver texto de recusa, sem culpa (`Agora não`), nunca `Não quero desconto`.
- Consentimento: diga o canal, o conteúdo e que dá para cancelar. Uma frase.
- Voz da loja (`voz-<slug>.md`; sem ele, a seção "Voz" do kit de marca): tratamento, emoji ou não, formalidade, nome da loja em caption. Palavras proibidas: lead, oportunidade, ticket, conversão e as demais de `../../../shared/copywriting.md`, seção 8. Método completo (estrutura, prova, urgência, formatos) na seção "Popup e barra" do mesmo arquivo.
