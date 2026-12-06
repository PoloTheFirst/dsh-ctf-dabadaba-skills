# Container Image Forensics & Kubernetes Auditing

## OCI / Docker Image Layer Inspection

```bash
# Inspect layer history, env vars, labels, and entrypoint without running the image
docker inspect <image> | jq '.[0].Config'
docker history --no-trunc <image>

# Interactive layer-by-layer diff explorer (spots files deleted in later layers)
dive <image>

# Inspect remote registry image metadata without pulling locally
skopeo inspect docker://registry.local/ctf/app:latest

# Unpack a saved image tarball and inspect every layer directly
mkdir img_out && tar -xf challenge-image.tar -C img_out
cat img_out/manifest.json | jq .

# Scan image or Dockerfile/K8s manifests for misconfigurations and leaked secrets
trivy image --scanners secret,misconfig <image>
trivy config ./k8s-manifests/
```

## Kubernetes Architecture & RBAC Review

```bash
# Inspect effective permissions of the current ServiceAccount/context
kubectl auth can-i --list
kubectl get pods,svc,cm,secrets,sa,rolebindings,clusterrolebindings -A

# Audit pod security contexts (privileged, hostPath, hostPID, capabilities)
kubectl get pods -A -o json | jq '.items[] | {name: .metadata.name, hostPID: .spec.hostPID, containers: [.spec.containers[] | {name, securityContext}]}'
```

- Check `automountServiceAccountToken`, overly broad `ClusterRole` verbs (`*`, `get secrets`, `create pods`), exposed `etcd` snapshots, and `NetworkPolicy` gaps.

## Extended Container & Kubernetes Audit Tooling (Atlas §15.4)

- **OCI / Docker hygiene:** `umoci` (unpack/repack OCI bundles without daemon), `hadolint` (Dockerfile linting), `docker-bench-security`, `Syft` (SBOM generation), and `Grype` (image vulnerability scanning alongside `trivy`).
- **Kubernetes tooling:** `k9s`, `kubectx`/`kubens`, `stern` (multi-pod log tailing), `kind`/`k3s` (local cluster reproduction), `kube-hunter`, and `kubeaudit` (manifest/RBAC security auditing).
