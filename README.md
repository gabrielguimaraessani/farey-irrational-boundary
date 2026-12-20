# The Irrational Boundary of a Farey Covering: One-Sided Approximation and Logarithmic Laws

**Author:** Gabriel Magalhães Nunes Guimarães · ORCID [0000-0001-6289-2233](https://orcid.org/0000-0001-6289-2233)  
**License:** CC-BY-4.0  
**Repository:** https://github.com/gabrielguimaraessani/farey-irrational-boundary  
**Status:** published on Zenodo (DOI: 10.5281/zenodo.25436968, https://zenodo.org/records/25436968).

One-sided criterion for the boundary of a Farey covering with irrational aperture, profile of large excursions, spectra for the golden ratio and √2, logarithmic frequency, and a two-phase law for quadratic apertures.

The manuscript (English version) is in [manuscrito/main.pdf](manuscrito/main.pdf). The supplement and code are also deposited on Zenodo: [10.5281/zenodo.25436968](https://zenodo.org/records/25436968).

## Contents

- `manuscrito/`: `main.tex`, `main.bbl`, `main.pdf` (18 pages), `figuras/espectros.tex`, `referencias.bib`.
- `codigo/`: verification programs and reference outputs; see [codigo/README.md](codigo/README.md).
- `dados/`: `casos.csv` and `concorrentes.csv`.

Notes on this public copy: names of internal notes were replaced in the copies of code, outputs and README by neutral labels, without changing any computation. The editorial control `revisao2_20261216.py` is not distributed because it compares against internal `.bak` copies.

## Reproduce the verifications

Requires Python 3.8 or later, standard library only. From the repository root:

```sh
python3 -B codigo/conferir.py
python3 -B codigo/revisao_20261216.py
```

`conferir.py` validates the hashes in `codigo/arquivos.sha256`, runs the three verification programs and compares the outputs byte by byte with `codigo/saidas/`. `revisao_20261216.py` repeats the independent checks of the first review round.

The checks are finite verifications. They do not replace checking the proofs.

## Compile the manuscript

```sh
cd manuscrito
pdflatex -no-shell-escape main.tex   # run three times in total; main.bbl is included with the sources
```

## Integrity

`MANIFESTO.sha256` lists the SHA-256 of every file in this repository:

```sh
sha256sum -c MANIFESTO.sha256
```

## Resources

The development, writing and programs were assisted by AI. Reproduction requires neither AI nor network access. Independent human mathematical review is still pending.

## License

This material is licensed under [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).
