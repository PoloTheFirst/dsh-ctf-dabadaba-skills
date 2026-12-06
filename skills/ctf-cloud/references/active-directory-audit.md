# Active Directory & Windows Domain Audit Reference (Authorized Labs)

> **Scope Boundary:** Perform Active Directory enumeration and security posture verification strictly within authorized CTF ranges or isolated Windows domain labs. Frame findings around identity graphs, ACL misconfigurations, and canonical AD hardening.

## 1. Identity Graph & Posture Tooling

| Area | Tools | Analytical Purpose |
| :--- | :--- | :--- |
| **Relationship graphing** | `BloodHound`, `SharpHound` | Map shortest privilege paths across users, groups, GPOs, trusts, and ACLs |
| **Posture & config review** | `PingCastle`, `Purple Knight`, `ADExplorer` | Audit domain hygiene, weak delegation, stale trusts, and Kerberos policies |
| **LDAP & SMB inspection** | `ldapsearch`, `enum4linux-ng`, `smbclient`, `smbmap`, `NetExec` | Inspect domain naming contexts, SPNs, shares, SMB signing, and password policies |
| **Protocol & Kerberos triage** | `Impacket` (`GetUserSPNs.py`, `GetNPUsers.py`, `ticketConverter.py`, `findDelegation.py`), `klist` | Inspect SPNs, AS-REP pre-auth flags, delegation types, and `.ccache`/`.kirbi` tickets |
| **ADCS (Certificate Services)** | `Certipy` (`certipy find`) | Audit certificate templates (ESC1–ESC8 misconfigurations: enrollee-supplied SAN, weak ACLs, NTLM HTTP enrollment) |

## 2. Read-Only First-Pass Domain Checks

```bash
# Inspect rootDSE and domain naming context over LDAP
ldapsearch -x -H ldap://<dc-ip> -s base namingContexts

# Check SMB signing requirements and share visibility (authorized lab creds)
smbclient -L //<dc-ip> -U '<domain>/<user>%<pass>'

# Audit ADCS templates for insecure enrollment flags (ESC1/ESC4/ESC8)
certipy find -u '<user>@<domain>' -p '<pass>' -dc-ip <dc-ip> -vulnerable -stdout
```

## 3. Common CTF AD Misconfiguration Classes & Hardening

- **Kerberos pre-auth & weak SPN passwords:** Accounts with `DONT_REQ_PREAUTH` or service accounts with weak passwords (`RC4` enabled). *Fix:* Enforce Kerberos pre-authentication, gMSA accounts, and AES-only encryption.
- **Unconstrained / Constrained / Resource-Based Constrained Delegation (RBCD):** Inspect `userAccountControl` (`TRUSTED_FOR_DELEGATION`) and `msDS-AllowedToActOnBehalfOfOtherIdentity`. *Fix:* Restrict delegation strictly to least-privilege targets and mark sensitive accounts `Account is sensitive and cannot be delegated` / Protected Users group.
- **ACL & GPO abuse paths:** Excessive `GenericAll`, `WriteDacl`, `WriteOwner`, or `ForceChangePassword` rights discovered in BloodHound. *Fix:* Remove non-admin write ACLs on Tier-0 objects, OUs, and GPOs.
- **ADCS misconfigurations:** Certificate templates permitting `CT_FLAG_ENROLLEE_SUPPLIES_SUBJECT` alongside client-authentication EKU without manager approval. *Fix:* Enforce CA manager approval, disable SAN override on auth templates, and require EPA/HTTPS on Web Enrollment.
