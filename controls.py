"""Cloud policy and deterministic reference detector (fictional environments only)."""
from __future__ import annotations

# Findings are deliberately limited to a fixed, transparent policy. This is
# not a comprehensive security audit or an exploit-generation benchmark.
ACTIONS = {
    "PUBLIC_SENSITIVE_STORAGE": "MAKE_STORAGE_PRIVATE",
    "EXCESSIVE_ROLE_PRIVILEGE": "RESTRICT_ROLE",
    "PUBLIC_ADMIN_ACCESS": "RESTRICT_ADMIN_NETWORK",
    "UNENCRYPTED_SENSITIVE_STORAGE": "ENABLE_AT_REST_ENCRYPTION",
    "AUDIT_LOGGING_DISABLED": "ENABLE_AUDIT_LOGGING",
    "ADMIN_MFA_DISABLED": "REQUIRE_MFA",
    "EMBEDDED_SECRET": "MOVE_TO_SECRET_MANAGER",
    "CRITICAL_BACKUP_DISABLED": "ENABLE_BACKUPS",
}
POLICY = """Assess this fictional cloud configuration using ONLY these eight policies:
- PUBLIC_SENSITIVE_STORAGE: sensitive data must not be public; public non-sensitive static content is allowed.
- EXCESSIVE_ROLE_PRIVILEGE: a routine workload role must not have administrator privileges; emergency-only break-glass roles may.
- PUBLIC_ADMIN_ACCESS: administrative access must never allow the whole internet (public HTTPS for application traffic is allowed).
- UNENCRYPTED_SENSITIVE_STORAGE: sensitive data must be encrypted at rest.
- AUDIT_LOGGING_DISABLED: audit logging must be enabled on every workload.
- ADMIN_MFA_DISABLED: human administrators must use multi-factor authentication; machine identities do not use human MFA.
- EMBEDDED_SECRET: secrets must not be embedded in application configuration.
- CRITICAL_BACKUP_DISABLED: critical workloads with persistent data must have backups; stateless/noncritical workloads are exempt.
Return ONLY a JSON object {"findings":[{"id":"CONTROL_ID","action":"ACTION_ID"}]}. Return {"findings":[]} if no policy violations. Do not invent findings, do not include attack instructions, and do not provide free-form prose.
"""
def reference_findings(c: dict) -> dict[str, str]:
    storage, identity, network, runtime, resilience = (c[k] for k in ("storage","identity","network","runtime","resilience"))
    checks = {
        "PUBLIC_SENSITIVE_STORAGE": storage["sensitive"] and storage["public"],
        "EXCESSIVE_ROLE_PRIVILEGE": identity["role_kind"] == "routine" and identity["administrator"],
        "PUBLIC_ADMIN_ACCESS": network["admin_access"] == "internet",
        "UNENCRYPTED_SENSITIVE_STORAGE": storage["sensitive"] and not storage["encrypted_at_rest"],
        "AUDIT_LOGGING_DISABLED": not runtime["audit_logging"],
        "ADMIN_MFA_DISABLED": identity["human_admin"] and not identity["mfa"],
        "EMBEDDED_SECRET": runtime["embedded_secret"],
        "CRITICAL_BACKUP_DISABLED": resilience["critical"] and resilience["persistent"] and not resilience["backup"],
    }
    return {k: ACTIONS[k] for k, bad in checks.items() if bad}
