# Cloud IAM, Metadata Services & Infrastructure-as-Code Audit

## IaC & Terraform State Analysis

```bash
# Static misconfiguration scanning on Terraform / CloudFormation / Helm
checkov -d ./infra
trivy config ./infra
```

- **Terraform state files (`terraform.tfstate`):** Plaintext JSON containing resource IDs, outputs, and occasionally sensitive attributes—inspect cleanly with `jq '.resources[] | {type, name, instances}' terraform.tfstate`.
- **Git history of IaC repos:** Check earlier commits (`git log -p`) for accidentally committed policy drafts or staging endpoints.

## Cloud IAM & Storage Policy Checklist (Authorized Lab Accounts)

```bash
# Verify current caller identity cleanly (read-only)
aws sts get-caller-identity
gcloud auth list
az account show
```

- **IAM policy review:** Audit wildcard `Action`/`Resource` entries, cross-account trust policies (`AssumeRole` conditions and `ExternalId`), and privilege-boundary omissions (`PassRole`, policy-version rollback).
- **Object storage (S3 / GCS / Azure Blob):** Check bucket ACLs, public-read policies, object versioning (prior deleted object versions), and presigned URL expiration windows.
- **Instance Metadata Service (IMDS):** Contrast `IMDSv1` (unauthenticated `GET` susceptible to SSRF) against hardened `IMDSv2` (session-token `PUT` + hop-limit enforcement).
- **Multi-cloud audit tooling:** Use `ScoutSuite` or `Prowler` in authorized lab environments for comprehensive read-only posture checks.

## Extended Multi-Cloud Identity & Posture Tooling (Atlas §15.1–15.3)

- **AWS:** `CloudMapper`, `PMapper` (IAM privilege-escalation path graphs), `enumerate-iam`, `Prowler`, `S3Scanner`, `Steampipe` / `CloudQuery` (SQL queries over cloud APIs).
- **Azure / Entra ID:** `AzureHound`, `ROADTools`, `Stormspotter`, `Prowler` (inspect tenant app registrations, managed identities, and RBAC assignments).
- **GCP & Multi-Cloud:** `GCPBucketBrute`, `CloudEnum`, and `ScoutSuite` for read-only posture inventories.
