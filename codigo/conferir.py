#!/usr/bin/env python3
"""Confere integridade e repete os controles em memória, sem alterar os registros."""

import difflib
import hashlib
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROGRAMAS = ("cobertura", "constantes", "transicoes")


def conferir_arquivos():
    linhas = (AQUI / "arquivos.sha256").read_text(encoding="utf-8").splitlines()
    esperados = {"../dados/casos.csv", "../dados/concorrentes.csv", "conferir.py"}
    for nome in PROGRAMAS:
        esperados.update({f"{nome}.py", f"saidas/{nome}.txt"})
    for linha in linhas:
        esperado, caminho = linha.split("  ", 1)
        if caminho not in esperados:
            raise SystemExit(f"Entrada inesperada ou repetida no manifesto de arquivos locais: {caminho}")
        esperados.remove(caminho)
        obtido = hashlib.sha256((AQUI / caminho).read_bytes()).hexdigest()
        if obtido != esperado:
            raise SystemExit(f"SHA-256 divergente em {caminho}")
    if esperados:
        raise SystemExit(f"Faltam arquivos no manifesto: {sorted(esperados)}")
    print("SHA-256 dos programas, entradas e três saídas de referência OK", flush=True)


def conferir_saida(nome):
    comando = [sys.executable, "-B", "-X", "utf8", str(AQUI / f"{nome}.py")]
    execucao = subprocess.run(comando, check=True, stdout=subprocess.PIPE)
    referencia = (AQUI / "saidas" / f"{nome}.txt").read_bytes()
    if execucao.stdout != referencia:
        diferencas = difflib.unified_diff(
            referencia.decode("utf-8").splitlines(keepends=True),
            execucao.stdout.decode("utf-8").splitlines(keepends=True),
            fromfile="referência",
            tofile="execução",
        )
        sys.stderr.writelines(diferencas)
        raise SystemExit(f"Saída divergente em {nome}.py")
    print(f"{nome}.py | saída idêntica byte a byte", flush=True)


if __name__ == "__main__":
    conferir_arquivos()
    for programa in PROGRAMAS:
        conferir_saida(programa)
