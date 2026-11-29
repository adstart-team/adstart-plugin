# CDP por vertical: o que coletar, como, e o que cada dado destrava

Playbook para `adstart-cdp-model` (desenha o modelo), `adstart-business-360` (seção 13: lacunas) e `adstart-crm-strategy` (dados a coletar). Para cada vertical: o padrão (`A` atributos do cliente, `B` entidade relacionada; ver `cdp-modelo-de-dados.md`), a entidade e os campos, as perguntas como aparecem no formulário, quando perguntar e o que cada campo destrava. Os apiNames são sugestão; a loja adapta. Campos marcados ★ são os primeiros a coletar: baratos de perguntar e com uso imediato.

Regras comuns: no máximo 5 perguntas por formulário; enum em vez de texto livre; cada campo com uso planejado; nada sensível (saúde, raça, religião) e dados de criança só pelo responsável (`cdp-modelo-de-dados.md`, seção 6).

## Moda fitness

Padrão **A** (`perfil_fitness`, 1:1 com `customer`).

| Campo | Tipo | Pergunta no formulário | Destrava |
|---|---|---|---|
| `treinos_por_semana` ★ | enum: `0_1`, `2_3`, `4_5`, `6_mais` | "Quantas vezes por semana você treina?" | ciclo de reposição (quem treina 5× troca top e legging 2× mais rápido); frequência de contato; audiência "alta frequência" para lançamentos técnicos |
| `esporte_favorito` ★ | enum: `musculacao`, `corrida`, `crossfit`, `yoga_pilates`, `ciclismo`, `funcional`, `natacao`, `outro` | "Qual é o seu esporte principal?" | vitrine por esporte; lançamento só para quem pratica; calendário (maratonas, corridas de rua) |
| `objetivo` | enum: `performance`, `emagrecimento`, `saude_bem_estar`, `hipertrofia` | "O que você busca com o treino?" | tom e argumento da copy (performance fala de tecido; bem-estar fala de conforto) |
| `tamanho_top`, `tamanho_calca` ★ | enum da grade | "Qual tamanho você usa em top / calça?" | aviso de reposição de estoque no tamanho dela; não anunciar o que não tem no tamanho; troca menor |
| `horario_de_treino` | enum: `manha`, `tarde`, `noite` | "Quando você costuma treinar?" | hora de envio do push e do WhatsApp |

Quando perguntar: pós-compra (tamanho e esporte, 2 perguntas); boas-vindas (treinos por semana); formulário completo com cupom de reposição.

## Moda infantil

Padrão **B**: entidade `crianca` (N:1 com `customer` via `responsavel`).

| Campo | Tipo | Pergunta | Destrava |
|---|---|---|---|
| `nome` ★ | text | "Como se chama quem vai usar?" | personalização ("a numeração da Maria") |
| `nascimento_mes_ano` ★ | date (dia 01) | "Mês e ano de nascimento" | **troca de fase e numeração** (a cada 6 meses até 2 anos, a cada ano depois): a jornada mais valiosa da vertical; aniversário (só com dia, opcional e justificado) |
| `genero` | enum: `menina`, `menino`, `prefiro_nao_dizer` | "Menina, menino ou tanto faz?" | vitrine; nunca obrigatório |
| `numeracao_atual` ★ | enum da grade (RN, P, M, G, 1, 2, 3, 4...) | "Qual numeração veste hoje?" | reposição no tamanho certo; alerta "a numeração 4 está acabando" só para quem usa 4 |
| `grau_de_parentesco` | enum: `mae`, `pai`, `avo`, `tio`, `padrinho`, `outro` | "Você é..." | tom (avós compram presente, não uniforme); Dia das Mães e dos Pais sem gafe |
| `escola` (opcional) | boolean `usa_uniforme` | "Usa uniforme escolar?" | campanha de volta às aulas só para quem usa |

Quando perguntar: pós-compra, via formulário "conta pra gente de quem é" (nome, mês/ano, numeração: 3 perguntas); presenteadores (parentesco ≠ mãe/pai) recebem o formulário "a data especial" (`pessoa_presenteada`). Privacidade: coleta pelo responsável, consentimento destacado, mês/ano por padrão.

## Moda feminina e masculina

Padrão **A** (`perfil_moda`).

| Campo | Tipo | Pergunta | Destrava |
|---|---|---|---|
| `tamanho_superior`, `tamanho_inferior`, `numeracao_calcado` ★ | enum | "Seu tamanho em blusa / calça / calçado" | reposição no tamanho; não mostrar o que não tem no tamanho; aviso de volta ao estoque por tamanho |
| `estilo` | enum: `classico`, `casual`, `esportivo`, `festa`, `trabalho` | "Como você mais se veste no dia a dia?" | vitrine e lançamento por estilo |
| `ocasiao_proxima` | enum + `data_ocasiao` (date) | "Tem alguma ocasião chegando?" (casamento, formatura, viagem) | campanha com data: 30 dias antes, sem desconto |
| `cores_que_evita` | enum múltiplo (se a CDP permitir) ou 3 booleans | "Alguma cor você não usa?" | produtos-herói sem a cor rejeitada |

Quando perguntar: pós-compra (tamanhos, 2 perguntas); quiz de estilo com cupom (boas-vindas).

## Calçados

Padrão **A**. `numeracao` ★ (enum 33 a 46), `largura` (enum `normal`, `larga`), `uso_principal` (enum: `corrida`, `casual`, `trabalho`, `trilha`), `km_por_semana` (enum, para tênis de corrida: reposição a cada 500 a 800 km → ciclo em meses). Destrava: reposição de tênis por quilometragem (a jornada que mais vende na vertical), aviso de estoque por numeração, lançamento por uso.

## Pet

Padrão **B**: entidade `pet` (N:1 com `customer` via `tutor`).

| Campo | Tipo | Pergunta | Destrava |
|---|---|---|---|
| `nome` ★ | text | "Nome do seu pet" | personalização (a taxa de abertura de "ração do Thor" supera "ração do seu pet") |
| `especie` ★ | enum: `cao`, `gato`, `outro` | "Cão ou gato?" | vitrine certa; nunca ração de gato para tutor de cão |
| `porte` ★ | enum: `mini`, `pequeno`, `medio`, `grande`, `gigante` | "Porte" | tamanho do saco e consumo diário; cálculo de reposição |
| `nascimento_mes_ano` | date | "Mês e ano de nascimento" | filhote → adulto → sênior (troca de linha); aniversário do pet (campanha de altíssima resposta) |
| `racao_atual` (produto) e `tamanho_da_embalagem` | relação com produto ou enum | "Qual ração ele come hoje e qual saco?" | **reposição por consumo**: porte × embalagem = dias até acabar; lembrete 5 dias antes |
| `raca` (opcional) | enum top 20 + `srd` + `outro` | "Raça" | conteúdo (cuidados), não obrigatório |
| `castrado`, `necessidade_especial` (opcional) | boolean / enum (`renal`, `obesidade`, `sensivel`) | — | linhas específicas; cuidado: só com uso planejado, é dado do animal, não da pessoa |

Quando perguntar: pós-compra de ração (nome, espécie, porte, embalagem: 4 perguntas com "a gente avisa quando a ração estiver acabando"); WhatsApp com botões para porte.

## Beleza e cosméticos

Padrão **A** (`perfil_beleza`).

| Campo | Tipo | Pergunta | Destrava |
|---|---|---|---|
| `tipo_de_pele` ★ | enum: `oleosa`, `mista`, `seca`, `normal`, `nao_sei` | "Sua pele é..." | vitrine e rotina certa; nunca produto para pele seca em pele oleosa |
| `preocupacao_principal` ★ | enum: `acne`, `manchas`, `linhas`, `hidratacao`, `brilho` | "O que você mais quer melhorar?" | argumento da copy; cross-sell por rotina |
| `tipo_de_cabelo` | enum: `liso`, `ondulado`, `cacheado`, `crespo` + `quimica` boolean | "Seu cabelo é..." | linha certa; conteúdo |
| `tom_de_base` (quando a loja vende maquiagem) | enum da cartela | "Seu tom de base" | reposição exata; aviso de volta ao estoque do tom |
| `rotina` | enum: `minima`, `basica`, `completa` | "Quantos passos tem sua rotina?" | tamanho do kit; frequência de reposição |

Quando perguntar: quiz de pele (boas-vindas, com amostra ou cupom); pós-compra (tom de base).

## Suplementos e nutrição esportiva

Padrão **A** (`perfil_suplementos`). `objetivo` ★ (enum: `hipertrofia`, `emagrecimento`, `performance`, `saude`), `dose_diaria` ★ (enum: `1`, `2`, `3_mais` doses) e `tamanho_do_pote` (do pedido) → **reposição por consumo** (doses ÷ pote = dias), `treinos_por_semana`, `restricao_alimentar` (enum: `vegano`, `lactose`, `gluten`, `nenhuma`; é preferência alimentar, não saúde: não pergunte doença). Destrava: reposição no dia certo (a jornada que mais fatura), vitrine por objetivo, cross-sell por rotina (whey → creatina).

## Bebê e maternidade

Padrão **B**: entidade `bebe` (N:1 via `responsavel`) com `nascimento_mes_ano` ★ ou `data_prevista` ★ (gestante: a data prevista do parto é a única data que importa; não pergunte sobre a gravidez além dela), `nome` (após o nascimento), `fase_fralda` (enum RN, P, M, G, XG). Destrava: **jornada por idade** (semanas de gestação → recém-nascido → 3, 6, 12 meses, cada fase com produtos próprios), reposição de fralda por tamanho e consumo, troca de tamanho de fralda. Privacidade: dado de criança pelo responsável; "data prevista" é dado pessoal da gestante, não sensível, mas trate com tato (jornada para gestante pausa se a cliente pedir).

## Casa, decoração e móveis

Padrão **B**: entidade `projeto` ou `comodo` (N:1). `tipo` ★ (enum: `sala`, `quarto`, `cozinha`, `home_office`, `varanda`, `quarto_infantil`), `fase` ★ (enum: `planejando`, `reformando`, `montando`, `pronto`), `estilo` (enum), `previsao_de_entrega_do_imovel` (date, para quem está mudando), `mora_em` (enum: `casa`, `apartamento`). Destrava: jornada por fase do projeto (planejando recebe inspiração; montando recebe o que falta), campanha de mudança com data, cross-sell por cômodo, sem anúncio de sofá para quem acabou de comprar sofá.

## Óptica

Padrão **B**: entidade `receita` (N:1). `validade` ★ (date; receita vale 1 ano), `tipo_de_lente` ★ (enum: `visao_simples`, `multifocal`, `contato`), `uso_de_lente_de_contato` + `tipo_de_descarte` (enum: `diario`, `quinzenal`, `mensal`) → **reposição de lente de contato por descarte** e **renovação de receita** 30 dias antes de vencer. Grau não é necessário no CRM (fica no pedido); se a loja insistir, é dado de saúde: base legal e consentimento destacado.

## Joias, presentes e flores

Padrão **B**: entidade `pessoa_presenteada` (N:N via `presenteia`). `nome` ★, `relacao` ★ (enum: `parceiro`, `mae`, `pai`, `filho`, `amigo`, `colega`), `data_comemorativa` ★ (date: aniversário, data do casamento, namoro), `estilo` (enum). Destrava: a **jornada de data pessoal** (15 e 5 dias antes, sem desconto, com "o que você deu da última vez" para não repetir), além do calendário comercial; Dia das Mães só para quem tem `mae` cadastrada.

## Vinhos, cafés e bebidas

Padrão **A** (`perfil_degustacao`). `preferencia` ★ (enum: `tinto`, `branco`, `espumante`, `rose` / `cafe_torrado`, `moido`, `capsula`), `intensidade` (enum: `leve`, `medio`, `encorpado`), `consumo_semanal` ★ (enum: garrafas ou xícaras por semana) → reposição e clube de assinatura, `ocasiao` (enum: `dia_a_dia`, `presente`, `celebracao`). Destrava: reposição por consumo, curadoria por perfil (o "sommelier" do email), presente com data (`pessoa_presenteada`). Maiores de 18 anos: confirme no cadastro (boolean `maior_de_18` com data), não pergunte a idade exata.

## Esporte e outdoor (bike, corrida, trilha, surf)

Padrão **B** quando há equipamento: entidade `equipamento` (`tipo` ★: `bike_estrada`, `mtb`, `urbana`, `prancha`; `marca_modelo`; `ano`; `km_rodados` ou `uso_mensal`), e **A** para o atleta (`modalidade` ★, `nivel`: `iniciante`, `intermediario`, `avancado`, `proximo_evento` + `data_evento` ★). Destrava: manutenção e peças por quilometragem (corrente, pneu, sapatilha), campanha de evento com data (a prova do cliente, não a do calendário), vitrine por modalidade e nível.

## Auto e moto (peças e acessórios)

Padrão **B**: entidade `veiculo` (N:1). `tipo` ★ (`carro`, `moto`), `marca`, `modelo` ★, `ano` ★ (enum ou number), `km_atual` (number) e `data_km` (date), `uso` (enum: `urbano`, `estrada`, `app`). Destrava: compatibilidade (só mostrar o que serve no veículo: zera a devolução), revisão por quilometragem (óleo, filtro, pastilha), IPVA e licenciamento por placa final (se a loja quiser e com finalidade clara). Placa e chassi não entram no CRM.

## Eletrônicos e informática

Padrão **B**: entidade `dispositivo` (`tipo` ★: `notebook`, `smartphone`, `console`, `tv`; `marca_modelo` ★; `ano`; `uso`: `trabalho`, `jogos`, `estudo`). Destrava: acessórios compatíveis (capa do modelo certo), garantia estendida antes de vencer (`data_compra` + 12 meses), upgrade por idade do aparelho (3 anos), vitrine por uso.

## Livros, papelaria e cursos

Padrão **A**: `generos_preferidos` (3 booleans ou enum múltiplo), `ritmo_de_leitura` ★ (enum: livros por mês), `formato` ★ (enum: `fisico`, `ebook`, `audio`), `para_quem` (enum: `eu`, `filhos`, `presente`; se filhos, entidade `crianca` com faixa etária). Destrava: lançamento por gênero, reposição por ritmo (clube), vitrine por formato, infantil por faixa etária.

## Alimentos, mercado e assinaturas

Padrão **A** + relação com produto. `tamanho_da_familia` ★ (enum: `1`, `2`, `3_4`, `5_mais`), `restricao` (enum de preferência: `vegetariano`, `vegano`, `sem_lactose`, `sem_gluten`, `nenhuma`), `frequencia_de_compra` ★ (enum: semanal, quinzenal, mensal), `itens_recorrentes` (relação com produtos). Destrava: reposição por frequência e tamanho da família, lista recorrente ("sua compra de sempre"), vitrine sem o que a pessoa não come. Alergia é dado de saúde: não pergunte; "restrição" como preferência basta.

## Farmácia e saúde (atenção)

A maior parte do que faria diferença (medicamento de uso contínuo, condição) é **dado sensível**: o plugin **não propõe** coleta. O que dá para fazer sem isso: padrão A com `tem_dependentes` (boolean), `categorias_de_interesse` (enum: `dermocosmetico`, `vitaminas`, `higiene`, `bebe`, `pet`) e reposição baseada **só no pedido** (o que comprou e quando), sem registrar finalidade. Qualquer campo além disso exige base legal escrita pelo usuário e consentimento destacado.

## Quando a vertical não está aqui

Siga o método: (1) o que o cliente compra para si ou para alguém/algo (A ou B); (2) qual data própria existe (nascimento, validade, evento, troca de fase); (3) qual consumo dá ciclo (dose, km, embalagem); (4) qual atributo evita erro (tamanho, compatibilidade, espécie); (5) o que muda o tom (relação, objetivo). Cinco perguntas no máximo, cada uma com uso em 90 dias.
