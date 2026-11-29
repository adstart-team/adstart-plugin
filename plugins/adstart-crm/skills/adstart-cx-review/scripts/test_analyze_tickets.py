#!/usr/bin/env python3
"""Teste do analyze_tickets.py com dados sintéticos. Rode: python3 -I test_analyze_tickets.py"""
import csv
import json
import os
import random
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_tickets as at  # noqa: E402

MSGS = {
    "PE1": ["Oi, cadê meu pedido? comprei semana passada", "qual o código de rastreio do pedido 1234567?", "meu pedido já foi enviado?"],
    "PE2": ["o pedido passou do prazo e ainda não chegou", "tá demorando muito, já era pra ter chegado"],
    "TD1": ["quero trocar, não serviu, ficou pequeno", "como faço a troca por outro tamanho?"],
    "PV5": ["o cupom BEMVINDO10 não funciona no carrinho", "tem cupom de desconto?"],
    "PV3": ["quanto fica o frete para 01310-100?", "entregam para Manaus? qual o prazo?"],
    "TD3": ["veio quebrado, a caixa estava amassada", "veio errado, pedi azul e veio preto"],
    "RO1": ["absurdo, vou no procon, nunca mais compro", "péssimo, vou registrar no reclame aqui"],
    "MC2": ["Esta é uma mensagem automática, estamos fora do horário e retornaremos em breve", "automatic reply: out of office"],
}
WEIGHTS = {"PE1": 35, "PE2": 10, "TD1": 15, "PV5": 10, "PV3": 10, "TD3": 8, "RO1": 4, "MC2": 8}


def make_csv(path, n=400, seed=7):
    rnd = random.Random(seed)
    agents = ["Ana Souza", "Bruno Lima", "Carla Dias"]
    codes = [c for c, w in WEIGHTS.items() for _ in range(w)]
    start = datetime(2026, 10, 1, 0, 0)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Número", "Canal", "Criado em", "Primeira resposta em", "Resolvido em", "Responsável", "Assunto", "Descrição", "Avaliação", "Reaberto", "Transferido para", "Mensagens", "E-mail do solicitante"])
        for i in range(1, n + 1):
            code = rnd.choice(codes)
            opened = start + timedelta(minutes=rnd.randint(0, 30 * 24 * 60))
            is_ia = rnd.random() < 0.5
            agent = "Assistente IA" if is_ia else rnd.choice(agents)
            frt = rnd.randint(1, 2) if is_ia else rnd.randint(8, 45)
            first = opened + timedelta(minutes=frt)
            resolved = first + timedelta(hours=rnd.uniform(0.2, 30))
            escalated = "Ana Souza" if (is_ia and rnd.random() < 0.4) else ""
            msgs = rnd.randint(2, 8)
            csat = rnd.choice([5, 5, 4, 4, 3, 2, 1]) if rnd.random() < 0.4 else ""
            reopened = "sim" if rnd.random() < 0.06 else "não"
            msg = rnd.choice(MSGS[code]) + f" meu email é cliente{i}@gmail.com e meu telefone (11) 99876-5432, cpf 123.456.789-09"
            w.writerow([f"T{i:05d}", rnd.choice(["WhatsApp", "E-mail", "Chat"]), opened.strftime("%d/%m/%Y %H:%M"), first.strftime("%d/%m/%Y %H:%M"), resolved.strftime("%d/%m/%Y %H:%M"), agent, "", msg, csat, reopened, escalated, msgs, f"cliente{(i % 150) + 1}@gmail.com"])


def test_units():
    assert at.parse_dt("2026-10-03T14:22:10Z", -3) == datetime(2026, 10, 3, 11, 22, 10)
    assert at.parse_dt("03/10/2026 14:22", -3) == datetime(2026, 10, 3, 14, 22)
    assert at.parse_dt("2026-10-03 14:22:10.1234567", -3) == datetime(2026, 10, 3, 14, 22, 10, 123456)
    assert at.parse_dt("", -3) is None and at.parse_dt("\\N", -3) is None
    s = datetime(2026, 10, 2, 17, 30)  # sexta 17h30
    e = datetime(2026, 10, 5, 9, 30)   # segunda 9h30
    assert abs(at.business_minutes(s, e, 9, 18, set(range(0, 5))) - 60) < 1e-6      # seg a sex: 30 + 30
    assert abs(at.business_minutes(s, e, 9, 18, set(range(0, 6))) - 600) < 1e-6     # seg a sáb: + 540 do sábado
    assert at.in_hours(datetime(2026, 10, 3, 10, 0), 9, 18, set(range(0, 6))) is True   # sábado 10h
    assert at.in_hours(datetime(2026, 10, 4, 10, 0), 9, 18, set(range(0, 6))) is False  # domingo
    assert at.classify("", "cadê meu pedido? já foi enviado?") == "PE1"
    assert at.classify("", "o cupom não funciona") == "PV5"
    assert at.classify("", "veio quebrado") == "TD3"
    assert at.classify("", "Esta é uma mensagem automática, estamos fora do horário") == "MC2"
    assert at.classify("", "bom dia") == "OU"
    assert at.norm_handler("", "Assistente IA") == "ia" and at.norm_handler("", "Maria Lucia") == "humano" and at.norm_handler("misto", "") == "misto"
    assert at.map_tag("PE1 - status") == "PE1" and at.map_tag("Troca") == "TD1" and at.map_tag("geral") is None
    masked = at.mask("email cliente@gmail.com tel (11) 99876-5432 cpf 123.456.789-09 pedido 1234567")
    assert "@" not in masked and "99876" not in masked and "123.456" not in masked and "1234567" not in masked, masked
    assert at.parse_csat("ótimo") == 5 and at.parse_csat("4,0") == 4.0 and at.parse_csat("") is None
    print("unidades ok")


def test_end_to_end():
    with tempfile.TemporaryDirectory() as tmp:
        data = os.path.join(tmp, "export")
        os.makedirs(data)
        path = os.path.join(data, "tickets.csv")
        make_csv(path)
        out = os.path.join(tmp, "analysis")
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "analyze_tickets.py"), path, "--out", out, "--hours", "9-18", "--days", "1-6", "--orders", "3000", "--cost-per-contact", "10"], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        m = json.load(open(os.path.join(out, "metrics.json"), encoding="utf-8"))
        assert m["linhas"] == 400
        assert m["ruido"] > 0 and m["contatos"] + m["ruido"] == 400
        top = m["motivos"][0]
        assert top["codigo"] == "PE1" and 28 <= top["pct"] <= 48, top
        assert m["colunas_encontradas"]["opened_at"] == "Criado em" and m["colunas_encontradas"]["customer"] == "E-mail do solicitante"
        assert m["taxa_de_contato_pct"] is not None and abs(m["taxa_de_contato_pct"] - 100.0 * m["contatos"] / 3000) < 1e-6
        assert m["ia"] and 45 <= m["ia"]["contencao_pct"] <= 75, m["ia"]["contencao_pct"]
        assert m["velocidade_geral"]["frt_p50_min"] is not None and m["velocidade_geral"]["frt_p50_min"] < 60
        assert m["csat"]["escala"] == 5 and m["csat"]["n"] > 50
        assert "IA" in m["atendentes"] and "Ana Souza" in m["atendentes"]
        assert m["custo_por_contato"]["origem"] == "informado" and m["valor_evitaveis_mes"]["valor_mes"] > 0
        assert m["repetidos_pct"] is not None
        norm_csv = open(os.path.join(out, "normalized.csv"), encoding="utf-8").read()
        assert "@gmail.com" not in norm_csv and "99876-5432" not in norm_csv and "123.456.789" not in norm_csv
        rows = list(csv.DictReader(open(os.path.join(out, "qa-amostra.csv"), encoding="utf-8")))
        per = {}
        for row in rows:
            per[row["atendente"]] = per.get(row["atendente"], 0) + 1
        assert all(v >= 4 for v in per.values()) and len(per) == 4, per
        assert any("csat baixo" in row["por_que_na_amostra"] or "transbordado" in row["por_que_na_amostra"] for row in rows)
        md = open(os.path.join(out, "metrics.md"), encoding="utf-8").read()
        assert "## Motivos (Pareto)" in md and "## Atendentes" in md and "Taxa de contato" in md
        print("ponta a ponta ok:", r.stdout.strip().splitlines()[0])
        # sem coluna de transbordo: contenção não pode ser medida
        rows = list(csv.reader(open(path, encoding="utf-8"), delimiter=";"))
        idx = rows[0].index("Transferido para")
        path2 = os.path.join(data, "tickets_sem_transbordo.csv")
        with open(path2, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            for row in rows:
                w.writerow([c for i, c in enumerate(row) if i != idx])
        out2 = os.path.join(tmp, "analysis2")
        r2 = subprocess.run([sys.executable, "-I", os.path.join(HERE, "analyze_tickets.py"), path2, "--out", out2], capture_output=True, text=True)
        assert r2.returncode == 0, r2.stderr
        m2 = json.load(open(os.path.join(out2, "metrics.json"), encoding="utf-8"))
        assert m2["ia"]["contencao_pct"] is None and m2["ia"]["transbordados"] is None, m2["ia"]
        assert any("não marca transferência" in x for x in m2["nao_disponivel"]), m2["nao_disponivel"]
        assert "a exportação não marca transbordo" in open(os.path.join(out2, "metrics.md"), encoding="utf-8").read()
        print("sem coluna de transbordo: contenção n/d ok")


if __name__ == "__main__":
    test_units()
    test_end_to_end()
    print("todos os testes passaram")
