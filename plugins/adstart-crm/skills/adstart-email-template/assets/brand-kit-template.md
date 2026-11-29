# Kit de marca: <Nome da loja>

Salve como `adstart-brand-kit-<slug>.md` na pasta de trabalho atual. Preencha com o que o usuário disse primeiro; depois o site (`websiteUrl`) ou o design system, depois os templates publicados, depois as fotos do feed. Quando divergirem, o de cima vence. Marque o que foi inferido com `(inferido)` para o usuário poder corrigir. Seções que não se aplicam à loja (endereço físico, trocas, destaque) ficam como "não se aplica"; não invente.

## Identidade

- **Loja**: Nome · businessId · site
- **O que vende, para quem**: uma frase
- **Logo (URL pública, PNG ou JPG, nunca SVG)**: https://... · conferido em dd/mm (a URL devolve imagem) · fundo claro/escuro · largura sugerida no email: 140
- **Logo alternativo para fundo escuro**: https://... (se houver)

## Cores (hex)

| Papel | Hex | Uso no email |
|---|---|---|
| Primária | `#` | botão principal, borda do cupom, ícones sociais, links |
| Destaque | `#` ou "não se aplica" | no máximo um elemento por email (opcional) |
| Fundo | `#FFFFFF` | canvas |
| Fundo suave | `#` | faixas de seção, container do cupom |
| Texto | `#` | títulos e corpo |
| Texto secundário | `#` | regras, rodapé |
| Linha | `#` | Divider |

Par de contraste conferido: texto branco sobre primária = __:1 (precisa ≥ 4,5).

## Tipografia

- **Fonte do site** (títulos / corpo): ex. "Manrope" / "Inter" (fonte: CSS do site, `font-family` do `body` e dos `h1`)
- **Pilha no email** (`fontFamily` de Heading e Text): a fonte do site primeiro, depois uma web-safe da mesma família; ex. `Manrope, Helvetica, Arial, sans-serif` ou `Playfair Display, Georgia, serif`. Clientes que não carregam a fonte caem no fallback, mas Apple Mail e iOS mostram a da marca.
- **Família**: grotesca (Helvetica/Arial) · humanista (Verdana/Trebuchet) · geométrica (Arial) · serifada (Georgia) · a escolha do fallback segue a família, não o nome
- **Peso e caixa dos títulos**: bold / extrabold · caixa normal / alta (como no site)

## Forma

- Botões: `pill` / `rounded` / `rectangle` (como no site)
- Alinhamento padrão: centralizado / à esquerda
- Fotos: fundo branco / ambientadas / escuras → grade de produtos preferida: two-columns / three-columns

## Voz

- Guia completo: `voz-<slug>.md` (dd/mm/aaaa, por `adstart-brand-voice`, formato em `shared/brand-voice.md`). Quando ele existe, esta seção só aponta para ele e as peças leem de lá.
- Sem o guia, o mínimo para a primeira peça (mesma ordem de autoridade; marque `(inferido)`):
  - Tratamento: você / tu · "Oi" ou "Olá" · gênero: neutro / feminino / masculino / pelo nome
  - Proximidade, energia e vocabulário de 1 a 5 (`shared/brand-voice.md`, seção 3)
  - Emoji: não / sim (quais, onde) · Exclamação: nunca / 1 por peça
  - Palavras da marca que aparecem no site: ... · Palavras a evitar: ...
  - Assinatura: email "Equipe <Loja>" / "<Nome>, da <Loja>" · WhatsApp e atendimento: "<Nome>, da <Loja>"

## Links fixos

- Home: https://...
- Ajuda / atendimento: https://... · WhatsApp: https://wa.me/...
- Trocas e devoluções: https://... (se existir)
- Minha conta: https://...
- Redes: instagram https://... · tiktok https://... · (só as que existem)

## Rodapé (só o que o site ou o usuário informam)

- Razão social e CNPJ
- Endereço (se houver loja física ou o site mostrar)
- Canal de atendimento e horário

## Referências de voz (de templates publicados)

- "<assunto 1>" · "<preheader 1>"
- "<assunto 2>" · "<preheader 2>"
