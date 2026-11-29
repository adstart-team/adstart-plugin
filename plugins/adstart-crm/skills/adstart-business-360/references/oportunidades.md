# Oportunidades: fórmulas, premissas e ranking

A seção 11 do dossiê é a razão de o dossiê existir. Cada linha responde: **quem** (segmento ou alvo), **quantos**, **quanto vale**, **sob que premissa**, **quanto custa fazer** e **qual skill executa**. O script calcula a primeira versão com as premissas padrão (`ASSUMPTIONS` em `scripts/analyze_store.py`); você ajusta com o que sabe da loja e reordena quando o contexto manda.

## Fórmulas (como o script calcula)

| Oportunidade | Fórmula | Premissa padrão |
|---|---|---|
| Jornada de 2ª compra para Novos | Novos × conversão × ticket dos Novos | conversão 8% |
| Reativar Em risco | (Em risco − alto valor) × conversão × ticket do segmento | conversão 5% |
| Resgate pessoal de alto valor Em risco | high_value_at_risk × conversão × ticket deles | conversão 15% (contato humano) |
| Reativação única + sunset de Hibernando | Hibernando × conversão × ticket do segmento | conversão 2% |
| Programa VIP para Campeões | Campeões × gasto histórico médio × uplift | uplift 10% |
| Reposição no ciclo para Fiéis | Fiéis × conversão × ticket | conversão 10% |
| Boas-vindas para Leads | Leads × conversão × ticket geral | conversão 3% |
| Cross-sell por afinidade | Σ pares top 5, nas duas direções: (comprou A e não B) × confiança(A→B) × captura × preço de B | captura 25% da confiança natural |
| Carrinho abandonado | (adições ao carrinho − compras) × recuperação × ticket | recuperação 10% das sessões |
| Repor ruptura com demanda | Σ SKUs: unidades/dia (janela) × 30 dias × preço | 30 dias de venda perdida |
| Desovar parados | Σ saldo × preço de feed | é caixa parado, não receita incremental: fica na tabela com essa nota |
| Pico sazonal | receita média do mês de pico × uplift do CRM | 5% |
| Objeção mais frequente | sem estimativa (efeito indireto) | fica por último |

As conversões padrão são conservadoras para e-commerce brasileiro com email + WhatsApp. Quando o usuário tem histórico (uma reativação passada converteu 3%), troque e registre: "conversão 3%, histórico da campanha X de maio/2026".

## Ajustes que você faz por cima do script

1. **Margem**: se o usuário informou margem bruta, converta receita potencial em margem potencial numa coluna extra; uma reativação com 20% de cupom em margem de 35% vale metade do que parece.
2. **Capacidade**: contato pessoal para alto valor Em risco só vale se houver gente para ligar; acima de ~200 clientes, vira WhatsApp com template, e a conversão cai para a de Em risco.
3. **Contexto de calendário**: ruptura no produto-herói a 30 dias de uma data ★★★ sobe para o topo; reativação de Hibernando em plena Black Friday desce (vão receber promoção de qualquer jeito).
4. **Entregabilidade**: bounce > 2% ou reclamação > 0,1% nas campanhas recentes coloca "limpeza e sunset" antes de qualquer reativação em massa; sem isso a reativação derruba a base inteira.
5. **Rastreamento**: carrinho abandonado só entra se `tracking_captures_cart` for verdadeiro; senão a oportunidade é "ativar o SDK de carrinho" (esforço técnico, sem receita direta).
6. **Base de teste ou vazia**: nenhuma oportunidade de receita; a lista vira o que precisa ser integrado (pedidos, estoque, GA4, SDK), em ordem do que destrava mais análises.

## Esforço

- **Baixo**: uma audiência e um template de email (reativação, hibernando, cross-sell por bloco de produtos).
- **Médio**: jornada com 2 a 4 nós e espera, ou programa com regra (2ª compra, reposição, VIP).
- **Alto**: depende de outro time (compras para ruptura, tecnologia para SDK/GA4, integração de categorias).

## Como escrever o parágrafo de cada oportunidade do top 5

Quatro frases: o dado que a sustenta (com o número), a premissa, o primeiro passo concreto (audiência X com filtro Y, email com ângulo Z, janela de W dias) e a skill. Exemplo:

> **Reativar Em risco (R$ 48.300).** 1.610 clientes passaram do ciclo de recompra (C = 52 dias) sem chegar aos 156 dias de hibernação; ticket médio deles é R$ 600. *Premissa: 5% voltam com 2 a 3 toques em 30 dias.* Primeiro passo: audiência "Em risco | out/2026" (não comprou há 78 a 156 dias, comprou pelo menos uma vez) e email "o que mudou desde sua última compra" com os 4 produtos de maior lift com o que eles compraram; frete grátis com prazo de 7 dias, sem cupom no 1º toque. Executa: `adstart-audience-builder` → `adstart-email-template`.

## O que não entra

- Oportunidade sem dado que a sustente ("fazer um programa de fidelidade" sem Campeões identificados).
- Receita que já existe (Campeões continuarem comprando não é oportunidade; o uplift é).
- Qualquer número sem premissa ao lado.
