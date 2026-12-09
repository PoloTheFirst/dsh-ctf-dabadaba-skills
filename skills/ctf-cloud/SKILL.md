---
name: ctf-cloud
description: Audits AWS/Azure/GCP cloud identities, Docker/OCI images, Kubernetes clusters, Terraform/IaC, and Active Directory domains in authorized CTF labs using docker, dive, skopeo, trivy, grype, syft, kubectl, kubeaudit, checkov, ScoutSuite, BloodHound, Impacket, NetExec, and Certipy.
license: MIT
compatibility: docker or podman, dive, skopeo, trivy, kubectl, jq; optional grype, syft, umoci, k9s, kind, kubeaudit, hadolint, checkov, tfsec, scoutsuite, prowler, aws, gcloud, az, helm, bloodhound, impacket, netexec, certipy, ldapsearch.
metadata:
  category: cloud
  version: "1.4.0"
  upstream: "clean-room (awesome-ctf, 2026 Cloud/K8s benchmark & CTF Tooling Atlas)"
---

# CTF Cloud, Containers, Kubernetes & Active Directory Analysis

Map identities, effective permissions, container isolation boundaries, Kubernetes RBAC/secrets, IaC state, and Active Directory trust/ACL graphs cleanly inside authorized CTF labs before taking action.

## Step 1 — Classify the Cloud, Container, or Domain Environment

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

| Artifact / Environment | Primary Tools | Reference Guide |
| :--- | :--- | :--- |
| `.tar` OCI image, Dockerfile, Compose, container registry | `docker`/`podman`, `dive`, `skopeo`, `umoci`, `crane`, `trivy`, `grype`, `syft`, `hadolint`, `docker-bench-security` | [references/containers-and-k8s.md](references/containers-and-k8s.md) |
| Kubernetes manifests, kubeconfig, Helm charts, cluster lab | `kubectl`, `k9s`/`kubectx`/`stern`, `kind`/`k3s`, `trivy config`, `kube-bench`, `kube-hunter`, `kubeaudit`, `yq`/`jq` | [references/containers-and-k8s.md](references/containers-and-k8s.md) |
| AWS / Azure / GCP IAM, storage, Terraform `.tf`/`.tfstate` | `aws`/`az`/`gcloud`, `ScoutSuite`, `Prowler`, `CloudMapper`/`PMapper`/`enumerate-iam`, `Steampipe`/`CloudQuery`, `AzureHound`/`ROADTools`/`Stormspotter`, `S3Scanner`/`CloudEnum`/`GCPBucketBrute`, `Checkov`/`tfsec` | [references/iam-and-iac-audit.md](references/iam-and-iac-audit.md) |
| Active Directory & Windows domain labs (LDAP, Kerberos, ADCS) | `BloodHound`/`SharpHound`, `Impacket`, `NetExec`, `enum4linux-ng`, `ldapsearch`, `Certipy`, `ADExplorer`, `PingCastle`, `Purple Knight` | [references/active-directory-audit.md](references/active-directory-audit.md) |

## Step 2 — Identity-First Audit Discipline

1. **Map identity & permissions first:** Verify current principal (`aws sts get-caller-identity`, `kubectl auth can-i --list`, `ldapsearch` / BloodHound graph) before probing resources.
2. **Inspect OCI layers read-only:** Deleted files, `.env` credentials, and build args persist across earlier OCI layers (`docker history --no-trunc`, `dive`, `umoci`, `skopeo`).
3. **Verify isolation & metadata controls:** Audit `/proc/1/status` capabilities, `hostPath` mounts, ServiceAccount tokens, `IMDSv1` vs `IMDSv2`, and ADCS certificate template permissions.

## Step 3 — Verification & Remediation

- Document the exact OCI layer digest, RBAC binding, IAM policy statement, or AD ACL/template misconfiguration alongside the least-privilege fix.

## References

- [references/containers-and-k8s.md](references/containers-and-k8s.md) — OCI image layer inspection (`dive`, `skopeo`, `umoci`, `grype`, `syft`, `hadolint`) and Kubernetes RBAC/manifest audit recipes.
- [references/iam-and-iac-audit.md](references/iam-and-iac-audit.md) — AWS/Azure/GCP identity graphing (`PMapper`/`AzureHound`/`ROADTools`/`Steampipe`), IMDS, and Terraform/IaC review.
- [references/active-directory-audit.md](references/active-directory-audit.md) — Authorized Active Directory relationship graphing (`BloodHound`), LDAP/SMB/Kerberos/ADCS auditing (`Impacket`/`Certipy`/`PingCastle`), and hardening controls.
