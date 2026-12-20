# Reproducing the finite verifications

First read Sections 2, 3, 7 and 9 of the [manuscript](../manuscrito/main.pdf). The four programs are new and use only the Python 3 standard library. They were run with Python 3.12.3 on Linux, with UTF-8 and LF line endings. There are no random data, no network access, no packages to install and no imported historical code. The modular inverse test uses `pow(a, -1, b)`, available in Python 3.8 or later.

## Execution

From the root of this copy, run the whole set with

```sh
python3 -B codigo/conferir.py
```

The program validates [arquivos.sha256](arquivos.sha256), runs the three verification programs with the same interpreter in UTF-8 mode and compares the outputs byte by byte with [saidas/](saidas/). Any difference stops the run with an error. The control output itself is in [saidas/conferir.txt](saidas/conferir.txt). The `-B` option avoids creating a module cache.

To inspect each computation separately, run

```sh
python3 -B codigo/cobertura.py
python3 -B codigo/constantes.py
python3 -B codigo/transicoes.py
```

Input paths are resolved relative to the scripts themselves. To check only local integrity, use `(cd codigo && sha256sum -c arquivos.sha256)`. No reproduction command overwrites the recorded outputs.

## What is checked

| Program and record | Exact method | Scope |
|---|---|---|
| [cobertura.py](cobertura.py) · [output](saidas/cobertura.txt) | Computes $X$ by binary search and $Q$ by integer roots. Enumerates $\gcd(u,v)=1$, also determines the last center from the order $L$, and minimizes $Kj^2$. | Three full-sector tests and one endpoint-only test. The table for $R_5$ additionally requires the first three rows to coincide. |
| [constantes.py](constantes.py) · [output](saidas/constantes.txt) | Uses rational fractions and bounds for $\sqrt2,\sqrt5$. Checks the records, the cancellation of the derivative at the endpoint, the class weights and the tail of the logarithm series. | Certifies 11 decimal places by truncation of $p(1)$ and the constants of the profiles of F6 and F9. |
| [transicoes.py](transicoes.py) · [output](saidas/transicoes.txt) | Works in $\mathbb Q(\sqrt5)$ with exact signs. Compares mediants and a witness by congruence. Reconstructs the modular states and the heights with common denominator $Q$. | Four upper approximations from the source note, three modular orbits and the 289 directions of the $R_5$ example. Does not determine masses of general cells. |

### Equality and the right-hand side

For $c=1$ one has $X=\lceil\sqrt[3]N\rceil$. If $R=\sqrt2$, then $\lfloor Rn\rfloor=\lfloor\sqrt{2n^2}\rfloor$. For $R_5$ the floor of $(5n+\sqrt{(5^2+4)n^2})/2$ is used. In both cases $Q=\lfloor\sqrt{\lfloor RN\rfloor}\rfloor$. The criterion that $J$ is above the plateau is equivalent to $(16J)^3>N$.

The minimum at $Q$ is compared with a second computation. The layer at equality is $\lceil\sqrt{J/K}\rceil$, and just to the right it is $\lfloor\sqrt{J/K}\rfloor+1$. The program solves $|2vq-S|\le\lfloor\sqrt{S^2-4KN}\rfloor$ for each direction, clips the intervals to the sector and returns the complement of the union as pairs of **inclusive endpoints**. The two enumerations share the domain of directions and the class rule. An independent check should also test these two elements.

### Mass and profiles

For $c=1$, set $z=(2+\sqrt2)^3/32$. The integral in the manuscript gives

$$
p(1)=\frac{z-1-\log z}{32\log(1+\sqrt2)}.
$$

The denominator $10^{32}$ of the interval for the roots and the 32 terms of the series are precision choices of this verification program. The decimal is accepted only if both rational bounds fall strictly between the same consecutive multiples of $10^{-11}$. The integral of F9 is the rational difference of three antiderivatives. No empirical average enters this verification.

For each finite upper approximant $a/b$ in the legend of the source note, write $e=a-bR$. The tests use the orders $\lfloor1/(2e)\rfloor$, $\lfloor1/e\rfloor$ and $\lfloor1/e\rfloor+1$. They check

$$
(1-Le)_+\le b g_L\le 1-ze\le (1-Le)_++be
$$

with $z$ the largest positive integer such that $z\le L$, $ze<1$ and $az\equiv1\bmod b$. The program does not attempt to reproduce the maxima of the plot on a grid.

### Phases and limits of the certificates

The recorded state is the pair of convergent vectors modulo eight, advancing two indices at each transition. In the three constant tails used, the position within the period of the digits is fixed. The first return of the base is not the logarithmic length $\Lambda$. For $R_5$, the test compares the original heights with $pH_V+kH_U$, checks the representative in $(0,\sigma]$, including the face of zero remainder, and decides the step using integer squares.

These computations do not prove uniformity on compact sets, joint equidistribution, absence of isolated points, or interchange of limits. The analytic argument and the indication of its pending points are in the manuscript.

## Resources

Programs and documentation prepared with AI assistance and run locally. The records are outputs of this implementation. The original programs were treated as source documents. The origin of the data and the scope of the checks are indicated in [dados/](../dados/).
