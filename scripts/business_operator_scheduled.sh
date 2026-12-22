#!/data/data/com.termux/files/usr/bin/bash
# Weekly autonomous business cycle for StarNet (2026-12-22). Runs: performance snapshot → one full cycle → digest.
# The cycle never spends, never touches Etsy and never sets a price: it ends at awaiting_owner_approval with a packet,
# registers the product in the Central Outbox and writes Download/<business>-operator-digest.md for the owner.
# Agents run at $0 (profile cost_mode "zero": Codex; the runner aborts any run that books more than $0.01).
# A second cycle never starts while one is running (lock). Remove the crontab line to stop the schedule.
BUSINESS="${1:-litedesignz}"
set -a; . "$HOME/.config/starnet/env"; set +a
cd "$HOME/starnet" || exit 1
LOG="$HOME/.local/state/starnet/business-operator.log"
{
  echo "=== $(date '+%F %T') scheduled cycle ($BUSINESS)"
  python3 -u -I scripts/business_operator.py performance --business "$BUSINESS"
  python3 -u -I scripts/business_operator.py cycle --business "$BUSINESS"; echo "cycle exit $?"
  python3 -I scripts/business_operator.py digest --business "$BUSINESS" > /dev/null
} >> "$LOG" 2>&1
