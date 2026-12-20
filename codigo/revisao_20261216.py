#!/usr/bin/env python3
"""Rodada 1. Controles exatos do parecer, independentes dos três scripts originais."""

import csv
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "dados" / "casos.csv"
# Valores do parecer, usados só depois de gerar e percorrer o setor.
ALVOS = {
    2585640546677: (1444, 1189),
    101084418406215589: (49062, 40391),
    187081479: (289, 45),
    3583274970036713431865: (1612043, 1372105),
}


def exigir(condicao, mensagem):
    if not condicao:
        raise ArithmeticError(mensagem)


def teto(a, b):
    return -(-a // b)


def abaixo(a, b, abertura):
    """Sinal do polinômio mínimo em a/b, com a,b positivos."""
    if abertura == "raiz2":
        return a * a < 2 * b * b
    if abertura == "R5":
        return a * a < 5 * a * b + b * b
    raise ValueError(abertura)


def extremo(n, abertura):
    lo, hi = 0, 3 * (isqrt(n) + 1)
    while lo + 1 < hi:
        meio = (lo + hi) // 2
        if abaixo(meio * meio, n, abertura):
            lo = meio
        else:
            hi = meio
    return lo


def corte(n):
    # Determina os bits de piso((n-1)^(1/3)), do mais alto ao mais baixo.
    piso = 0
    for bit in reversed(range((n.bit_length() + 2) // 3)):
        candidato = piso + (1 << bit)
        if candidato**3 < n:
            piso = candidato
    exigir(piso**3 < n <= (piso + 1)**3, "Corte inconsistente")
    return piso + 1


def direcoes(limite, abertura):
    yield 1, 1
    pilha = [(1, 1, 1, 0)]
    while pilha:
        a, b, c, d = pilha.pop()
        u, v = a + c, b + d
        if u * v > limite:
            continue
        pilha.append((a, b, u, v))
        if abaixo(u, v, abertura):
            yield u, v
            pilha.append((u, v, c, d))


def classe(kn):
    passo = gcd(8, 2 * (1 + kn))
    return passo, (1 + kn) % passo


def verificar_classes():
    total = 0
    tabela = [(2, 1), (4, 2), (2, 1), (8, 4),
              (2, 1), (4, 2), (2, 1), (8, 0)]
    for u in range(8):
        for v in range(8):
            if u % 2 == v % 2 == 0:
                continue
            for q in range(1, 8, 2):
                for d in range(1, 8, 2):
                    kn = u * v * q * d
                    passo, a = classe(kn)
                    exigir((passo, a) == tabela[kn % 8], "Tabela modular")
                    exigir((v * q + u * d) % passo == a, "Altura incompatível")
                    total += 1
    print(f"Classes módulo 8 | {total} quádruplas compatíveis")


def indice(n, alvo, u, v):
    k = u * v
    passo, a = classe(k * n)
    piso = isqrt(4 * k * n)
    p = piso + (piso**2 < 4 * k * n)
    primeiro = a + passo * teto(p + 1 - a, passo)
    falta = v * alvo**2 + u * n - primeiro * alvo
    if falta <= 0:
        return 0
    saltos = teto(falta, passo * alvo)
    j = primeiro + (saltos - 1) * passo - p
    return k * j**2


def lacunas(n, alvo, pares, dobro):
    """O índice de teste é dobro/2. A contagem é constante entre eventos."""
    inicio = isqrt(n) + 1
    eventos = {inicio: 0, alvo + 1: 0}
    for u, v in pares:
        k = u * v
        passo, a = classe(k * n)
        camada = 1 + isqrt((dobro - 1) // (2 * k))
        minimo = 1 + isqrt(4 * k * n - 1) + camada
        s = minimo + (a - minimo) % passo
        raio = isqrt(s * s - 4 * k * n)
        lo = max(inicio, teto(s - raio, 2 * v))
        hi = min(alvo, (s + raio) // (2 * v))
        if lo <= hi:
            eventos[lo] = eventos.get(lo, 0) + 1
            eventos[hi + 1] = eventos.get(hi + 1, 0) - 1
    abertos = 0
    anterior = inicio
    falhas = []
    for x in sorted(eventos):
        if x > anterior and abertos == 0:
            falhas.append((anterior, x - 1))
        abertos += eventos[x]
        anterior = x
    exigir(abertos == 0, "Intervalo não fechado")
    return falhas


def verificar_caso(caso):
    n, abertura = int(caso["N"]), caso["abertura"]
    exigir(n in ALVOS and n % 2 and n.bit_length() < 1024, "Instância inválida")
    limite, alvo = corte(n), extremo(n, abertura)
    setor = caso["teste"] == "setor"
    pares = []
    melhor = None
    ultima = (1, 1)
    for total, (u, v) in enumerate(direcoes(limite, abertura), 1):
        custo = indice(n, alvo, u, v)
        if melhor is None or custo < melhor:
            melhor, vencedor = custo, (u, v)
        if u * ultima[1] > v * ultima[0]:
            ultima = u, v
        if setor:
            pares.append((u, v))
    print(f"N={n} | X={limite} | Q={alvo} | direções={total} | J={melhor}")
    print(f"  última={ultima} | um minimizador={vencedor}")
    exigir((total, melhor) == ALVOS[n], "Divergência com o parecer")
    exigir(melhor == int(caso["J"]), "Divergência com o CSV")
    exigir((16 * melhor)**3 > n, "Limiar do extremo deveria superar 1/4")
    if setor:
        antes = lacunas(n, alvo, pares, 2 * melhor)
        depois = lacunas(n, alvo, pares, 2 * melhor + 1)
        print(f"  lacunas na igualdade={antes} | à direita={depois}")
        exigir(antes and antes[-1][1] == alvo and not depois, "Lados do salto")
        if abertura == "R5":
            exigir(antes == [(31166, 31167)] and ultima == (31, 6)
                   and vencedor == (5, 1), "Caso R5")
    else:
        exigir(caso["teste"] == "extremo", "Teste inválido")
        print("  Somente o extremo. Não se testou a união.")


ESCALA = 10**40
TERMOS = 420


def logaritmo(y):
    """Limites para -log(1-w) com w=1-1/y. Soma em ponto fixo dirigida."""
    w = 1 - 1 / y
    exigir(0 < w < 1, "Argumento do logaritmo")
    a, b = w.numerator, w.denominator
    num, den = ESCALA, 1
    soma = 0
    for k in range(1, TERMOS + 1):
        num *= a
        den *= b
        soma += num // (den * k)
    # Na escala inteira, a cauda é no máximo num*a/(den*(m+1)*(b-a)).
    resto = teto(num * a, den * (TERMOS + 1) * (b - a))
    return Fraction(soma, ESCALA), Fraction(soma + TERMOS + resto, ESCALA)


def decimal(n, casas):
    inteiro, parte = divmod(n, 10**casas)
    return f"{inteiro},{parte:0{casas}d}"


def verificar_massa():
    piso = isqrt(2 * ESCALA**2)
    raiz = [Fraction(piso + i, ESCALA) for i in (0, 1)]
    z0, z1 = [(2 + r)**3 / 32 for r in raiz]
    l0, l1 = [3 + 2 * r for r in raiz]
    num0 = z0 - 1 - logaritmo(z1)[1]
    num1 = z1 - 1 - logaritmo(z0)[0]
    den0, den1 = 16 * logaritmo(l0)[0], 16 * logaritmo(l1)[1]
    exigir(0 < num0 < num1 and 0 < den0 < den1, "Sinais dos intervalos")
    lo, hi = num0 / den1, num1 / den0
    casas = 30
    prefixo = int(lo * 10**casas)
    exigir(prefixo < lo * 10**casas < hi * 10**casas < prefixo + 1, "Precisão")
    print(f"{decimal(prefixo, casas)} < p(1) < {decimal(prefixo + 1, casas)}")
    for nome, a, b in [("excesso", lo, hi), ("átomo", 1 - hi, 1 - lo)]:
        arredondado = int(a * 10**9 + Fraction(1, 2))
        exigir(2 * arredondado - 1 < 2 * a * 10**9 < 2 * b * 10**9
               < 2 * arredondado + 1, "Arredondamento ambíguo")
        print(f"  {nome} | {decimal(arredondado, 7)}% por arredondamento")


if __name__ == "__main__":
    verificar_classes()
    with DADOS.open(encoding="utf-8", newline="") as arquivo:
        casos = list(csv.DictReader(arquivo))
    exigir(len(casos) == len(ALVOS) and {int(c["N"]) for c in casos} == set(ALVOS),
           "Casos ausentes ou duplicados")
    for caso in casos:
        verificar_caso(caso)
    verificar_massa()
