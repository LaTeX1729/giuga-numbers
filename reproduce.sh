#!/usr/bin/env bash
# Reproduce the computations of the paper and compare them with expected/.
#
#   ./reproduce.sh quick   validation only: all lengths k <= 7       (seconds)
#   ./reproduce.sh k8      the complete search for k = 8             (about 10 minutes)
#   ./reproduce.sh k9      the partial search for k = 9              (about 5 minutes)
#   ./reproduce.sh all     everything above
#
# Needs: bash, Python 3, GNU factor (coreutils). A C compiler is optional:
# without one, the prebuilt Linux x86-64 binary in bin/ is used.
set -euo pipefail
cd "$(dirname "$0")"
MODE="${1:-quick}"
OUT=out
mkdir -p "$OUT"

die() { echo "ERROR: $*" >&2; exit 1; }
command -v python3 >/dev/null || die "python3 not found"
command -v factor  >/dev/null || die "GNU factor not found (on Windows, use WSL; on macOS, 'brew install coreutils' and use gfactor)"

# --- enumerator: build from source if possible, else use the prebuilt binary
ENUM="$OUT/giuga_enum"
if command -v cc >/dev/null 2>&1; then
  cc -O2 -o "$ENUM" src/giuga_enum.c -lm
  echo "built $ENUM from src/giuga_enum.c"
else
  ENUM=bin/giuga_enum-linux-x86_64
  echo "no C compiler found; using prebuilt $ENUM"
fi

JOBS=$( (command -v nproc >/dev/null && nproc) || echo 1 )

# factor the first column of file $1 into file $2, in parallel, keeping order
factor_file() {
  local n="$1" f="$2" tmp
  tmp=$(mktemp -d)
  cut -d' ' -f1 "$n" | split -n "l/$JOBS" - "$tmp/part."
  for p in "$tmp"/part.*; do ( factor < "$p" > "$p.out" ) & done
  wait
  cat "$tmp"/part.*.out > "$f"
  rm -rf "$tmp"
}

check() {  # compare out/$1 with expected/$1
  if diff -q "$OUT/$1" "expected/$1" >/dev/null; then
    echo "PASS  $1 matches expected/$1"
  else
    echo "FAIL  $1 differs from expected/$1:"; diff "$OUT/$1" "expected/$1" || true
    FAILED=1
  fi
}
FAILED=0

run_quick() {
  echo "== validation: Giuga sequences of length k <= 7 =="
  : > "$OUT/validation.txt"
  for k in 3 4 5 6 7; do python3 src/giuga_verify.py int "$k" >> "$OUT/validation.txt"; done
  for k in 3 4 5 6 7; do python3 src/giuga_verify.py pp  "$k" >> "$OUT/validation.txt"; done
  cat "$OUT/validation.txt"
  check validation.txt
}

run_k8() {
  echo "== k = 8, complete search =="
  echo "[1/3] enumerating prefixes ..."
  "$ENUM" 8 4000 "$OUT/N8" "$OUT/cand8"
  echo "[2/3] factoring $(wc -l < "$OUT/N8") numbers on $JOBS core(s); this is the slow step ..."
  factor_file "$OUT/N8" "$OUT/F8"
  echo "[3/3] independent verification ..."
  python3 src/giuga_verify.py pp 8 "$OUT/N8" "$OUT/F8" | tee "$OUT/k8.txt"
  check k8.txt
}

run_k9() {
  echo "== k = 9, partial search (proper prime power among the four smallest terms) =="
  echo "[1/3] enumerating prefixes ..."
  REQ=4 "$ENUM" 9 4000 "$OUT/N9" "$OUT/cand9"
  echo "[2/3] factoring $(wc -l < "$OUT/N9") numbers on $JOBS core(s) ..."
  factor_file "$OUT/N9" "$OUT/F9"
  echo "[3/3] independent verification ..."
  python3 src/giuga_verify.py pp 9 4 "$OUT/N9" "$OUT/F9" | tee "$OUT/k9-partial.txt"
  check k9-partial.txt
}

case "$MODE" in
  quick) run_quick ;;
  k8)    run_k8 ;;
  k9)    run_k9 ;;
  all)   run_quick; run_k8; run_k9 ;;
  *)     die "unknown mode '$MODE' (use quick, k8, k9 or all)" ;;
esac

if [ "$FAILED" = 0 ]; then echo "All checks passed."; else echo "Some checks FAILED."; exit 1; fi
