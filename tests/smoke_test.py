"""End-to-end smoke test for the Org-Orchestrator API."""

import httpx
import json
import sys
import io

# Fix Windows console encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = "http://127.0.0.1:8000"

def test(name: str, method: str, path: str, body=None, expect_status=200):
    url = f"{BASE}{path}"
    if method == "GET":
        r = httpx.get(url)
    else:
        r = httpx.post(url, json=body)
    ok = r.status_code == expect_status
    status_text = "✅" if ok else "❌"
    print(f"{status_text} {name}: {r.status_code} (expected {expect_status})")
    if not ok:
        print(f"   Response: {r.text[:300]}")
        return None
    return r.json()

print("=" * 60)
print("  Org-Orchestrator End-to-End Smoke Tests")
print("=" * 60)
print()

# 1. Health check
test("Health Check", "GET", "/health")

# 2. Metrics (empty)
test("Metrics (empty)", "GET", "/metrics")

# 3. Ingest a MAP
task = test("Ingest MAP (cybersecurity)", "POST", "/maps/ingest", {
    "title": "Enable MFA for all employees",
    "category": "cybersecurity",
    "priority": "high",
    "deadline_days": 30,
    "source": "RBI Circular",
    "description": "All employees must use MFA"
}, expect_status=201)

if task:
    task_id = task["id"]
    print(f"   → Task ID: {task_id}")
    print(f"   → Department: {task['department']}")
    print(f"   → Manager: {task['assigned_manager']}")
    print(f"   → Severity: {task['severity']}")
    print(f"   → Audit logs: {len(task.get('audit_history', []))}")
    
    # 4. Get task
    test("Get Task", "GET", f"/tasks/{task_id}")

    # 5. Start task
    started = test("Start Task", "POST", f"/tasks/{task_id}/start")
    if started:
        print(f"   → Status: {started['status']}")

    # 6. Complete task
    completed = test("Complete Task", "POST", f"/tasks/{task_id}/complete")
    if completed:
        print(f"   → Status: {completed['status']}")

    # 7. Validation - pass
    verified = test("Validation (pass)", "POST", f"/tasks/{task_id}/validation-result", {
        "result": "passed",
        "details": "100% of employees have MFA enabled"
    })
    if verified:
        print(f"   → Status: {verified['status']}")

# 8. Ingest another MAP for failure test
task2 = test("Ingest MAP (KYC)", "POST", "/maps/ingest", {
    "title": "Update KYC for high-risk clients",
    "category": "kyc",
    "priority": "critical",
    "deadline_days": 7,
    "source": "SEBI Mandate",
    "description": "All high-risk clients must have updated KYC"
}, expect_status=201)

if task2:
    task2_id = task2["id"]
    print(f"   → Task ID: {task2_id}")
    print(f"   → Department: {task2['department']}")
    print(f"   → Manager: {task2['assigned_manager']}")

    # Start + complete + fail audit
    test("Start Task 2", "POST", f"/tasks/{task2_id}/start")
    test("Complete Task 2", "POST", f"/tasks/{task2_id}/complete")
    
    failed = test("Validation (fail)", "POST", f"/tasks/{task2_id}/validation-result", {
        "result": "failed",
        "details": "Only 40% of high-risk clients have updated KYC"
    })
    if failed:
        print(f"   → Status: {failed['status']}")
        print(f"   → Escalation count: {failed.get('escalation_count', 0)}")
        print(f"   → Escalation history: {len(failed.get('escalation_history', []))}")

# 9. Manual escalation test
task3 = test("Ingest MAP (HR policy)", "POST", "/maps/ingest", {
    "title": "Annual compliance training",
    "category": "hr_policy",
    "priority": "medium",
    "deadline_days": 60,
    "source": "Internal Policy",
    "description": "All employees must complete annual training"
}, expect_status=201)

if task3:
    task3_id = task3["id"]
    escalated = test("Manual Escalate", "POST", f"/tasks/{task3_id}/escalate", {
        "reason": "CEO requested priority handling"
    })
    if escalated:
        print(f"   → Status: {escalated['status']}")
        print(f"   → New manager: {escalated['assigned_manager']}")
        print(f"   → Severity: {escalated['severity']}")

# 10. List tasks
tasks_resp = test("List Tasks", "GET", "/tasks")
if tasks_resp:
    print(f"   → Total: {tasks_resp['total']}")
    for t in tasks_resp['tasks']:
        print(f"   → [{t['status']:20s}] {t['title'][:40]}")

# 11. Filter tasks
test("Filter (escalated)", "GET", "/tasks?status=escalated")

# 12. Final metrics
metrics = test("Final Metrics", "GET", "/metrics")
if metrics:
    print(f"   → {json.dumps(metrics, indent=4)}")

# 13. Invalid priority
test("Invalid Priority (422)", "POST", "/maps/ingest", {
    "title": "Bad",
    "category": "cybersecurity",
    "priority": "super_extreme",
    "deadline_days": 10,
    "source": "Test",
    "description": "Bad"
}, expect_status=422)

# 14. Task not found
test("Task Not Found (404)", "GET", "/tasks/nonexistent-id", expect_status=404)

print()
print("=" * 60)
print("  All smoke tests completed!")
print("=" * 60)
