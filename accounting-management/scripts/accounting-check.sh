#!/usr/bin/env bash
# accounting-check.sh — Zero-dependency Bash/awk helper for accounting checks & calculations.
# Usage:
#   ./accounting-check.sh balance-check <file.csv>          (CSV columns: account,debit,credit)
#   ./accounting-check.sh equation <A> <L> <E> [Rev] [Exp] [Div]
#   ./accounting-check.sh ccc <DII> <DSO> <DPO>
#   ./accounting-check.sh break-even <fixed> <unit_price> <unit_var_cost>
#   ./accounting-check.sh depreciation <sl|ddb> <cost> <salvage> <life_years>

set -euo pipefail

cmd="${1:-help}"

case "$cmd" in
  balance-check)
    file="${2:?Usage: $0 balance-check <file.csv>}"
    if [[ ! -f "$file" ]]; then
      echo "Error: File not found: $file" >&2
      exit 2
    fi
    awk -F',' '
      NR == 1 && tolower($2) ~ /debit/ { next }
      NF >= 3 {
        gsub(/[[:space:]]/, "", $2)
        gsub(/[[:space:]]/, "", $3)
        dr_cents += int(($2 + 0) * 100 + 0.5)
        cr_cents += int(($3 + 0) * 100 + 0.5)
        rows++
      }
      END {
        diff = dr_cents - cr_cents
        printf "Rows: %d | Total Debit: %.2f | Total Credit: %.2f | Diff: %.2f\n", rows, dr_cents/100, cr_cents/100, diff/100
        if (diff == 0) {
          print "STATUS: BALANCED"
          exit 0
        } else {
          print "STATUS: UNBALANCED"
          exit 1
        }
      }
    ' "$file"
    ;;

  equation)
    a="${2:?Usage: $0 equation <Assets> <Liabilities> <Equity> [Revenues] [Expenses] [Dividends]}"
    l="${3:?}"
    e="${4:?}"
    rev="${5:-0}"
    exp="${6:-0}"
    div="${7:-0}"
    awk -v a="$a" -v l="$l" -v e="$e" -v rev="$rev" -v exp="$exp" -v div="$div" 'BEGIN {
      rhs = l + e + rev - exp - div
      diff = int((a - rhs) * 100 + (a >= rhs ? 0.5 : -0.5))
      printf "Assets: %.2f | L+E+Rev-Exp-Div: %.2f | Diff: %.2f\n", a, rhs, diff/100
      if (diff == 0) {
        print "STATUS: EQUATION BALANCED"
        exit 0
      } else {
        print "STATUS: EQUATION IMBALANCE"
        exit 1
      }
    }'
    ;;

  ccc)
    dii="${2:?Usage: $0 ccc <DII> <DSO> <DPO>}"
    dso="${3:?}"
    dpo="${4:?}"
    awk -v dii="$dii" -v dso="$dso" -v dpo="$dpo" 'BEGIN {
      ccc = dii + dso - dpo
      printf "DII: %.2f | DSO: %.2f | DPO: %.2f => CCC: %.2f days\n", dii, dso, dpo, ccc
    }'
    ;;

  break-even)
    fc="${2:?Usage: $0 break-even <fixed_costs> <unit_price> <unit_var_cost>}"
    p="${3:?}"
    vc="${4:?}"
    awk -v fc="$fc" -v p="$p" -v vc="$vc" 'BEGIN {
      cm = p - vc
      if (cm <= 0 || p <= 0) {
        print "Error: Unit contribution margin and price must be > 0" > "/dev/stderr"
        exit 2
      }
      cm_ratio = cm / p
      be_units = fc / cm
      be_sales = fc / cm_ratio
      printf "Unit CM: %.2f | CM Ratio: %.2f%% | Break-Even Units: %.2f | Break-Even Sales: %.2f\n", cm, cm_ratio*100, be_units, be_sales
    }'
    ;;

  depreciation)
    method="${2:?Usage: $0 depreciation <sl|ddb> <cost> <salvage> <life_years>}"
    cost="${3:?}"
    salvage="${4:?}"
    life="${5:?}"
    awk -v m="$method" -v c="$cost" -v s="$salvage" -v l="$life" 'BEGIN {
      if (l <= 0) { print "Error: life_years must be > 0" > "/dev/stderr"; exit 2 }
      if (m == "sl") {
        annual = (c - s) / l
        printf "Straight-Line Annual Depreciation: %.2f (Monthly: %.2f)\n", annual, annual/12
      } else if (m == "ddb") {
        rate = 2.0 / l
        bv = c
        for (y = 1; y <= l; y++) {
          dep = bv * rate
          if (bv - dep < s) dep = bv - s
          if (dep < 0) dep = 0
          bv -= dep
          printf "Year %d | Depr: %.2f | Ending Book Value: %.2f\n", y, dep, bv
        }
      } else {
        print "Error: method must be sl or ddb" > "/dev/stderr"
        exit 2
      }
    }'
    ;;

  *)
    sed -n '2,8p' "$0"
    ;;
esac
