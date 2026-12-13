#!/usr/bin/env bash
# Load the synthetic M365 lab data into Splunk Enterprise (single instance).
# Usage:  SPLUNK_HOME=/opt/splunk ./load_lab_data.sh
# Prereq: copy splunk_app/m365_soc_lab to $SPLUNK_HOME/etc/apps/ and restart Splunk first.
set -euo pipefail
SPLUNK="${SPLUNK_HOME:-/opt/splunk}/bin/splunk"
DIR="$(cd "$(dirname "$0")" && pwd)/data"
[ -f "$DIR/entra_signin.json" ] || python3 "$(dirname "$0")/generate_m365_lab_data.py"
declare -A MAP=(
  [entra_signin.json]="azure:aad:signin"
  [entra_audit.json]="azure:aad:audit"
  [entra_riskdetection.json]="azure:aad:identity_protection:riskdetection"
  [entra_risky_user.json]="azure:aad:identity_protection:risky_user"
  [o365_management_activity.json]="o365:management:activity"
  [o365_messagetrace.json]="o365:reporting:messagetrace"
  [intune_audit.json]="o365:graph:intune"
)
for f in "${!MAP[@]}"; do
  echo "[+] $f -> sourcetype=${MAP[$f]}"
  "$SPLUNK" add oneshot "$DIR/$f" -index m365 -sourcetype "${MAP[$f]}" -host corvex-m365
done
echo "[✓] Done. In Splunk search:  index=m365 | stats count by sourcetype   (Time range: All time)"
