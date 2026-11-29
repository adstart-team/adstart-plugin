# Formato de `cdp-<slug>.md`

Salve na pasta de trabalho, ao lado do dossiê. Só apiNames, tipos, contagens e percentuais; nenhum valor de registro.

```markdown
# Modelo de dados da CDP: <Nome da loja>

adstart-cdp-model · dd/mm/aaaa · business `<id>` · vertical: <vertical> · status: proposto | criado na interface (dd/mm) | em coleta

## 1. O que a loja já tem na CDP
| Objeto | Rótulo | Tipo (operacional / perfil / entidade / teste) | Registros | Campos (preenchimento %) | Relacionamentos | Fonte de audiência? | Observação |
|---|---|---|---|---|---|---|---|
| `perfil_do_cliente` | Perfil do cliente | perfil | 312 | `tipo_de_pele` 64% · `cor_de_pele` 12% (sensível: confirmar base legal) | — | sim | alimentado por quiz de 2026 |

## 2. Entidades propostas (especificação para criar na interface da Adstart)
### `crianca` · "Criança" · exibição: `nome` · padrão B
| Campo (apiName) | Rótulo | Tipo | Opções (optionApiName: rótulo) | Obrig. | Exemplo | Finalidade (uma frase) |
|---|---|---|---|---|---|---|
| `nome` | Nome | text | — | sim | Maria | personalização |
| `nascimento_mes_ano` | Mês/ano de nascimento | date | — | sim | 2023-03-01 | troca de fase e numeração |
| `numeracao_atual` | Numeração atual | enum | `rn`: RN · `p`: P · `m`: M · `g`: G · `1`: 1 ... | sim | 4 | reposição e supressão por tamanho |
Relacionamentos: `responsavel` → `customer` (N:1, obrigatório) com campo `grau_de_parentesco` (enum: `mae`, `pai`, `avo`, `tio`, `padrinho`, `outro`).
Unicidade: nenhuma (uma mãe pode ter duas Marias? raro; não restringir).

(repita por entidade; objetos existentes que mudam entram como "acrescentar campos a `<objeto>`")

## 3. Campo → uso
| Campo | Audiência (nome padrão) | Jornada | Personalização | Vitrine / supressão | Valor estimado (premissa) |
|---|---|---|---|---|---|
| `crianca.nascimento_mes_ano` | `<Loja> \| Criança 3 a 5 anos \| email` | troca de fase (a cada 6 ou 12 meses) | — | — | n crianças × troca/ano × ticket (a estimar após coleta) |
| `crianca.numeracao_atual` | `<Loja> \| Numeração 4 \| email` | volta ao estoque por numeração | "a numeração da {{nome}}" | só produtos na numeração | devoluções evitadas: taxa de troca × pedidos |

## 4. Formulários
(um bloco por formulário no formato de `references/formularios.md`)

## 5. Plano de coleta (90 dias)
| Ordem | Momento | Formulário | Campos | Meta de preenchimento | Quem mede | Quando a meta chega |
|---|---|---|---|---|---|---|
| 1 | pós-compra D+1 | "quem vai usar" | nome, nascimento, numeração | 35% dos pedidos | campaign-review | ligar a jornada de troca de fase |

## 6. Privacidade
- Dados de criança: coletados pelo responsável, consentimento destacado (texto do formulário), mês/ano por padrão, exclusão a pedido.
- Sensíveis: nenhum proposto. Existentes: `cor_de_pele` (confirmar base legal e finalidade; sem uso até lá).
- Finalidade por campo: na tabela da seção 2. Retenção: revisar campos sem uso em 12 meses.

## 7. Depois de criar na interface
Você cria: objeto `crianca` com os campos e opções acima (apiNames exatamente assim), relacionamento `responsavel` com `customer`, formulário "quem vai usar" ligado ao objeto, e habilita `crianca` como fonte de audiência.
Eu faço em seguida: confiro o schema e corrijo este arquivo; meço o preenchimento inicial; aviso o orquestrador para `adstart-audience-explorer` medir as audiências da seção 3 e para a estratégia agendar a jornada de troca de fase quando a meta de coleta chegar.

## 8. Pendências
| Pendência | Dono | Bloqueia |
|---|---|---|
| criar objeto e formulário | você, interface da Adstart | tudo |
| verificar `hasCustomObjectRecord` no grafo | journey-builder | ramificação por campo (até lá, audiência) |
```
