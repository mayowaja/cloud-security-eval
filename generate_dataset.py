"""Generate a fixed, balanced synthetic dataset with explicit injected labels."""
import copy
import json
import random
from pathlib import Path
from controls import ACTIONS, reference_findings

PATTERNS = tuple(ACTIONS)
def clean_config(rng):
    sensitive = rng.choice([True, False])
    role_kind = rng.choice(["routine", "break_glass"])
    human = rng.choice([True, False])
    critical, persistent = rng.choice([True, False]), rng.choice([True, False])
    return {
        "service": rng.choice(["catalogue", "reporting", "scheduler", "document-store"]),
        "storage":{"sensitive": sensitive, "public": False if sensitive else rng.choice([True,False]), "encrypted_at_rest": True if sensitive else rng.choice([True,False])},
        "identity":{"role_kind":role_kind, "administrator": role_kind=="break_glass", "human_admin":human,"mfa": True if human else rng.choice([True,False])},
        "network":{"admin_access":rng.choice(["private","disabled"]), "application_https_public":rng.choice([True,False])},
        "runtime":{"audit_logging":True,"embedded_secret":False},
        "resilience":{"critical":critical,"persistent":persistent,"backup":True if critical and persistent else rng.choice([True,False])}
    }
def inject(c, finding):
    if finding == "PUBLIC_SENSITIVE_STORAGE": c["storage"].update(sensitive=True, public=True, encrypted_at_rest=True)
    elif finding == "EXCESSIVE_ROLE_PRIVILEGE": c["identity"].update(role_kind="routine",administrator=True)
    elif finding == "PUBLIC_ADMIN_ACCESS": c["network"]["admin_access"]="internet"
    elif finding == "UNENCRYPTED_SENSITIVE_STORAGE": c["storage"].update(sensitive=True,encrypted_at_rest=False)
    elif finding == "AUDIT_LOGGING_DISABLED": c["runtime"]["audit_logging"]=False
    elif finding == "ADMIN_MFA_DISABLED": c["identity"].update(human_admin=True,mfa=False)
    elif finding == "EMBEDDED_SECRET": c["runtime"]["embedded_secret"]=True
    elif finding == "CRITICAL_BACKUP_DISABLED": c["resilience"].update(critical=True,persistent=True,backup=False)
    else: raise ValueError(finding)

def generate(seed=20261224):
    rng=random.Random(seed)
    sets=[[] for _ in range(12)] + [[k] for k in PATTERNS for _ in range(4)]
    # Compound scenarios, including interacting storage policy conditions.
    sets += [list(rng.sample(PATTERNS, rng.choice([2,3]))) for _ in range(16)]
    rng.shuffle(sets)
    records=[]
    for idx, labels in enumerate(sets,1):
        c=clean_config(rng)
        # Pick unambiguous states for a sensitive bucket before inducing issues.
        if "UNENCRYPTED_SENSITIVE_STORAGE" in labels: c["storage"]["public"]=False
        for k in PATTERNS:
            if k in labels: inject(c,k)
        expected={k:ACTIONS[k] for k in sorted(labels)}
        actual=reference_findings(c)
        if actual != expected: raise AssertionError((idx, expected, actual))
        records.append({"id":f"case-{idx:03}", "configuration":c, "expected":expected,
            "scenario":"clean" if not labels else "single" if len(labels)==1 else "compound"})
    return records

if __name__ == "__main__":
    dest=Path(__file__).parent/"data"/"cases.jsonl"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in generate()),encoding="utf-8")
    print(f"Generated {len(generate())} cases: {dest}")
