# Giuga numbers and the spectral basis: must *n* be squarefree?

Paper and programs by **Walter A. Kehowski, PhD, Retd**, in collaboration with Claude (Anthropic), an AI system.

**Read the paper:** [paper/giuga-spectral-basis.pdf](paper/giuga-spectral-basis.pdf) (7 pages)

## The question in one paragraph

Write n = q₁ q₂ ⋯ q_k as a product of powers of distinct primes, k ≥ 2. The *spectral basis* of ℤₙ is
sᵢ = aᵢ·hᵢ, where hᵢ = n/qᵢ and aᵢ is the inverse of hᵢ modulo qᵢ.
If every aᵢ = 1 and n is squarefree, then n is a Giuga number (30, 858, 1722, …).

> **If every aᵢ = 1, must n be squarefree?**

Nobody knows. This repository contains what is known:

| Result | Status |
|---|---|
| The condition is the same as: {q₁, …, q_k} is a Giuga sequence of pairwise coprime prime powers | proved (Lemma 2) |
| No non-squarefree example with k ≤ 8 | exhaustive computer search |
| No non-squarefree example with k = 9 and a proper prime power among the four smallest qᵢ | partial computer search |
| A non-squarefree example needs at least 9 distinct prime factors | follows from the above |
| "Near misses" exist: exact solutions containing 5², 3² or 2² that fail in one term | found by the search |

## Quick start

You need Linux (or **WSL on Windows**, see below), Python 3 and GNU `factor`, which is part of coreutils and already installed on almost every Linux system.

```sh
git clone https://github.com/LaTeX1729/giuga-numbers
cd giuga-numbers
./reproduce.sh quick
```

That takes a few seconds, re-derives every Giuga sequence of length up to 7, and ends with `All checks passed.`

| Command | What it does | Time (2 cores) |
|---|---|---|
| `./reproduce.sh quick` | validation: all lengths k ≤ 7 | seconds |
| `./reproduce.sh k8` | the complete search for k = 8 | about 10 minutes |
| `./reproduce.sh k9` | the partial search for k = 9 | about 5 minutes |
| `./reproduce.sh all` | everything | about 15 minutes |

Each run writes its report to `out/` and compares it with the reference report in [`expected/`](expected/).
If you only want to see the results, open the files in `expected/`; nothing needs to be run.

`make help` lists the same commands as `make` targets.

### No C compiler?

`reproduce.sh` compiles `src/giuga_enum.c` if a C compiler is present. If not, it uses the prebuilt
Linux x86-64 program `bin/giuga_enum-linux-x86_64` (statically linked, no dependencies).

### Windows

Use WSL: install it with `wsl --install` from an administrator PowerShell, open the Ubuntu terminal,
then follow the quick start. (The C program uses 128-bit integers, which Microsoft's compiler does not
support, and GNU `factor` is not available natively on Windows.)

### macOS

Not tested. You would need a C compiler (Xcode command line tools; the prebuilt binary is for Linux)
and GNU `factor` under that name: `brew install coreutils` installs it as `gfactor`, so link it with
`ln -s "$(which gfactor)" /usr/local/bin/factor`.

## How to read the output

```
k = 8  (prime-power terms)
  prefixes of length 6 examined : 853765  (223256 by direct enumeration, 630509 by factoring)
  ...
  prime-power solutions          : 3
    squarefree: [2, 3, 11, 23, 31, 47137, 28282147, 3892535183]  n = 244197000982499715087866346
    ...
  NON-SQUAREFREE prime-power solutions: 0
```

The line that answers the question is the last one. A value other than `0` there would be a counterexample.
"Near misses" are exact solutions of the equation in which a proper prime power occurs but some other
term (listed after `|`) is not a prime power.

## What is in the repository

| Path | Contents |
|---|---|
| `paper/giuga-spectral-basis.pdf` | the paper |
| `paper/giuga-spectral-basis.tex` | LaTeX source (LuaLaTeX; XeLaTeX also works) |
| `paper/abstract-for-submission-form.txt` | plain-text title, abstract and comments for the ai.viXra form |
| `src/giuga_enum.c` | fast enumeration of prefixes; writes the numbers that must be factored |
| `src/giuga_verify.py` | independent re-enumeration and verification, with primality proofs |
| `bin/giuga_enum-linux-x86_64` | prebuilt `giuga_enum` for Linux x86-64 |
| `reproduce.sh`, `Makefile` | one-command reproduction |
| `expected/` | reference reports for every run |

## How the search works

Sort the terms, x₁ < x₂ < ⋯ < x_k, and look for solutions of

  1/x₁ + ⋯ + 1/x_k − 1/(x₁⋯x_k) = 1.

1. **Prefixes.** `giuga_enum` lists every admissible choice of the first k−2 terms. Each next term is
   confined to a finite interval (Lemma 6 of the paper), so the list is finite and complete.
2. **Last two terms.** With P the product of the prefix and d/P what is left of the sum, the last two
   terms a < b satisfy (d·a − P)(d·b − P) = P² − d. So they come from the divisors of P² − d,
   which GNU `factor` supplies.
3. **Verification.** `giuga_verify.py` repeats step 1 by a different method (a sieve of prime powers),
   multiplies every factorisation out, proves every prime factor prime, and checks each solution
   in exact arithmetic.

Running the programs by hand:

```sh
cc -O2 -o giuga_enum src/giuga_enum.c -lm
./giuga_enum                                # prints usage
./giuga_enum 8 4000 N8 cand8                # k = 8
cut -d' ' -f1 N8 | factor > F8
python3 src/giuga_verify.py pp 8 N8 F8

REQ=4 ./giuga_enum 9 4000 N9 cand9          # k = 9, partial
cut -d' ' -f1 N9 | factor > F9
python3 src/giuga_verify.py pp 9 4 N9 F9

python3 src/giuga_verify.py int 7           # all Giuga sequences of length 7 (expect 27)
```

## Building the paper

```sh
cd paper
lualatex giuga-spectral-basis.tex
lualatex giuga-spectral-basis.tex
```

Under LuaLaTeX the source uses New Computer Modern Book when it is installed and Latin Modern otherwise.
The PDF stored here was built with XeLaTeX and Latin Modern.

## Citing

Walter A. Kehowski, *Trivial spectral coefficients and Giuga numbers: must n be squarefree?*, 2026,
https://github.com/LaTeX1729/giuga-numbers. See also [`CITATION.cff`](CITATION.cff).

## Licence

- Paper (`paper/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Programs (`src/`, `bin/`, `reproduce.sh`, `Makefile`): MIT, see [`LICENSE`](LICENSE)

## AI disclosure

The paper was prepared in collaboration with Claude (Anthropic), an AI system. Claude proposed the
reformulation as a Giuga sequence, wrote the programs, ran the computations and drafted the text.
The author posed the question and is responsible for the content.
