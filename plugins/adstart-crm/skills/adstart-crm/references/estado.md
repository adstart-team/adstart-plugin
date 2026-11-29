# Arquivo de estado: `crm-estado-<slug>.md`

O estado é a memória do CRM da loja entre sessões. Sem ele, a próxima conversa começa perguntando "qual o id do email de carrinho?" e "já tem dossiê?". Com ele, o orquestrador retoma do "Próximo passo" em um minuto. Há um estado por loja: quem atua em mais de uma tem um `crm-estado-<slug>.md` para cada, e o índice delas é o registro `adstart-lojas.md` (`../../shared/lojas.md`). Fica na pasta de trabalho, ao lado do dossiê e dos briefs; só o orquestrador escreve nele (as skills irmãs escrevem nos próprios artefatos, e o orquestrador copia o que importa para cá).

## Regras de atualização

1. **Escreva depois de cada skill**, não no fim da cadeia. Um id criado e não registrado é um id perdido se a sessão cair.
2. **Nunca apague histórico**: decisões e campanhas antigas ficam; mude o status, acrescente a data. O arquivo cresce devagar (uma loja com um ano de CRM tem 2 a 4 páginas).
3. **Toda resposta do usuário vira linha em "Decisões aprovadas"** com data e quem decidiu, para que nenhuma skill pergunte de novo. Inclui margem, cupons, consentimento por canal, links, imagens, tom.
4. **Pendência tem dono e lugar**: "você, na interface da Adstart", "você, na plataforma de e-commerce", "Meta", "orquestrador, próxima sessão", "time de compras". Pendência sem dono não entra.
5. **Ids com tipo e nome**: `email emt_xxx "Casa Verde | Carrinho | E1"`; nunca um id solto.
6. **Datas em `dd/mm/aaaa`**; horário só quando importar (agendamento).
7. **"Próximo passo" é uma linha só**, imperativa, com a skill: é o que o orquestrador lê primeiro ao retomar.
8. Ao retomar uma sessão, antes de seguir, confira os status que podem ter mudado fora (email publicado? WhatsApp aprovado? campanha ativada na interface?) com uma leitura projetada (`list_email_templates`, `get_whatsapp_template`, `list_message_campaigns` com `statuses` explícitos) e atualize.

## Template

```markdown
# Estado do CRM: <Nome da loja>

business `<id>` · slug `<slug>` · site <url> · atualizado em <dd/mm/aaaa> por adstart-crm · modo atual: <setup | importar | campanha | always-on | review | peça | nenhum> · perfil: <experiente | iniciante | não informado> (<por quê, em meia linha: "trouxe estratégia e segmentos do Klaviyo">)

## Próximo passo
<uma linha: o que fazer, com a skill; ex.: "Portão 3: usuário revisa os 3 emails na interface e publica; depois adstart-journey-builder monta Carrinho e 2ª compra">

## Portões
| Portão | Status | Data | Observação |
|---|---|---|---|
| 1 Diagnóstico | aprovado / pendente / não se aplica | dd/mm/aaaa | oportunidades escolhidas: #1, #2, #4 |
| 2 Plano | | | |
| 3 Peças | | | conferência de voz: ok / n divergências corrigidas |
| 4 Ativação | | | campanhas ativadas: ... |

## Arquivos da loja
| Arquivo | Produzido por | Data | Validade / observação |
|---|---|---|---|
| dossie-<slug>.md | adstart-business-360 (calculado) ou adstart-crm-import (declarado) | dd/mm/aaaa | calculado: refazer após 30 dias (dd/mm/aaaa); declarado: vale até a loja mudar; completar com business-360 oferecido em dd/mm |
| importacao-<slug>.md | adstart-crm-import | dd/mm/aaaa | material: <fontes>; inferências a confirmar: n |
| audiencias-<slug>.md | adstart-audience-explorer | | |
| catalogo-<slug>.md | adstart-catalog-intel | | feed: usável / parcial / inutilizável |
| voz-do-cliente-<slug>.md | adstart-voice-of-customer | | |
| voz-<slug>.md | adstart-brand-voice | | vale até a marca mudar; perguntas abertas: n |
| estrategia-<slug>.md | adstart-crm-strategy, ou adstart-crm-import (importado de <fonte>) | | período: T1 2027 |
| calendario-<slug>.md | adstart-campaign-calendar | | período |
| ofertas-<slug>.md | adstart-offer-policy | | margem informada: sim / não (tetos padrão) |
| adstart-brand-kit-<slug>.md | adstart-email-template | | |
| plano-<slug>.json + plano-<slug>.html | orquestrador (render_plano.py) | | regerados a cada portão (2: plano; 3: prévias reais e status; 4: respostas e ativação) |
| brief-<slug>-<campanha>.md | adstart-campaign-calendar / orquestrador | | campanha, data |
| review-<slug>-<periodo>.md | adstart-campaign-review | | |
| adstart-crm-workspace/<slug>/ | business-360, review | | CSVs e analysis.json |

## Decisões aprovadas
| Data | Decisão | Quem | Onde está registrada |
|---|---|---|---|
| dd/mm/aaaa | margem bruta média 42%, mínima 20% | <nome> | ofertas-<slug>.md |
| dd/mm/aaaa | cupom VOLTA15-NOV26, 15%, até 30/11, mínimo R$ 150 | <nome> | brief-<slug>-reativacao.md |
| dd/mm/aaaa | WhatsApp só para Em risco de alto valor e carrinho; sem SMS | <nome> | estrategia-<slug>.md |
| dd/mm/aaaa | voz: tratamento "você", sem emoji, assinatura "Ana, da Casa Verde" (pessoa real) | <nome> | voz-<slug>.md |
| dd/mm/aaaa | ordem de ativação: pós-compra, carrinho, 2ª compra | <nome> | estrategia-<slug>.md |

## Audiências
| Nome | id | customersCount (data) | Usada em | Status |
|---|---|---|---|---|
| <Loja> \| Em risco \| alto valor ≥ R$ 500 | aud_xxx | 412 (dd/mm) | Reativação | READY |

## Peças
| Canal | Nome | id | Brief | Status | Pendência |
|---|---|---|---|---|---|
| email | <Loja> \| Carrinho \| E1 | emt_xxx | brief-<slug>-carrinho.md | draft | publicar na interface |
| whatsapp | <loja>_carrinho_e2_2026_10 | wa_xxx | brief-<slug>-carrinho.md | pending (Meta) | aguardar aprovação |
| sms | | | | | |
| push | | | | | |
| popup | <Loja> \| Captura cupom 10% \| sempre | pop_xxx | brief-<slug>-boas-vindas.md | draft | publicar (publish_onsite_popup) a pedido |

## Campanhas
| Nome | id | Gatilho / agendamento | Audiência | Peças | Status | Review em |
|---|---|---|---|---|---|---|
| <Loja> \| Carrinho abandonado \| 1h email, 24h WhatsApp | mc_xxx | cart · continuous | — | emt_xxx, wa_xxx | in-edition | dd/mm/aaaa |

## Pendências
| Pendência | Dono | Onde | Desde | Bloqueia |
|---|---|---|---|---|
| publicar emt_xxx | você | interface da Adstart, Templates | dd/mm | ativação de mc_xxx |
| aprovação do template wa_xxx | Meta | — | dd/mm | ativação de mc_xxx |
| criar cupom VOLTA15-NOV26 | você | plataforma de e-commerce | dd/mm | disparo da reativação |
| conectar GA4 | você | Adstart, Integrações | dd/mm | receita por canal no review |
| corrigir feed (12 itens sem imagem) | você | plataforma de e-commerce | dd/mm | vitrine nos emails |

## Limitações já avisadas
<lista do que o orquestrador já disse ao usuário que o MCP não faz, com data, para não repetir em toda sessão>

## Histórico
### dd/mm/aaaa · <modo> · <uma linha do que aconteceu>
<o bloco do relatório final daquela rodada, colado>
```

## Como as seções são preenchidas ao longo da cadeia

| Momento | O que entra no estado |
|---|---|
| Início da sessão | cabeçalho, inventário de "Arquivos da loja" com datas, "Limitações já avisadas" |
| Depois de crm-import | perfil no cabeçalho; "Arquivos" com origem "importado de <fonte>" ou "declarado"; decisões que o material já traz em "Decisões aprovadas" com a fonte; inferências a confirmar em "Pendências" (dono: você, responder aqui) |
| Depois de business-360 / explorer / catalog / voice | linhas em "Arquivos"; dossiê com data de validade |
| Portão 1 aprovado | "Portões" linha 1; oportunidades escolhidas em "Decisões aprovadas" |
| Depois de strategy / calendar / offer | "Arquivos"; período; margem informada ou não |
| Portão 2 aprovado | "Portões" linha 2; margem, cupons, canais, ordem de ativação em "Decisões"; briefs listados |
| Depois de audience-builder | "Audiências" com id e customersCount |
| Depois de brand-voice | "Arquivos" (voz-<slug>.md) e as perguntas abertas do guia como pendências com dono "você, responder aqui" |
| Depois de cada skill de peça | "Peças" com id, brief e pendência (publicar, aprovar, mídia) |
| Portão 3 aprovado | "Portões" linha 3 com o resultado da conferência de voz; ajustes pedidos e respostas sobre a voz em "Decisões" |
| Depois de journey-builder | "Campanhas" com id, grafo resumido, status in-edition, data do review |
| Portão 4 | "Portões" linha 4 com as campanhas ativadas (ou "aguardando pedido") |
| Depois de campaign-review | "Arquivos" (review); metas revisadas em "Decisões"; ajustes como pendências com skill dona |
| Depois de knowledge-base-curator | ids das bases de promoção em "Peças" (linha `base`) ou "Decisões" |
| Fim de qualquer modo | "Histórico" com o relatório; "Próximo passo" |

## O que não vai para o estado

- Dados de cliente (nome, email, telefone): o estado circula entre pessoas; ids de audiência bastam.
- Tabelas inteiras do dossiê ou do review: referência ao arquivo, não cópia.
- O JSON dos filtros de audiência ou o document dos emails: ficam nos próprios artefatos (`audiencias-<slug>.md`, brief) e na plataforma.
