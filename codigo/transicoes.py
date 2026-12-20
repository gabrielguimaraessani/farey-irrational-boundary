#!/usr/bin/env python3
"""Testes exatos de F6 e F8. Não há prova estatística por amostragem."""

from math import gcd, isqrt

from cobertura import admissiveis, coluna, exigir, ler, piso_produto, teto_cubico

# nota de origem, p. 6. Depois do prefixo, a cauda é a razão áurea.
PREFIXO = (1, 2, 16, 2, 64, 2, 256, 2, 1024)


def normalizar(a, b, d):
    """Representa (a+b*sqrt(5))/d com denominador positivo."""
    divisor = gcd(gcd(a, b), d)
    if d < 0:
        divisor = -divisor
    return a // divisor, b // divisor, d // divisor


def piso(a, b, d):
    """Piso de um elemento quadrático. Para b<0 a raiz é irracional."""
    exigir(d > 0, "Denominador inválido")
    parte = isqrt(5 * b * b)
    if b < 0:
        parte = -parte - 1
    return (a + parte) // d


def inverso(a, b, d):
    return normalizar(d * a, -d * b, a * a - 5 * b * b)


def abertura_perfil():
    valor = (1, 1, 2)
    for digito in reversed(PREFIXO):
        a, b, d = inverso(*valor)
        valor = normalizar(digito * d + a, b, d)
    return valor


def convergentes():
    p0, q0, p1, q1 = 0, 1, 1, 0
    for i, digito in enumerate(PREFIXO):
        p0, p1 = p1, digito * p1 + p0
        q0, q1 = q1, digito * q1 + q0
        if i % 2 == 1:
            yield p1, q1, PREFIXO[i + 1]


def inferior(ordem, valor):
    """Insere mediantes com a ordem dada, sem usar o inverso modular."""
    r, t, d = valor
    u, v, a, b = 1, 1, 2, 1
    exigir(piso(r, t, d) == 1, "Setor inesperado")
    while v + b <= ordem:
        w, z = u + a, v + b
        if w <= piso(z * r, z * t, d):
            u, v = w, z
        else:
            a, b = w, z
    exigir(a*v - b*u == 1 and v <= ordem and b <= ordem, "Vizinhos inválidos")
    return u, v


def conferir_perfil():
    r, t, d = abertura_perfil()
    for a, b, proximo in convergentes():
        # e=a-bR=b*Delta. Comparamos expressões de denominador comum d.
        e0, e1 = a*d - b*r, -b*t
        exigir(piso(e0, e1, d) >= 0 and gcd(a, b) == 1, "Convergente não superior")
        i0, i1, den = inverso(e0, e1, d)
        corte = piso(i0, i1, den)
        meio = piso(i0, i1, 2 * den)
        for ordem in (meio, corte, corte + 1):
            u, v = inferior(ordem, (r, t, d))
            # bg_L=b(vR-u). O alvo linear é max(0,1-L*e).
            g0, g1 = b*(v*r-u*d), b*v*t
            alvo0, alvo1 = (d-ordem*e0, -ordem*e1) if ordem <= corte else (0, 0)
            # A testemunha tem az=1 mod b, z<=L e z<1/e.
            limite = min(ordem, corte)
            z = limite - (limite - pow(a, -1, b)) % b
            exigir(0 < z <= limite < z+b, "Falha na escolha de z")
            teste0, teste1 = d-z*e0, -z*e1
            # O piso é não negativo exatamente quando o número é não negativo.
            exigir(piso(g0-alvo0, g1-alvo1, d) >= 0, "Falha do minorante")
            exigir(piso(teste0-g0, teste1-g1, d) >= 0, "Testemunha abaixo do mínimo")
            exigir(piso(alvo0+b*e0-teste0, alvo1+b*e1-teste1, d) >= 0,
                   "Erro maior que delta")
        print(f"F6 | dígito {proximo} | corte médio e duas ordens adjacentes à transição OK")


def periodo_modular(inteiro, digito):
    """Primeiro retorno de (V,U) mod 8 em índices pares, para cauda constante."""
    inicial = (inteiro, 1, inteiro*digito + 1, digito)
    estado = tuple(x % 8 for x in inicial)
    vistos = set()
    while estado not in vistos:
        vistos.add(estado)
        u, v, a, b = estado
        exigir((a*v-b*u) % 8 == 1, "Base não unimodular")
        if (inteiro, digito) == (1, 2):
            exigir(u*v % 2 == 1, "Principal de raiz de dois com produto par")
        w, z = u + digito*a, v + digito*b
        estado = (w % 8, z % 8, (a + digito*w) % 8, (b + digito*z) % 8)
    exigir(estado == tuple(x % 8 for x in inicial), "Retorno fora do estado inicial")
    return len(vistos)


def conferir_fases():
    for nome, parte, digito in [("phi", 1, 1), ("raiz2", 1, 2), ("R5", 5, 5)]:
        periodo = periodo_modular(parte, digito)
        print(f"F8 | {nome} | primeiro retorno da base módulo oito em {periodo} transições")
    caso, = [c for c in ler("casos.csv") if c["abertura"] == "R5"]
    n = int(caso["N"])
    exigir(n > 0 and n % 2 and n.bit_length() < 1024, "N fora do domínio")
    alvo = isqrt(piso_produto("R5", n))
    exigir(alvo == int(caso["Q"]), "Alvo de R5 incorreto")
    # As fases são racionais de denominador Q. V,U são os convergentes iniciais.
    u, v = 5, 1
    a, b = 5*u + 1, 5
    x = (v * alvo**2 + u*n) % (8*alvo)
    y = (b * alvo**2 + a*n) % (8*alvo)
    quantidade = 0
    for w, z in admissiveis("R5", teto_cubico(n)):
        p, k = a*z - b*w, v*w - u*z
        exigir((p*u+k*a, p*v+k*b) == (w, z), "Mudança de base inválida")
        _, _, passo, residuo, _, _, anterior, j, _ = coluna(n, alvo, w, z)
        altura = z * alvo**2 + w*n
        exigir((p*x + k*y - altura) % (8*alvo) == 0, "Altura modular divergente")
        modulo = passo * alvo
        resto = (p*x + k*y - residuo*alvo - 1) % modulo + 1
        exigir(altura - resto == anterior * alvo, "Representante positivo incorreto")
        # No próprio teto anterior a distância ao teto estritamente inferior é sigma.
        na_face = ((anterior - residuo)*alvo - 1) % modulo + 1
        exigir(na_face == modulo, "Convenção errada na face de representante")
        # j=max(0,piso(E-D)). Verificação direta dos dois lados sem radical.
        radicando = 4*w*z*n
        if j:
            exigir(anterior >= j and (anterior - j)**2 >= radicando, "Degrau alto")
        exigir(anterior - j - 1 < 0 or (anterior - j - 1)**2 < radicando, "Degrau baixo")
        quantidade += 1
    exigir(quantidade == int(caso["pares"]), "Número de direções divergente")
    print(f"F8 | R5 | {quantidade} direções | fases, representantes e degraus OK")


if __name__ == "__main__":
    conferir_perfil()
    conferir_fases()
    print("OK | Testes finitos sem conclusão sobre equidistribuição ou pontos isolados.")
