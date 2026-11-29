#!/usr/bin/env python3
"""Baixa as exportações CSV do MCP da Adstart para a pasta de dados da loja.

Uso:
    python3 download_exports.py <pasta_de_dados> nome=URL [nome=URL ...]
    python3 download_exports.py <pasta_de_dados> --from-json urls.json

`urls.json` é um objeto {"ecommerce_orders": "https://...", ...}. Cada URL vem de
`check_resource` (campo downloadUrl) e expira em 10 minutos, então rode logo
depois de checar. O arquivo fica em <pasta>/<nome>.csv.

Só biblioteca padrão. Sai com código 1 se alguma URL falhar (expirada = HTTP 403).
"""
import json
import os
import sys
import urllib.error
import urllib.request


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "adstart-crm/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as fh:
        total = 0
        while True:
            chunk = resp.read(1 << 16)
            if not chunk:
                break
            fh.write(chunk)
            total += len(chunk)
    return total


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    out_dir = argv[0]
    os.makedirs(out_dir, exist_ok=True)
    pairs = {}
    args = argv[1:]
    if args and args[0] == "--from-json":
        with open(args[1], encoding="utf-8") as fh:
            pairs.update(json.load(fh))
        args = args[2:]
    for arg in args:
        if "=" not in arg:
            print(f"ignorando argumento sem '=': {arg}", file=sys.stderr)
            continue
        name, url = arg.split("=", 1)
        pairs[name.strip()] = url.strip()
    if not pairs:
        print("nenhuma URL informada", file=sys.stderr)
        return 2
    failed = 0
    for name, url in pairs.items():
        if not url:
            print(f"{name}: sem URL (exportação vazia, falha ou ainda não concluída)")
            failed += 1
            continue
        dest = os.path.join(out_dir, f"{name}.csv")
        try:
            size = download(url, dest)
        except urllib.error.HTTPError as exc:
            print(f"{name}: HTTP {exc.code} ({'URL expirada: rode check_resource de novo' if exc.code == 403 else exc.reason})")
            failed += 1
            continue
        except Exception as exc:  # noqa: BLE001
            print(f"{name}: erro {exc}")
            failed += 1
            continue
        with open(dest, "rb") as fh:
            lines = sum(1 for _ in fh)
        print(f"{name}: {size} bytes, {max(lines - 1, 0)} linhas de dados -> {dest}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
