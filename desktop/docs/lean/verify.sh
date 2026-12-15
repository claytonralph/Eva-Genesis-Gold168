#!/bin/sh
# Builds the GOLD168 Lean formalisation and records the result in logs/.
# Requires the Lean toolchain named in lean-toolchain (install with elan). No Mathlib needed.
cd "$(dirname "$0")"
mkdir -p logs
LOG=logs/verification_$(date -u +%Y%m%dT%H%M%SZ).log
{
  echo "# GOLD168 Lean verification run, $(date -u)"
  echo "# host: $(uname -a)"
  if ! command -v lake >/dev/null 2>&1 && [ -x "$HOME/.elan/bin/lake" ]; then PATH="$HOME/.elan/bin:$PATH"; fi
  echo "## lean --version"; lean --version 2>&1; LV=$?
  if [ $LV -ne 0 ]; then echo "RESULT: NOT VERIFIED — Lean toolchain unavailable (exit $LV)"; exit 2; fi
  echo "## grep for placeholders (must be empty)"; grep -n -E '\b(sorry|admit)\b|^axiom ' Gold168/*.lean Gold168.lean || echo "none"
  echo "## lake build"; lake build 2>&1; B=$?
  if [ $B -eq 0 ]; then echo "RESULT: BUILD SUCCEEDED (see #print axioms output above)"; else echo "RESULT: BUILD FAILED (exit $B)"; fi
  exit $B
} > "$LOG" 2>&1
RC=$?
cat "$LOG"; exit $RC
