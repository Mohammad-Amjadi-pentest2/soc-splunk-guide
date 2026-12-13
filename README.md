# 🛡️ SOC Splunk Reference Guide

[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Live-00e5c3?style=flat-square&logo=github)](https://mohammad-amjadi-pentest2.github.io/soc-splunk-guide/)
[![Scenarios](https://img.shields.io/badge/Scenarios-15-blue?style=flat-square)](https://mohammad-amjadi-pentest2.github.io/soc-splunk-guide/)
[![SPL Queries](https://img.shields.io/badge/SPL%20Queries-90%2B-green?style=flat-square)](https://mohammad-amjadi-pentest2.github.io/soc-splunk-guide/)
[![MITRE ATT&CK](https://img.shields.io/badge/MITRE%20ATT%26CK-Mapped-red?style=flat-square)](https://attack.mitre.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

A comprehensive threat detection playbook for SOC analysts working with **Splunk Enterprise Security**.
Covers 10 core attack scenarios plus a **Microsoft 365 cloud module** (5 scenarios) with production-ready SPL queries, a hands-on hunt lab on synthetic data, operational runbooks, and full MITRE ATT&CK mapping.

---

## 🌐 Live Site

**[https://mohammad-amjadi-pentest2.github.io/soc-splunk-guide/](https://mohammad-amjadi-pentest2.github.io/soc-splunk-guide/)**

---

## ✨ Features

| Feature | Description |
|---|---|
| **10 Core Scenarios** | Brute Force, DNS, Lateral Movement, Exfiltration, Triage, UEBA, PowerShell, IOC Hunting, Persistence, Reporting |
| **Copy SPL Queries** | One-click copy to clipboard for every SPL query |
| **3-Layer Structure** | UNDERSTAND → DETECT → ACT for each scenario (M365 module adds a 4th layer: HUNT LAB) |
| **M365 Hunt Lab** | Synthetic Entra ID / Exchange / SharePoint / Intune dataset, Splunk app and 15 ready-to-enable detections |
| **Operational Runbooks** | Step-by-step response checklists with interactive checkboxes |
| **TP/FP Decision Trees** | Structured logic for alert triage decisions |
| **MITRE ATT&CK Links** | Click any technique ID to open directly in ATT&CK |
| **Dark / Light Mode** | Toggle with persistent localStorage |
| **Mobile Responsive** | Full sidebar on desktop, collapsible on mobile |
| **Keyboard Shortcuts** | `Ctrl+K` to search, `←/→` to navigate scenarios |
| **Print / Export** | Clean PDF export for any scenario |

---

## 📋 Scenarios

| # | Scenario | Severity | Key Detection |
|---|---|---|---|
| 01 | Authentication & Brute Force | 🔴 CRITICAL | EventID 4625, 4740 |
| 02 | DNS Tunneling & DGA | 🔴 CRITICAL | NXDOMAIN rate, subdomain length |
| 03 | Lateral Movement | 🔴 CRITICAL | EventID 4624 Logon_Type=10, 7045 |
| 04 | Data Exfiltration | 🔴 CRITICAL | bytes_out anomaly, unapproved upload |
| 05 | Alert Triage in Splunk ES | 🔴 CRITICAL | index=notable, urgency scoring |
| 06 | User Behavior Analytics | 🟠 HIGH | After-hours, impossible travel |
| 07 | PowerShell & LOLBins | 🟠 HIGH | Sysmon EventID 1, risk scoring |
| 08 | IOC Hunting | 🟠 HIGH | 90-day lookback, SHA256 hash |
| 09 | Persistence Mechanisms | 🟠 HIGH | Sysmon EventID 13, EventID 4698 |
| 10 | Incident Documentation | 🟡 MEDIUM | Timeline SPL, executive reporting |

### ☁ Microsoft 365 Cloud Module

| # | Scenario | Severity | Key Detection |
|---|---|---|---|
| 11 | Cloud Account Takeover — Entra ID to M365 | 🔴 CRITICAL | Fail-then-succeed, single-factor success, unified timeline |
| 12 | Entra ID Identity Attacks | 🔴 CRITICAL | Spray vs. slow brute force, MFA fatigue 500121, role grants, OAuth consent |
| 13 | Exchange Online BEC | 🔴 CRITICAL | New-InboxRule, Set-Mailbox forwarding, MailItemsAccessed, internal phishing |
| 14 | SharePoint Exfil & Weaponised Sharing | 🟠 HIGH | rclone bulk download, AddedToSecureLink, CorrelationId link-use |
| 15 | Intune Admin Abuse | 🔴 CRITICAL | Risky Intune sign-in, scripts to All devices, wipe → hostname |
| ☁ | M365 Cheat Sheet & Splunk Lab | REF | Sourcetypes, error codes, SPL patterns, lab setup |

Run the hunt labs on your own Splunk: see [`m365-lab/README.md`](m365-lab/README.md).

---

## 📁 Repository Structure

```
soc-splunk-guide/
├── index.html                     ← Main dashboard
├── README.md
├── LICENSE
├── assets/
│   ├── css/style.css              ← Dark cybersecurity theme
│   └── js/main.js                 ← Copy SPL, search, dark mode
└── scenarios/
    ├── 01-brute-force.html
    ├── 02-dns-analysis.html
    ├── 03-lateral-movement.html
    ├── 04-data-exfiltration.html
    ├── 05-alert-triage.html
    ├── 06-ueba.html
    ├── 07-powershell-lolbins.html
    ├── 08-ioc-hunting.html
    ├── 09-persistence.html
    ├── 10-incident-reporting.html
    ├── m365-11-cloud-account-takeover.html
    ├── m365-12-entra-id-attacks.html
    ├── m365-13-exchange-bec.html
    ├── m365-14-sharepoint-exfil.html
    ├── m365-15-intune-abuse.html
    └── m365-cheatsheet.html
m365-lab/
├── generate_m365_lab_data.py          ← synthetic M365 log generator
├── load_lab_data.sh                   ← load into Splunk (index=m365)
├── data/                              ← NDJSON logs, 7 sourcetypes
└── splunk_app/m365_soc_lab/           ← props, index, lookup, 15 detections
```

---

## 📚 References

- [MITRE ATT&CK Framework](https://attack.mitre.org/)
- [Splunk Documentation](https://docs.splunk.com/)
- [Sysmon Configuration](https://github.com/SwiftOnSecurity/sysmon-config)
- [CISA Alerts](https://www.cisa.gov/news-events/cybersecurity-advisories)
- [Microsoft Entra ID sign-in log schema](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-ins)
- [Microsoft Purview audit log activities](https://learn.microsoft.com/en-us/purview/audit-log-activities)

---

## 📄 License

MIT License — free to use, modify, and distribute.

> **⚠️ Disclaimer:** All SPL queries are for educational and defensive security purposes only.
> Replace `index=*` with your production indexes before deploying.
