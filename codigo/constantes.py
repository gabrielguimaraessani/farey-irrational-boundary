#!/usr/bin/env python3
"""Limites racionais para F7 e contas algébricas de F6 e F9.

As únicas operações de raiz são pisos inteiros. Não se usa ponto flutuante.
"""

from fractions import Fraction as Fracao
from math import isqrt

# Parâmetros de precisão do verificador, sem papel nas hipóteses matemáticas.
ESCALA = 10**32
TERMOS = 32
PREFIXO = "00090812812"  # nota de origem, p. 11, algarismos depois da vírgula.


def exigir(condicao, mensagem):
    if not condicao:
        raise ArithmeticError(mensagem)


def raiz(n):
    piso = isqrt(n * ESCALA**2)
    exigir(piso**2 <= n * ESCALA**2 < (piso + 1)**2, "Raiz fora do intervalo")
    return Fracao(piso, ESCALA), Fracao(piso + 1, ESCALA)


def log_pontual(y):
    """Encerra log(y) pela série de 2 atanh(r) com resto geométrico."""
    exigir(y > 1, "A série aqui requer y > 1")
    r = (y - 1) / (y + 1)
    soma = 0
    potencia = r
    for k in range(TERMOS):
        soma += 2 * potencia / (2 * k + 1)
        potencia *= r * r
    cauda = 2 * potencia / ((2 * TERMOS + 1) * (1 - r * r))
    return soma, soma + cauda


def log_intervalo(inferior, superior):
    exigir(inferior <= superior, "Intervalo invertido")
    return log_pontual(inferior)[0], log_pontual(superior)[1]


def verificar_extremos():
    baixo, alto = raiz(2)
    _, cinco_alto = raiz(5)
    phi_alto = (1 + cinco_alto) / 2
    exigir((1 + phi_alto)**3 < 20, "Falha no majorante da razão áurea")
    c_min = Fracao(3, 4)
    # Os dois lados são positivos. Elevar ao quadrado elimina c^(3/2).
    exigir((1 + 1 / baixo)**6 < 8**2 * c_min**3, "Recorde intermediário")
    exigir((2 + alto)**6 < 64**2 * c_min**3, "Recorde principal")
    exigir(9 - 4 * alto > 0 and 7 - (9 - 4 * baixo)**2 / 4 > 4,
           "Mínimo do polinômio de exclusão")
    # Em c=1 a janela é não vazia e a banda fica separada.
    exigir((2 + baixo)**3 > 32 and 2 + alto < 4, "Janela em c=1")
    # Em c=c1, a anulação da derivada logarítmica se reduz, após
    # multiplicar por R(1+R)(2+R), a R^2-2. Pares dão a+b*sqrt(2).
    def vezes(x, y):
        a, b = x
        c, d = y
        return a*c + 2*b*d, a*d + b*c

    exigir(vezes((0, 1), (3, 2)) == vezes((1, 1), (2, 1)),
           "Cancelamento da derivada na ponta crítica")
    print("F7 | razão áurea, dois tipos de recorde de raiz de dois e exclusão de rivais OK")
    print("F7 | janela separada em c=1 e derivada nula em c=c1 OK")


def verificar_pesos():
    classes = (1, 3, 5, 7)
    passos = {1: 4, 3: 8, 5: 4, 7: 8}
    for produto in classes:
        residuos = [(produto * n) % 8 for n in classes]
        exigir(sorted(residuos) == list(classes), "As classes não foram permutadas")
        peso = sum(Fracao(1, passos[r]) for r in residuos) / len(classes)
        exigir(peso == Fracao(3, 16), "Peso modular incorreto")
    print("F7 | média de 1/sigma nas quatro classes ímpares para cada K ímpar = 3/16")


def verificar_massa():
    baixo, alto = raiz(2)
    # z=(h/l)^3=(2+sqrt(2))^3/32, log(lambda)=2 log(1+sqrt(2)).
    zi, zs = (2 + baixo)**3 / 32, (2 + alto)**3 / 32
    lzi, lzs = log_intervalo(zi, zs)
    li, ls = log_intervalo(1 + baixo, 1 + alto)
    exigir(zi - 1 - lzs > 0 and li > 0, "Numerador ou denominador não positivo")
    inf = (zi - 1 - lzs) / (32 * ls)
    sup = (zs - 1 - lzi) / (32 * li)
    casas = len(PREFIXO)
    base = 10**casas
    digitos = int(PREFIXO)
    exigir(inf < sup, "Limites invertidos")
    exigir(digitos < inf * base < sup * base < digitos + 1,
           "O intervalo não certifica o prefixo decimal da nota de origem")
    print(f"F7 | p(1) = 0,{PREFIXO}… | {casas} casas por truncamento certificadas")
    print(f"     0 < 10^{casas} p(1) - {digitos} < 1 | {TERMOS} termos e resto positivo limitado")


def verificar_perfis():
    # x(1-x)=1/4-(x-1/2)^2, em 0<=x<=1. O restante é álgebra racional.
    produto = Fracao(1, 2) * (1 - Fracao(1, 2))
    exigir(16 * produto**2 == 1, "Normalização do perfil de F6")
    exigir(produto**2 / 4 == Fracao(1, 64), "Constante do topo de F9")
    area = (Fracao(1, 2) - Fracao(2, 3) + Fracao(1, 4)) / 4
    exigir(area == Fracao(1, 48) and area / 2 == Fracao(1, 96), "Integral de F9")
    print("F6 | valor do perfil em x=1/2 = 1")
    print("F9 | topo do perfil = 1/64 | integral = 1/48 | coeficiente da média = 1/96")
    print("OK | Contas finitas. Nenhuma equidistribuição ou passagem ao limite foi testada.")


if __name__ == "__main__":
    verificar_extremos()
    verificar_pesos()
    verificar_massa()
    verificar_perfis()
