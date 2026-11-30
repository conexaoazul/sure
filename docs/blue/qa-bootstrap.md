# Blue Finance QA bootstrap

Status: QA only; production NO-GO. Upstream baseline 89caf7317398ebf1cc21b75649dcacfdeeb5c857.

Reuse compose.example.yml and docs/hosting/docker.md. Use an isolated Compose project, dedicated volumes and network, bind web to 127.0.0.1, no public ingress, no real financial data, no SMTP or external AI credentials. Pin the image digest after verifying provenance. Generate unique SECRET_KEY_BASE and POSTGRES_PASSWORD outside Git; preserve encryption keys for restores. Check host RAM/disk and existing workloads before deployment. Validate compose config without printing secrets. Check /up, worker, database and Redis; load synthetic fixtures only. Record resource usage and restore test. Never use down -v for rollback.

## Odoo adapter contract

Read-only Odoo service identity, company and journal allowlists; no Odoo mutations. External ledger keyed by instance/company/model/record ID, with payload hash, target UUID and checkpoint. Use decimal strings; Sure Entry uses positive outflow and negative inflow; API nature controls sign. Validate transfers separately, exclude double counting, and quarantine ambiguous writes. Never retry an uncertain POST without checking target state. No automatic deletes. Separate Family per company initially; verify cross-tenant denial. Reuse existing Odoo bank connectors rather than direct bank duplication. No credentials, internal hostnames or customer data in this public repository.

## Gates

- [ ] Image digest and host capacity verified
- [ ] Isolated QA runtime and smoke evidence
- [ ] Synthetic import, replay, timeout and transfer tests
- [ ] Tenant isolation and backup restore
- [ ] License and security review
- [ ] Technical and accounting GO before any real data or production
