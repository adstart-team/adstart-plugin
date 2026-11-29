#!/usr/bin/env python3
"""Confere `performance-<slug>-<periodo>.md` antes de entregar.

Uso: python3 check_report.py <relatorio.md>

Avisa sobre: nome do arquivo fora do padrão; seções obrigatórias ausentes; resumo com mais de 8 frases;
termo técnico usado sem explicação na primeira vez (inclusive checkout, conversão, sessões; a explicação precisa dizer o que o termo é, não basta um parêntese qualquer); valor em R$ do resumo que não aparece no corpo
(inconsistência); plano com mais de 10 ações ou com dono/prazo/impacto vazios; falta de "o que não fazer"
e de premissas. Sai com código 1 se houver erro (estrutura), 0 se só avisos. Só biblioteca padrão.
"""
import os
import re
import sys

# termo -> pista de explicação aceitável (qualquer uma, na mesma frase ou entre parênteses logo após)
GLOSSARY = {
    "ROAS": ["retorno", "voltou", "para cada r$", "venda para cada", "receita ÷ gasto", "÷ gasto", "receita atribuída ÷"],
    "MER": ["receita total", "÷ gasto", "dividido", "venda total"],
    "CAC": ["custo", "conquistar"],
    "LTV": ["ao longo", "vida", "gasta"],
    "CPM": ["mil exibições", "mil impressões", "por mil"],
    "CPC": ["por clique", "preço do clique", "custo do clique", "custo por clique"],
    "CTR": ["clicaram", "% de quem", "taxa de clique", "cliques ÷", "que clicou", "viram e clicaram"],
    "CPA": ["custo por", "por compra", "por ação"],
    "CRO": ["converter", "mais visitas em", "sem comprar mais tráfego", "melhorar a loja", "conversão da loja"],
    "SEO": ["google", "sem pagar", "orgânic"],
    "YoY": ["ano anterior", "ano passado"],
    "MoM": ["mês anterior", "período anterior"],
    "p50": ["metade", "mediana", "percentil"],
    "p75": ["25% melhores", "percentil", "um quarto"],
    "SKU": ["produto", "variação", "código"],
    "bounce": ["devolvid", "não entregue", "rejeitad", "inválid"],
    "funil": ["caminho", "etapa"],
    "checkout": ["etapa de pagamento", "tela de pagamento", "página de pagamento", "finaliza", "fechar o pedido", "fecha a compra", "onde o cliente paga", "etapa final"],
    "conversão": ["de cada 100", "visitas que", "viram pedido", "visitantes que compram", "÷ sessões", "pedidos ÷", "por sessão", "por visita"],
    "sessões": ["visita"],
    "ticket médio": ["valor médio", "por pedido"],
    "ponto de equilíbrio": ["margem", "não perder", "empat", "perde dinheiro"],
    "ROAS marginal": ["último real", "a mais", "δ", "variação", "real adicional"],
    "benchmark": ["setor", "lojas parecidas", "mercado"],
    "restrição": ["elo", "gargalo", "limita"],
    "ponte de receita": ["de onde veio", "variação", "decomp"],
}
REQUIRED_HEADINGS = ["## 1.", "## 2.", "## 3.", "## 4.", "## 5.", "## 6.", "## 7.", "## 8.", "## 9.", "## 10."]
NAME_RE = re.compile(r"^performance-[a-z0-9-]+-(\d{4}-\d{2}|\d{4}-W\d{2}|\d{4}-Q[1-4]|\d{4}-\d{2}-\d{2}_\d{4}-\d{2}-\d{2})\.md$")


def sentences(text):
    text = re.sub(r"\|.*\|", " ", text)  # tabelas não contam
    text = re.sub(r"(\d)\.(\d)", r"\1,\2", text)  # 1.234 não termina frase
    text = re.sub(r"\b(ex|Ex|aprox|vs|p|R\$)\.", r"\1", text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-ÚÁÉÍÓÚÂÊÔÃÕ0-9*\"“(])", text.strip())
    return [p for p in parts if len(p.strip()) > 2]


def section(md, heading_prefix):
    lines = md.splitlines()
    out, on = [], False
    for ln in lines:
        if ln.startswith("## "):
            if on:
                break
            on = ln.startswith(heading_prefix)
            continue
        if on:
            out.append(ln)
    return "\n".join(out)


def first_sentence_with(md, term):
    body = re.sub(r"^#.*$", "", md, flags=re.M)
    flags = 0 if term.isupper() or term in ("p50", "p75", "MoM", "YoY") else re.I
    m = re.search(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", body, flags)
    if not m:
        return None, None
    globals()["_LAST_FLAGS"] = flags
    start = max(body.rfind("\n", 0, m.start()), body.rfind(". ", 0, m.start()))
    end_candidates = [i for i in (body.find(". ", m.end()), body.find("\n", m.end())) if i != -1]
    end = min(end_candidates) if end_candidates else len(body)
    return body[start + 1:end], body[:m.start()].count("\n") + 1


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    path = argv[0]
    md = open(path, encoding="utf-8").read()
    errors, warnings = [], []
    name = os.path.basename(path)
    if not NAME_RE.match(name):
        errors.append(f"nome fora do padrão performance-<slug>-<periodo>.md: {name}")
    for h in REQUIRED_HEADINGS:
        if not re.search(r"^" + re.escape(h), md, flags=re.M):
            errors.append(f"seção ausente: {h}")
    resumo = section(md, "## 1.")
    n = len(sentences(resumo))
    if n > 8:
        warnings.append(f"resumo para o dono tem {n} frases (alvo: 5 a 8). Corte o que não é decisão.")
    elif n < 4 and resumo.strip():
        warnings.append(f"resumo para o dono tem só {n} frases; cabe o que aconteceu, por quê, a restrição, as 3 ações e a meta.")
    for term, hints in GLOSSARY.items():
        sent, line = first_sentence_with(md, term)
        if sent is None:
            continue
        flags = globals().get("_LAST_FLAGS", re.I)
        low = sent.lower()
        # explicação válida: uma das pistas de explicação na mesma frase (um parêntese sozinho não basta:
        # "ponto de equilíbrio do ROAS (1 ÷ margem)" explica o equilíbrio, não o ROAS)
        explained = any(h in low for h in hints)
        if not explained:
            warnings.append(f"'{term}' aparece pela primeira vez na linha {line} sem explicação simples: \"{sent.strip()[:110]}\"")
    body_wo_resumo = md.replace(resumo, "")
    for val in re.findall(r"R\$\s?\d{1,3}(?:\.\d{3})*(?:,\d+)?(?:\s?(?:mil|milhões|milhão))?", resumo):
        key = re.sub(r"\s+", " ", val.strip())
        if key not in body_wo_resumo:
            warnings.append(f"valor do resumo não reaparece no corpo (inconsistência ou arredondamento sem aviso): {key}")
    if not re.search(r"n[ãa]o fazer", md, flags=re.I):
        warnings.append("não achei a seção 'O que não fazer agora'.")
    if not re.search(r"premissa", md, flags=re.I):
        warnings.append("não achei premissas declaradas.")
    plano = section(md, "## 7.")
    rows = [ln for ln in plano.splitlines() if ln.startswith("|") and not re.match(r"^\|\s*-", ln) and not re.match(r"^\|\s*#", ln)]
    rows = [r for r in rows if not re.match(r"^\|\s*(Ação|#|Nó|Indicador)", r)]
    rows = [r for r in rows if not re.match(r"^\|\s*0\s*\|", r)]  # ação 0 (conectar integração) não conta entre as 10
    if len(rows) > 10:
        warnings.append(f"plano com {len(rows)} linhas de ação (máximo 10): tire o que não é prioridade.")
    for r in rows[:10]:
        cells = [c.strip() for c in r.strip("|").split("|")]
        if any(c in ("", "—", "-", "?") for c in cells[1:6]):
            warnings.append(f"ação com célula vazia (dono, prazo ou impacto): {r.strip()[:100]}")
    for e in errors:
        print(f"ERRO  {e}")
    for w in warnings:
        print(f"AVISO {w}")
    if not errors and not warnings:
        print("ok: relatório passa no checklist")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
