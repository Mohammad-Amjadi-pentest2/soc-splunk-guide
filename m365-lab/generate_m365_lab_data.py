#!/usr/bin/env python3
"""
M365 SOC Lab — synthetic log generator
=======================================
Generates realistic, fully synthetic Microsoft 365 / Entra ID / Intune logs
for the fictional company "Corvex Logistics" (corvex.example).

All names, IPs (RFC 5737 documentation ranges) and IDs are fictional.
Output: one NDJSON file per Splunk sourcetype in ./data/

    python3 generate_m365_lab_data.py            # writes ./data/*.json
    python3 generate_m365_lab_data.py --out DIR

The dataset is deterministic (fixed seed) so hunt-lab answers never change.
"""
import argparse, json, os, random, uuid
from datetime import datetime, timedelta, timezone

random.seed(1365)
DOM = "corvex.example"
OFFICE_IP = "192.0.2.10"          # corporate egress (all staff work from HQ)
OFFICE = {"city": "Hamburg", "countryOrRegion": "DE"}
ALL_DEVICES_GROUP = "adadadad-808e-44e2-905a-0b7873a8a531"  # Intune virtual group "All devices"

def uid(tag=""):
    """Deterministic UUID."""
    return str(uuid.UUID(int=random.getrandbits(128)))

def ts(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond//1000:03d}Z"

def T(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)

USERS = {
 "daniel.kovacs":   ("Daniel Kovacs",   "Finance Manager"),
 "lena.moreau":     ("Lena Moreau",     "Accounts Payable"),
 "omar.haddad":     ("Omar Haddad",     "Accounts Payable"),
 "sofia.nakamura":  ("Sofia Nakamura",  "IT Administrator"),
 "marco.ortega":    ("Marco Ortega",    "HR Director"),
 "rania.haddad":    ("Rania Haddad",    "Sales"),
 "anna.lindqvist":  ("Anna Lindqvist",  "Customer Relations Manager"),
 "james.whitfield": ("James Whitfield", "CEO"),
 "peter.varga":     ("Peter Varga",     "Intune Administrator"),
 "chloe.bennett":   ("Chloe Bennett",   "Marketing"),
 "ivan.petrov":     ("Ivan Petrov",     "Logistics"),
 "nina.schulz":     ("Nina Schulz",     "Logistics"),
 "tom.baker":       ("Tom Baker",       "Warehouse Lead"),
 "eva.novak":       ("Eva Novak",       "Legal"),
 "liam.oconnor":    ("Liam OConnor",    "Procurement"),
 "maya.ross":       ("Maya Ross",       "Procurement"),
 "felix.wagner":    ("Felix Wagner",    "Engineering"),
 "julia.kraus":     ("Julia Kraus",     "Engineering"),
}
def upn(u): return f"{u}@{DOM}"
def dname(u): return USERS[u][0]

out = {k: [] for k in ["signin","audit","riskdetection","risky_user","o365","messagetrace","intune"]}

# ───────────────────────── builders ─────────────────────────
DEV_MANAGED = lambda u: {"displayName": f"CVX-{u[:3].upper()}-LT", "operatingSystem": "Windows 11",
                         "browser": "Edge 131.0", "isManaged": True, "isCompliant": True,
                         "trustType": "Azure AD joined", "deviceId": uid()}
DEV_NONE = {"displayName": "", "operatingSystem": "Windows 10", "browser": "Chrome 129.0",
            "isManaged": False, "isCompliant": False, "trustType": "", "deviceId": ""}

FAIL = {0: "", 50126: "Invalid username or password or Invalid on-premise username or password.",
        50053: "Account is locked because user tried to sign in too many times with an incorrect user ID or password.",
        50074: "Strong Authentication is required.",
        50076: "Due to a configuration change made by your administrator, or because you moved to a new location, you must use multi-factor authentication.",
        500121: "Authentication failed during strong authentication request.",
        53003: "Access has been blocked by Conditional Access policies."}

def signin(t, u, ip, loc, app="OfficeHome", code=0, ca="success", dev=None, risk="none", agg="none",
           policies=None, client="Browser", req="multiFactorAuthentication"):
    if policies is None:
        policies = [{"displayName": "Require MFA for all users", "result": "success" if code == 0 else "notApplied"},
                    {"displayName": "Block legacy authentication", "result": "notApplied"},
                    {"displayName": "Block high-risk countries", "result": "notApplied"}]
    e = {"createdDateTime": ts(t), "id": uid(), "userPrincipalName": upn(u), "userDisplayName": dname(u),
         "appDisplayName": app, "ipAddress": ip, "clientAppUsed": client,
         "status": {"errorCode": code, "failureReason": FAIL.get(code, "Other")},
         "location": dict(loc), "conditionalAccessStatus": ca,
         "appliedConditionalAccessPolicies": policies,
         "riskLevelDuringSignIn": risk, "riskLevelAggregated": agg,
         "deviceDetail": dev if dev is not None else DEV_MANAGED(u),
         "authenticationRequirement": req}
    out["signin"].append(e); return e

def audit(t, activity, initiator, targets, service="Core Directory", cat="UserManagement", op="Update",
          result="success", details=None, init_ip=None):
    ib = ({"user": {"userPrincipalName": initiator, "ipAddress": init_ip or OFFICE_IP}}
          if "@" in initiator else {"app": {"displayName": initiator}})
    e = {"activityDateTime": ts(t), "id": uid(), "activityDisplayName": activity, "category": cat,
         "loggedByService": service, "operationType": op, "result": result,
         "initiatedBy": ib, "targetResources": targets, "additionalDetails": details or []}
    out["audit"].append(e); return e

def tgt_user(u, props=None):
    return {"type": "User", "id": uid(), "displayName": dname(u) if u in USERS else u,
            "userPrincipalName": upn(u) if u in USERS else u, "modifiedProperties": props or []}

def o365(t, op, user, workload, ip, obj="", **kw):
    e = {"CreationTime": ts(t), "Id": uid(), "Operation": op, "UserId": user, "Workload": workload,
         "ClientIP": ip, "ObjectId": obj, "ResultStatus": "Succeeded", "RecordType": 1 if workload=="Exchange" else 6}
    e.update(kw); out["o365"].append(e); return e

def params(**p):
    return [{"Name": k, "Value": str(v)} for k, v in p.items()]

def trace(t, sender, rcpt, subj, ip, status="Delivered"):
    out["messagetrace"].append({"Received": ts(t), "MessageId": f"<{uid()[:18]}@{DOM}>",
        "SenderAddress": sender, "RecipientAddress": rcpt, "Subject": subj, "Status": status, "FromIP": ip,
        "Size": random.randint(18000, 64000)})

def intune(t, activity, actor, rtype, rid, newvals, rname=""):
    out["intune"].append({"activityDateTime": ts(t), "id": uid(), "activityType": activity,
        "activityResult": "Success", "componentName": "DeviceIntent" if "Script" in activity else "Devices",
        "actor": {"userPrincipalName": actor, "applicationDisplayName": "Microsoft Intune portal extension",
                  "ipAddress": None},
        "resources": [{"displayName": rname, "type": rtype, "resourceId": rid,
                       "modifiedProperties": [{"displayName": n, "oldValue": None, "newValue": v} for n, v in newvals]}]})

# ───────────────────────── baseline noise (Nov 2 - Nov 20) ─────────────────────────
start = T("2026-11-02 00:00:00")
for day in range(19):
    d = start + timedelta(days=day)
    if d.weekday() >= 5: continue
    for u in USERS:
        t0 = d + timedelta(hours=7, minutes=random.randint(30, 100), seconds=random.randint(0, 59))
        if random.random() < 0.06:  # typo then success
            signin(t0 - timedelta(seconds=40), u, OFFICE_IP, OFFICE, code=50126, ca="notApplied")
        signin(t0, u, OFFICE_IP, OFFICE)
        signin(t0 + timedelta(seconds=9), u, OFFICE_IP, OFFICE, app="One Outlook Web")
        if random.random() < 0.6:
            signin(t0 + timedelta(minutes=random.randint(5, 200)), u, OFFICE_IP, OFFICE, app="SharePoint Online Web Client Extensibility")
        # Exchange normal activity
        for _ in range(random.randint(1, 3)):
            o365(t0 + timedelta(minutes=random.randint(10, 480)), "MailItemsAccessed", upn(u), "Exchange", OFFICE_IP,
                 ClientIPAddress=OFFICE_IP, OperationCount=random.randint(1, 25), MailboxOwnerUPN=upn(u))
        if random.random() < 0.5:
            peer = random.choice([x for x in USERS if x != u])
            st = t0 + timedelta(minutes=random.randint(20, 500))
            subj = random.choice(["Weekly shipment report", "Meeting notes", "Re: Q4 forecast", "Lunch?", "Updated route plan"])
            o365(st, "Send", upn(u), "Exchange", OFFICE_IP, Item={"Subject": subj, "SizeInBytes": random.randint(9000, 90000)},
                 SaveToSentItems=True, ClientInfoString="Client=OWA")
            trace(st + timedelta(seconds=3), upn(u), upn(peer), subj, OFFICE_IP)
        # SharePoint normal
        for _ in range(random.randint(0, 3)):
            f = random.choice(["Route_Plan_Nov.xlsx", "Team_Roster.docx", "Brand_Guide.pdf", "Fleet_Costs.xlsx", "Onboarding.pptx"])
            o365(t0 + timedelta(minutes=random.randint(15, 520)), random.choice(["FileAccessed", "FileAccessed", "FileDownloaded"]),
                 upn(u), "SharePoint", OFFICE_IP, f"https://corvex.sharepoint.example/sites/Operations/Shared Documents/{f}",
                 SourceFileName=f, SourceRelativeUrl="Shared Documents", SiteUrl="https://corvex.sharepoint.example/sites/Operations/",
                 UserAgent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edg/131.0", ApplicationDisplayName="SharePoint Online Web Client Extensibility",
                 EventSource="SharePoint", CorrelationId=uid())

# Benign: corporate VPN traveller (false-positive teaching case) — Felix in Lisbon on VPN
for day in (9, 10):
    t0 = T(f"2026-11-{day:02d} 08:05:00")
    signin(t0, "felix.wagner", "198.51.100.5", {"city": "Lisbon", "countryOrRegion": "PT"})

# Benign Intune: Peter installs a legitimate app & a legit assigned script to a pilot group
intune(T("2026-11-05 10:12:00"), "createMobileApp MobileApp", upn("peter.varga"), "MobileApp", uid(), [("DisplayName", "7-Zip 24.08")], "7-Zip 24.08")
signin(T("2026-11-05 10:01:00"), "peter.varga", OFFICE_IP, OFFICE, app="Microsoft Intune portal extension")

# Device inventory (Entra audit "Add device") — needed for wipe correlation
DEVICES = {}
for i, (host, owner) in enumerate([("CVX-LPT-0417", "chloe.bennett"), ("CVX-LPT-0422", "ivan.petrov"),
                                   ("CVX-LPT-0431", "nina.schulz"), ("CVX-LPT-0450", "tom.baker"),
                                   ("CVX-PC-0096", "felix.wagner"), ("CVX-LPT-0503", "eva.novak")]):
    did = uid(); DEVICES[host] = did
    audit(T("2026-10-20 09:00:00") + timedelta(minutes=7*i), "Add device", "Device Registration Service",
          [{"type": "Device", "id": did, "displayName": host, "modifiedProperties": [
              {"displayName": "DeviceOSVersion", "oldValue": "[]", "newValue": '["10.0.22631.4460"]'},
              {"displayName": "DeviceTrustType", "oldValue": "[]", "newValue": '["AzureAd"]'}]}],
          service="Core Directory", cat="Device", op="Add", details=[{"key": "DeviceId", "value": did}, {"key": "Owner", "value": upn(owner)}])

# ═════════════════ EPISODE A — Password spray → Finance mailbox takeover (Scenario 11/12/13) ═════════════════
SPRAY_IP, SPRAY_LOC = "203.0.113.45", {"city": "Bucharest", "countryOrRegion": "RO"}
VPN_IP = "198.51.100.23"
t = T("2026-11-03 02:41:00")
targets = [u for u in USERS if u not in ("sofia.nakamura",)][:15]
for rnd in range(2):  # two passwords, every account
    for u in targets:
        t += timedelta(seconds=random.randint(4, 11))
        if u == "daniel.kovacs" and rnd == 1:
            signin(t, u, SPRAY_IP, SPRAY_LOC, code=0, ca="success", dev=dict(DEV_NONE), risk="medium", agg="medium",
                   req="singleFactorAuthentication",
                   policies=[{"displayName": "Require MFA for all users", "result": "notApplied"},
                             {"displayName": "Block legacy authentication", "result": "notApplied"},
                             {"displayName": "Block high-risk countries", "result": "notApplied"}])
            A_SUCCESS = t
        else:
            signin(t, u, SPRAY_IP, SPRAY_LOC, code=50126, ca="notApplied", dev=dict(DEV_NONE))
# NOTE: Daniel is in an MFA exclusion group ("Finance-Legacy-Scanner") — scope gap teaching point.
t = A_SUCCESS + timedelta(seconds=14)
signin(t, "daniel.kovacs", SPRAY_IP, SPRAY_LOC, app="One Outlook Web", dev=dict(DEV_NONE), risk="medium", agg="medium", req="singleFactorAuthentication")
t += timedelta(minutes=3)
audit(t, "User started security info registration", upn("daniel.kovacs"), [tgt_user("daniel.kovacs")],
      service="Authentication Methods", cat="UserManagement", op="Add",
      details=[{"key": "Method", "value": "Microsoft Authenticator App"}, {"key": "DeviceModel", "value": "SM-A536B"}], init_ip=SPRAY_IP)
t += timedelta(minutes=1, seconds=12)
audit(t, "Update user", upn("daniel.kovacs"), [tgt_user("daniel.kovacs", [
      {"displayName": "StrongAuthenticationPhoneAppDetail", "oldValue": "[]", "newValue": '[{"DeviceName":"SM-A536B"}]'}])], init_ip=SPRAY_IP)
t += timedelta(minutes=2)
audit(t, "Reset password (self-service)", upn("daniel.kovacs"), [tgt_user("daniel.kovacs")],
      service="Self-service Password Management", op="Update", init_ip=SPRAY_IP)
t += timedelta(minutes=4)
o365(t, "New-InboxRule", upn("daniel.kovacs"), "Exchange", SPRAY_IP, "daniel.kovacs\\.",
     Parameters=params(Name=".", SubjectContainsWords="payment;invoice;bank", MoveToFolder="RSS Subscriptions",
                       MarkAsRead="True", StopProcessingRules="True"), ClientInfoString="Client=OWA")
A_RULE = t
t += timedelta(minutes=1)
o365(t, "New-InboxRule", upn("daniel.kovacs"), "Exchange", SPRAY_IP, "daniel.kovacs\\Archive Sync",
     Parameters=params(Name="Archive Sync", From=f"lena.moreau@{DOM};omar.haddad@{DOM};maya.ross@{DOM}",
                       DeleteMessage="True", StopProcessingRules="True"), ClientInfoString="Client=OWA")
t += timedelta(minutes=2)
o365(t, "Set-Mailbox", upn("daniel.kovacs"), "Exchange", SPRAY_IP, upn("daniel.kovacs"),
     Parameters=params(Identity=upn("daniel.kovacs"), ForwardingSmtpAddress="smtp:ledger.k7vq@protonmail.com",
                       DeliverToMailboxAndForward="False"), ClientInfoString="Client=OWA")
t += timedelta(minutes=3)
for i in range(6):
    o365(t + timedelta(minutes=2*i), "MailItemsAccessed", upn("daniel.kovacs"), "Exchange", SPRAY_IP,
         ClientIPAddress=SPRAY_IP, OperationCount=random.randint(180, 420), MailboxOwnerUPN=upn("daniel.kovacs"),
         ClientInfoString="Client=OWA")
t += timedelta(minutes=20)
PHISH_SUBJ = "Action required: updated supplier bank details"
for r in ("lena.moreau", "omar.haddad", "maya.ross", "liam.oconnor"):
    t += timedelta(seconds=random.randint(5, 20))
    o365(t, "Send", upn("daniel.kovacs"), "Exchange", VPN_IP, Item={"Subject": PHISH_SUBJ, "SizeInBytes": 48211},
         SaveToSentItems=False, ClientInfoString="Client=OWA")
    trace(t + timedelta(seconds=2), upn("daniel.kovacs"), upn(r), PHISH_SUBJ, VPN_IP)
t_reply = t + timedelta(minutes=37)
trace(t_reply, upn("omar.haddad"), upn("daniel.kovacs"), "RE: " + PHISH_SUBJ, OFFICE_IP)
o365(t_reply + timedelta(seconds=1), "MoveToDeletedItems", upn("daniel.kovacs"), "Exchange", VPN_IP,
     Item={"Subject": "RE: " + PHISH_SUBJ, "ParentFolder": {"Path": "\\Deleted Items"}}, ClientInfoString="Client=Microsoft Exchange Inbox Rule")
o365(t_reply + timedelta(minutes=6), "MailItemsAccessed", upn("daniel.kovacs"), "Exchange", VPN_IP,
     ClientIPAddress=VPN_IP, OperationCount=1, MailboxOwnerUPN=upn("daniel.kovacs"), ClientInfoString="Client=OWA",
     Folders=[{"Path": "\\Deleted Items"}])
A_REPLY_READ = t_reply + timedelta(minutes=6)
out["riskdetection"].append({"detectedDateTime": ts(A_SUCCESS), "id": uid(), "userPrincipalName": upn("daniel.kovacs"),
    "riskEventType": "unfamiliarFeatures", "riskLevel": "medium", "riskState": "atRisk", "activity": "signin",
    "ipAddress": SPRAY_IP, "location": SPRAY_LOC, "detectionTimingType": "realtime"})

# ═════════════════ EPISODE B — Throttled brute force against HR director (Scenario 12) ═════════════════
SLOW_IP = "198.51.100.77"
for h in range(22):
    signin(T("2026-11-06 18:00:00") + timedelta(hours=h, minutes=random.randint(0, 9)), "marco.ortega", SLOW_IP,
           {"city": "Sao Paulo", "countryOrRegion": "BR"}, code=50126, ca="notApplied", dev=dict(DEV_NONE))

# ═════════════════ EPISODE C — MFA fatigue on IT admin → backdoor admin + OAuth app (Scenario 12) ═════════════════
MFA_IP, MFA_LOC = "203.0.113.88", {"city": "Rotterdam", "countryOrRegion": "NL"}
t = T("2026-11-10 21:47:00")
signin(t - timedelta(minutes=30), "sofia.nakamura", "192.0.2.77", {"city": "Hamburg", "countryOrRegion": "DE"},
       dev=DEV_MANAGED("sofia.nakamura"))  # at home, legit (DE)
for i in range(13):
    t += timedelta(seconds=random.randint(25, 45))
    signin(t, "sofia.nakamura", MFA_IP, MFA_LOC, code=500121 if i % 3 else 50074, ca="notApplied", dev=dict(DEV_NONE), risk="medium", agg="medium")
t += timedelta(seconds=31)
signin(t, "sofia.nakamura", MFA_IP, MFA_LOC, code=0, ca="success", dev=dict(DEV_NONE), risk="high", agg="high")
C_SUCCESS = t
out["riskdetection"].append({"detectedDateTime": ts(t), "id": uid(), "userPrincipalName": upn("sofia.nakamura"),
    "riskEventType": "impossibleTravel", "riskLevel": "high", "riskState": "atRisk", "activity": "signin",
    "ipAddress": MFA_IP, "location": MFA_LOC, "detectionTimingType": "offline"})
t += timedelta(minutes=6)
BACKDOOR = "svc-sync-backup"
audit(t, "Add user", upn("sofia.nakamura"), [{"type": "User", "id": uid(), "displayName": "svc sync backup",
      "userPrincipalName": f"{BACKDOOR}@{DOM}", "modifiedProperties": [{"displayName": "AccountEnabled", "oldValue": "[]", "newValue": "[true]"}]}],
      op="Add", init_ip=MFA_IP)
t += timedelta(minutes=2)
audit(t, "Add member to role", upn("sofia.nakamura"), [{"type": "User", "id": uid(), "displayName": "svc sync backup",
      "userPrincipalName": f"{BACKDOOR}@{DOM}", "modifiedProperties": [
          {"displayName": "Role.DisplayName", "oldValue": None, "newValue": '"Global Administrator"'},
          {"displayName": "Role.TemplateId", "oldValue": None, "newValue": '"62e90394-69f5-4237-9190-012177145e10"'}]}],
      cat="RoleManagement", op="Assign", init_ip=MFA_IP)
t += timedelta(minutes=5)
audit(t, "User started security info registration", upn("sofia.nakamura"), [tgt_user("sofia.nakamura")],
      service="Authentication Methods", op="Add", init_ip=MFA_IP,
      details=[{"key": "Method", "value": "Phone (SMS)"}, {"key": "PhoneNumber", "value": "+31 6 •••• 4471"}])
C_MFA_ADD = t
t += timedelta(minutes=9)
audit(t, "Consent to application", upn("sofia.nakamura"), [{"type": "ServicePrincipal", "id": uid(), "displayName": "MailSync Pro",
      "modifiedProperties": [{"displayName": "ConsentAction.Permissions", "oldValue": None,
          "newValue": "Scope: Mail.ReadWrite.All Files.ReadWrite.All offline_access User.Read; ConsentType: AllPrincipals"}]}],
      cat="ApplicationManagement", op="Assign", init_ip=MFA_IP)
# Benign consent for contrast
audit(T("2026-11-04 11:20:00"), "Consent to application", upn("chloe.bennett"), [{"type": "ServicePrincipal", "id": uid(),
      "displayName": "Canva", "modifiedProperties": [{"displayName": "ConsentAction.Permissions", "oldValue": None,
      "newValue": "Scope: User.Read openid profile email; ConsentType: Principal"}]}], cat="ApplicationManagement", op="Assign")
out["risky_user"].append({"riskLastUpdatedDateTime": ts(C_SUCCESS + timedelta(minutes=40)), "id": uid(),
    "userPrincipalName": upn("sofia.nakamura"), "riskLevel": "high", "riskState": "atRisk", "riskDetail": "none"})

# ═════════════════ EPISODE D — Anonymizer sign-ins blocked by Conditional Access (Scenario 12) ═════════════════
TOR_IP = "198.51.100.140"
for i in range(4):
    tt = T("2026-11-12 13:05:00") + timedelta(minutes=11*i)
    signin(tt, "rania.haddad", TOR_IP, {"city": "Unknown", "countryOrRegion": "KP" if i < 2 else "IR"}, code=53003, ca="failure",
           dev=dict(DEV_NONE), risk="high", agg="high",
           policies=[{"displayName": "Require MFA for all users", "result": "notApplied"},
                     {"displayName": "Block legacy authentication", "result": "notApplied"},
                     {"displayName": "Block high-risk countries", "result": "failure"}])
    out["riskdetection"].append({"detectedDateTime": ts(tt), "id": uid(), "userPrincipalName": upn("rania.haddad"),
        "riskEventType": "anonymizedIPAddress", "riskLevel": "high", "riskState": "atRisk", "activity": "signin",
        "ipAddress": TOR_IP, "location": {"city": "Unknown", "countryOrRegion": "KP"}, "detectionTimingType": "realtime"})
out["risky_user"].append({"riskLastUpdatedDateTime": ts(T("2026-11-12 13:50:00")), "id": uid(),
    "userPrincipalName": upn("rania.haddad"), "riskLevel": "high", "riskState": "atRisk", "riskDetail": "none"})

# ═════════════════ EPISODE E — SharePoint exfil + OneNote supply-chain phishing (Scenario 14) ═════════════════
SP_IP, SP_LOC = "203.0.113.200", {"city": "Amsterdam", "countryOrRegion": "NL"}
SITE = "https://corvex.sharepoint.example/sites/CustomerRelations/"
t = T("2026-11-16 19:22:00")
signin(t, "anna.lindqvist", SP_IP, SP_LOC, dev=dict(DEV_NONE), risk="medium", agg="medium")
signin(t + timedelta(seconds=40), "anna.lindqvist", SP_IP, SP_LOC, app="SharePoint Online Web Client Extensibility", dev=dict(DEV_NONE))
t += timedelta(minutes=6)
RCL = "rclone/v1.68.1"
loot = [f"Client_Contract_{n:03d}.pdf" for n in range(1, 31)] + ["Pricing_Model_2027.xlsx", "Key_Accounts_2027.pptx", "Partner_Rates_EU.pptx"]
for f in loot:
    t += timedelta(seconds=random.randint(1, 4))
    o365(t, "FileDownloaded", upn("anna.lindqvist"), "SharePoint", SP_IP, SITE + "Shared Documents/Contracts/" + f,
         SourceFileName=f, SourceRelativeUrl="Shared Documents/Contracts", SiteUrl=SITE, UserAgent=RCL,
         ApplicationDisplayName="rclone", EventSource="SharePoint", CorrelationId=uid())
t += timedelta(minutes=9)
BAD = "Pricing_Update_2027.one"
o365(t, "FileUploaded", upn("anna.lindqvist"), "SharePoint", SP_IP, SITE + "Shared Documents/" + BAD, SourceFileName=BAD,
     SourceRelativeUrl="Shared Documents", SiteUrl=SITE, UserAgent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/129.0",
     ApplicationDisplayName="SharePoint Online Web Client Extensibility", EventSource="SharePoint", CorrelationId=uid())
E_UP = t
ext = ["p.mendes@harborline-freight.example", "k.osei@meridian-supply.example", "r.dubois@atlas-cargo.example"]
for r in [upn("james.whitfield")] + ext:
    t += timedelta(seconds=20)
    o365(t, "AddedToSecureLink" if "@corvex" not in r else "SharingSet", upn("anna.lindqvist"), "SharePoint", SP_IP, SITE + "Shared Documents/" + BAD,
         SourceFileName=BAD, SiteUrl=SITE, TargetUserOrGroupName=r, TargetUserOrGroupType="Guest" if "@corvex" not in r else "Member",
         EventSource="SharePoint", CorrelationId=uid())
LINK_CORR = uid()
o365(T("2026-11-17 08:12:31"), "SecureLinkUsed", "k.osei@meridian-supply.example", "SharePoint", "198.51.100.61", SITE + "Shared Documents/" + BAD,
     SourceFileName=BAD, SiteUrl=SITE, EventSource="SharePoint", CorrelationId=LINK_CORR, UserAgent="Mozilla/5.0 Safari/605.1.15")
o365(T("2026-11-17 08:12:33"), "FileAccessed", "k.osei@meridian-supply.example", "SharePoint", "198.51.100.61", SITE + "Shared Documents/" + BAD,
     SourceFileName=BAD, SiteUrl=SITE, EventSource="SharePoint", CorrelationId=LINK_CORR, UserAgent="Mozilla/5.0 Safari/605.1.15",
     ApplicationDisplayName="OneNote Online")
E_CEO = T("2026-11-17 09:03:18")
o365(E_CEO, "FileAccessed", upn("james.whitfield"), "SharePoint", OFFICE_IP, SITE + "Shared Documents/" + BAD, SourceFileName=BAD,
     SiteUrl=SITE, EventSource="SharePoint", CorrelationId=uid(), UserAgent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edg/131.0",
     ApplicationDisplayName="OneNote Online")

# ═════════════════ EPISODE F — Intune admin abuse: script to All devices + mass wipe (Scenario 15) ═════════════════
IN_IP, IN_LOC = "203.0.113.150", {"city": "Kyiv", "countryOrRegion": "UA"}
t = T("2026-11-19 23:14:00")
signin(t, "peter.varga", IN_IP, IN_LOC, app="Microsoft Intune portal extension", dev=dict(DEV_NONE), risk="medium", agg="medium")
t += timedelta(minutes=5)
S1, S2 = uid(), uid()
intune(t, "createDeviceManagementScript DeviceManagementScript", upn("peter.varga"), "DeviceManagementScript", S1,
       [("DisplayName", "Win-Telemetry-Fix"), ("RunAsAccount", "system")], "Win-Telemetry-Fix")
t += timedelta(minutes=1)
intune(t, "assignDeviceManagementScript DeviceManagementScript", upn("peter.varga"), "DeviceManagementScript", S1,
       [("Target.GroupId", ALL_DEVICES_GROUP)], "Win-Telemetry-Fix")
F_ASSIGN1 = t
t += timedelta(minutes=3)
intune(t, "createDeviceManagementScript DeviceManagementScript", upn("peter.varga"), "DeviceManagementScript", S2,
       [("DisplayName", "Cleanup-Temp"), ("RunAsAccount", "system")], "Cleanup-Temp")
t += timedelta(minutes=1)
intune(t, "assignDeviceManagementScript DeviceManagementScript", upn("peter.varga"), "DeviceManagementScript", S2,
       [("Target.GroupId", ALL_DEVICES_GROUP)], "Cleanup-Temp")
F_ASSIGN2 = t
t += timedelta(minutes=34)
intune(t, "deleteDeviceManagementScript DeviceManagementScript", upn("peter.varga"), "DeviceManagementScript", S1, [], "Win-Telemetry-Fix")
F_DELETE = t
t += timedelta(minutes=8)
WIPED = ["CVX-LPT-0417", "CVX-LPT-0422", "CVX-LPT-0431", "CVX-LPT-0450"]
for h in WIPED:
    t += timedelta(seconds=random.randint(3, 9))
    intune(t, "wipe ManagedDevice", upn("peter.varga"), "ManagedDevice", uid(), [("DeviceId", DEVICES[h]), ("KeepUserData", "False")])

# ───────────────────────── write ─────────────────────────
FILES = {"signin": "entra_signin.json", "audit": "entra_audit.json", "riskdetection": "entra_riskdetection.json",
         "risky_user": "entra_risky_user.json", "o365": "o365_management_activity.json",
         "messagetrace": "o365_messagetrace.json", "intune": "intune_audit.json"}
TKEY = {"signin": "createdDateTime", "audit": "activityDateTime", "riskdetection": "detectedDateTime",
        "risky_user": "riskLastUpdatedDateTime", "o365": "CreationTime", "messagetrace": "Received", "intune": "activityDateTime"}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    for k, fn in FILES.items():
        rows = sorted(out[k], key=lambda e: e[TKEY[k]])
        with open(os.path.join(a.out, fn), "w") as fh:
            for r in rows: fh.write(json.dumps(r, separators=(",", ":")) + "\n")
        print(f"{fn:32s} {len(rows):6d} events")
