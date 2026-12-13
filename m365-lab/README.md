# ☁ M365 SOC Lab — synthetic Microsoft 365 logs for Splunk

Hands-on dataset and detection pack behind **Scenarios 11–15** of the SOC Splunk Guide.

The lab simulates the Microsoft 365 tenant of a fictional company, **Corvex Logistics** (`corvex.example`): 18 employees, three weeks of normal activity, and six attack episodes. Everything is synthetic. Every IP comes from the RFC 5737 documentation ranges, and every name and ID is made up. The generator uses a fixed seed, so the hunt-lab answers never change.

## Contents

```
m365-lab/
├── generate_m365_lab_data.py      ← builds data/*.json (NDJSON, one event per line)
├── load_lab_data.sh               ← oneshot-loads every file with the right sourcetype
├── data/                          ← generated logs (7 files)
└── splunk_app/m365_soc_lab/       ← drop into $SPLUNK_HOME/etc/apps/
    ├── default/indexes.conf       ← index=m365
    ├── default/props.conf         ← JSON parsing + timestamps for the 7 sourcetypes
    ├── default/savedsearches.conf ← 15 detections (disabled)
    └── lookups/corp_egress_ips.csv← corporate egress / VPN IPs
```

| File | Sourcetype | Events |
|---|---|---|
| entra_signin.json | `azure:aad:signin` | 801 |
| entra_audit.json | `azure:aad:audit` | 14 |
| entra_riskdetection.json | `azure:aad:identity_protection:riskdetection` | 6 |
| entra_risky_user.json | `azure:aad:identity_protection:risky_user` | 2 |
| o365_management_activity.json | `o365:management:activity` | 1114 |
| o365_messagetrace.json | `o365:reporting:messagetrace` | 147 |
| intune_audit.json | `o365:graph:intune` | 10 |

## Setup

```bash
cp -r m365-lab/splunk_app/m365_soc_lab $SPLUNK_HOME/etc/apps/
$SPLUNK_HOME/bin/splunk restart
SPLUNK_HOME=/opt/splunk ./m365-lab/load_lab_data.sh
```

Then, in Splunk Search with the time range set to **All time**:

```spl
index=m365 | stats count by sourcetype
```

No CLI? Go to *Settings → Add Data → Upload*, upload each file, choose its sourcetype from the table above and set the index to `m365`. The app still has to be installed first so the parsing rules apply.

## Attack episodes

| # | Scenario | Story |
|---|---|---|
| A | 11, 12, 13 | Password spray → Finance mailbox takeover → inbox rules, external forwarding, internal phishing |
| B | 12 | Throttled brute force against the HR director |
| C | 12 | MFA fatigue on an IT admin → backdoor Global Admin, SMS MFA, OAuth app consent |
| D | 12 | Anonymizer sign-ins blocked by Conditional Access |
| E | 14 | SharePoint bulk download with rclone + OneNote lure shared with partners |
| F | 15 | Intune admin abuse: scripts to All devices, script deletion, mass wipe |

The dataset also contains deliberate **false positives** for practice: office typos that look like a spray over a long window, a corporate-VPN traveller and a benign low-risk OAuth consent.

## Using the detections in production

1. Replace `index=m365` with your M365 index(es).
2. Replace `corvex\.example` with your accepted domains.
3. Put your egress and VPN ranges in `lookups/corp_egress_ips.csv`.
4. Enable the `M365 - …` searches and tune their thresholds.

Typical onboarding: Splunk Add-on for Microsoft Cloud Services (Entra ID via Event Hub), Splunk Add-on for Microsoft Office 365 (Unified Audit Log, message trace), and a Graph API input for Intune `deviceManagement/auditEvents`.

> For educational and defensive security use.
