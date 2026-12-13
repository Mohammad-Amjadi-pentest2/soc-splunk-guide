// Shared navigation data for all pages
const NAV_SCENARIOS = [
  { num:'01', title:'Brute Force & Password Spraying', href:'scenarios/01-brute-force.html', sev:'c' },
  { num:'02', title:'DNS Tunneling & DGA Detection', href:'scenarios/02-dns-analysis.html', sev:'c' },
  { num:'03', title:'Lateral Movement Detection', href:'scenarios/03-lateral-movement.html', sev:'c' },
  { num:'04', title:'Data Exfiltration Detection', href:'scenarios/04-data-exfiltration.html', sev:'c' },
  { num:'05', title:'Alert Triage in Splunk ES', href:'scenarios/05-alert-triage.html', sev:'c' },
  { num:'06', title:'User Behavior Analytics (UEBA)', href:'scenarios/06-ueba.html', sev:'h' },
  { num:'07', title:'PowerShell & LOLBins Analysis', href:'scenarios/07-powershell-lolbins.html', sev:'h' },
  { num:'08', title:'IOC Hunting in Splunk', href:'scenarios/08-ioc-hunting.html', sev:'h' },
  { num:'09', title:'Persistence Mechanisms', href:'scenarios/09-persistence.html', sev:'h' },
  { num:'10', title:'Incident Documentation', href:'scenarios/10-incident-reporting.html', sev:'m' },
  { num:'11', title:'Cloud Account Takeover', href:'scenarios/m365-11-cloud-account-takeover.html', sev:'c' },
  { num:'12', title:'Entra ID Attacks', href:'scenarios/m365-12-entra-id-attacks.html', sev:'c' },
  { num:'13', title:'Exchange Online BEC', href:'scenarios/m365-13-exchange-bec.html', sev:'c' },
  { num:'14', title:'SharePoint Exfil & Sharing', href:'scenarios/m365-14-sharepoint-exfil.html', sev:'h' },
  { num:'15', title:'Intune Admin Abuse', href:'scenarios/m365-15-intune-abuse.html', sev:'c' },
  { num:'☁', title:'M365 Cheat Sheet & Lab', href:'scenarios/m365-cheatsheet.html', sev:'m' },
];
