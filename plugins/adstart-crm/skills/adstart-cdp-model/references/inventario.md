# Inventário da CDP sem dado pessoal

Uma chamada de `execute` do MCP da Adstart que lista os objetos, lê cada schema, conta registros e mede o preenchimento dos campos numa amostra, devolvendo só apiNames, tipos, contagens e percentuais. Verificado em 10 nov 2026 (conta de teste): `list_custom_objects` devolve `items[]`; `get_custom_object_schema` devolve `object`, `fields[]` (`fieldApiName`, `fieldLabel`, `scalarFieldType`, `requiredStatus`, `isReadOnly`, `isSystemPopulated`, `enumOptions[]` com `optionApiName`/`optionLabel`), `relationships[]` (`relationshipApiName`, `relationshipLabel`, `targetObjectApiName`, `cardinality`, `requiredStatus`), `uniqueConstraints[]` (`constraintApiName`, `fieldApiNames[]`); `query_custom_object_records` devolve `items[]` e `totalRecords`. O schema do objeto global `customer` falhou nessa data; os campos dele vêm de `list_custom_object_audience_sources`.

```js
const out = { objects: [], errors: [] };
const SAMPLE = 200;
const objs = await tools.call_tool({ capabilityId: "list_custom_objects", input: {} });
for (const o of (objs.items || [])) {
  const row = { objectApiName: o.objectApiName, label: o.objectLabel, displayField: o.displayField, ownership: o.ownership, status: o.status };
  try {
    const s = await tools.call_tool({ capabilityId: "get_custom_object_schema", input: { objectApiName: o.objectApiName } });
    row.fields = (s.fields || []).map(f => ({ apiName: f.fieldApiName, label: f.fieldLabel, type: f.scalarFieldType, required: f.requiredStatus, readOnly: f.isReadOnly, enum: (f.enumOptions || []).map(e => e.optionApiName) }));
    row.relationships = (s.relationships || []).map(r => ({ apiName: r.relationshipApiName, to: r.targetObjectApiName, cardinality: r.cardinality, required: r.requiredStatus }));
    row.unique = (s.uniqueConstraints || []).map(u => ({ apiName: u.constraintApiName, fields: u.fieldApiNames }));
  } catch (e) { row.schemaError = String(e).slice(0, 120); }
  try {
    const q = await tools.call_tool({ capabilityId: "query_custom_object_records", input: { objectApiName: o.objectApiName, limit: SAMPLE } });
    const items = q.items || [];
    row.totalRecords = q.totalRecords ?? items.length;
    row.sample = items.length;
    const fill = {};
    for (const f of (row.fields || [])) {
      const n = items.filter(it => it.values && it.values[f.apiName] !== null && it.values[f.apiName] !== undefined && it.values[f.apiName] !== "").length;
      fill[f.apiName] = items.length ? Math.round(100 * n / items.length) : null;
    }
    row.fillPct = fill;                       // percentual preenchido na amostra; nunca os valores
    const last = items.map(it => it.updatedAt || it.createdAt).filter(Boolean).sort().slice(-1)[0];
    row.lastUpdate = last || null;
  } catch (e) { row.queryError = String(e).slice(0, 120); }
  out.objects.push(row);
}
try {
  const src = await tools.call_tool({ capabilityId: "list_custom_object_audience_sources", input: {} });
  out.audienceSources = (src.sources || []).map(x => ({ id: x.id, apiName: x.apiName || x.objectApiName, fields: (x.fields || []).map(f => f.fieldApiName || f.apiName) }));
} catch (e) { out.errors.push("audience sources: " + String(e).slice(0, 120)); }
return out;
```

Leitura do resultado:

- **Classificação**: operacional (pedidos de ERP, loja física, tarefas, kanban), perfil (campos sobre a pessoa), entidade (sobre outro alguém ou algo), teste (nome "teste", `totalRecords` 0 ou poucos registros antigos).
- **Preenchimento**: campo com `fillPct` < 30% numa amostra de 200 não sustenta audiência ainda; vira meta de coleta. `lastUpdate` antigo (> 90 dias) indica objeto abandonado.
- **Fonte de audiência**: só objetos em `audienceSources` viram audiência; um objeto que não aparece ali precisa ser habilitado na interface.
- **Sensíveis**: marque para a seção de privacidade qualquer campo cujo apiName ou enum sugira saúde, origem racial, religião, vida sexual ou biometria (ex.: `cor_de_pele`, `condicao`, `alergia`), sem usar em audiência até o usuário confirmar base legal e finalidade.
- **Dado de registro** (`items[].values`) não sai do `execute`: o código acima não o devolve, e você não o copia manualmente.

Para a segunda passagem (depois que a loja criou na interface), rode o mesmo código e compare `fields[]` e `relationships[]` com a especificação de `cdp-<slug>.md`.
