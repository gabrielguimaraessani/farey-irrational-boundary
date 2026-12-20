#!/usr/bin/env python3
"""Certificados finitos da fronteira, com c=1, B=0 e a regra original.

Só usa inteiros. Não lê código histórico nem depende do diretório corrente.
"""

import csv
from math import gcd, isqrt
from pathlib import Path

DADOS = Path(__file__).resolve().parent.parent / "dados"


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def ler(nome):
    with (DADOS / nome).open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def teto_cubico(n):
    inferior, superior = 0, 1
    while superior**3 < n:
        superior *= 2
    while superior - inferior > 1:
        meio = (inferior + superior) // 2
        if meio**3 >= n:
            superior = meio
        else:
            inferior = meio
    return superior


def piso_produto(abertura, n):
    """Piso de R*n. O piso interno preserva o externo na divisão por 2."""
    if abertura == "raiz2":
        return isqrt(2 * n * n)
    if abertura == "R5":
        return (5 * n + isqrt((5**2 + 4) * n * n)) // 2
    raise ValueError("Abertura desconhecida")


def admissiveis(abertura, corte):
    for v in range(1, isqrt(corte) + 1):
        maior = min(corte // v, piso_produto(abertura, v))
        for u in range(v, maior + 1):
            if gcd(u, v) == 1:
                yield u, v


def regra(produto_n):
    if produto_n % 2 == 0:
        return 2, 1
    if produto_n % 4 == 1:
        return 4, 2
    if produto_n % 8 == 3:
        return 8, 4
    return 8, 0


def coluna(n, alvo, u, v):
    k = u * v
    passo, residuo = regra(k * n)
    teto_h = v * alvo + (u * n + alvo - 1) // alvo
    teto_p = 1 + isqrt(4 * k * n - 1)
    anterior = teto_h - 1 - (teto_h - 1 - residuo) % passo
    j = max(0, anterior - teto_p)
    return u, v, passo, residuo, teto_h, teto_p, anterior, j, k * j * j


def intervalo(n, u, v, indice, direita):
    """Resolve a inequação quadrática sem passar pelo índice do extremo."""
    k = u * v
    passo, residuo = regra(k * n)
    p = isqrt(4 * k * n)
    if p * p < 4 * k * n:
        p += 1
    camada = isqrt(indice // k)
    if direita or k * camada**2 < indice:
        camada += 1
    minimo = p + camada
    teto = minimo + (residuo - minimo) % passo
    discriminante = teto**2 - 4 * k * n
    exigir(discriminante >= 0, "Discriminante negativo")
    largura = isqrt(discriminante)
    return (teto - largura + 2 * v - 1) // (2 * v), (teto + largura) // (2 * v)


def lacunas(n, alvo, pares, indice, direita):
    abertos = []
    proximo = isqrt(n) + 1
    trechos = sorted(intervalo(n, u, v, indice, direita) for u, v in pares)
    for inicio, fim in trechos:
        if fim < proximo or inicio > alvo or inicio > fim:
            continue
        if inicio > proximo:
            abertos.append((proximo, inicio - 1))
        proximo = max(proximo, fim + 1)
        if proximo > alvo:
            break
    if proximo <= alvo:
        abertos.append((proximo, alvo))
    return abertos


def ultimo_por_ordem(abertura, corte):
    """Segundo cálculo da última fração, usando só a ordem L do manuscrito."""
    melhor_u, melhor_v = 1, 1
    v = 1
    while True:
        u = piso_produto(abertura, v)
        if u * v > corte:
            return melhor_u, melhor_v
        if u * melhor_v > melhor_u * v:
            divisor = gcd(u, v)
            melhor_u, melhor_v = u // divisor, v // divisor
        v += 1


def conferir(caso, referencia):
    n = int(caso["N"])
    exigir(n > 0 and n % 2 == 1 and n.bit_length() < 1024, "N fora do domínio")
    abertura, teste = caso["abertura"], caso["teste"]
    exigir(teste in ("setor", "extremo"), "Teste indefinido")
    corte = teto_cubico(n)
    alvo = isqrt(piso_produto(abertura, n))
    exigir((corte - 1)**3 < n <= corte**3, "Corte incorreto")
    pares, colunas = [], []
    ultimo = (1, 1)
    melhor = None
    quantidade = 0
    for u, v in admissiveis(abertura, corte):
        quantidade += 1
        linha = coluna(n, alvo, u, v)
        if melhor is None or linha[-1] < melhor[-1]:
            melhor = linha
        if u * ultimo[1] > v * ultimo[0]:
            ultimo = (u, v)
        if teste == "setor":
            pares.append((u, v))
        if abertura == "R5":
            colunas.append(linha)
    exigir(melhor is not None, "Lista vazia")
    indice = melhor[-1]
    for campo, valor in [("X", corte), ("Q", alvo), ("pares", quantidade), ("J", indice)]:
        if caso[campo]:
            exigir(valor == int(caso[campo]), f"{n}, {campo} diverge da fonte")
    exigir(ultimo == ultimo_por_ordem(abertura, corte), "Divergência no último centro")
    exigir((16 * indice)**3 > n, "O índice deveria estar acima do patamar")
    print(f'{caso["fonte"]} | R={abertura} | N={n} | J={indice} | última fração conferida')
    if teste == "extremo":
        print("  Mínimo por enumeração integral do extremo. Sem teste de união global.")
        return
    if abertura == "R5":
        ordenadas = sorted(colunas, key=lambda item: item[-1])
        exigir(ordenadas[:len(referencia)] == referencia, "Tabela de concorrentes divergente")
        exigir(ultimo == (31, 6) and melhor[:2] == (5, 1), "Concorrente incorreto")
        print("  As três primeiras linhas da nota de origem coincidem. Última 31/6, vencedora 5/1.")
    faltam = lacunas(n, alvo, pares, indice, False)
    depois = lacunas(n, alvo, pares, indice, True)
    exigir(faltam and faltam[-1][1] == alvo, "Q deveria faltar na igualdade")
    exigir(not depois, "A união deveria cobrir o setor à direita")
    if abertura == "R5":
        exigir(faltam == [(31166, 31167)], "Lacunas da nota de origem divergentes")
    print(f"  {quantidade} direções | na igualdade faltam {faltam} | à direita não há lacunas")


def main():
    casos = ler("casos.csv")
    referencia = [tuple(map(int, linha.values())) for linha in ler("concorrentes.csv")]
    exigir(len(casos) == 4 and len({c["N"] for c in casos}) == 4, "Casos ausentes ou repetidos")
    exigir(len(referencia) == 3, "Tabela de concorrentes incompleta")
    print("VERIFICAÇÃO FINITA | c=1 | B=0 | regra original | aritmética inteira")
    for caso in casos:
        conferir(caso, referencia)
    print("OK | Cobertura e extremos conferidos nos casos indicados.")


if __name__ == "__main__":
    main()
