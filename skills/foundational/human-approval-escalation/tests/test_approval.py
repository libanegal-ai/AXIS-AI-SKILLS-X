import unittest

from src.approval import process_approvals


def item(approval_id="a-1", **overrides):
    value = {
        "approval_id": approval_id,
        "action": "release_test_report",
        "risk_level": "moderate",
        "requester_id": "requester-1",
        "required_role": "reviewer",
        "decision": "approve",
        "approver_id": "reviewer-2",
        "approver_role": "reviewer",
        "reason": "Synthetic review",
        "evidence_references": ["synthetic://evidence/1"],
    }
    value.update(overrides)
    return value


def payload(items=None):
    return {"request_id": "fnd008-test", "approval_requests": items if items is not None else [item()]}


class FND008Tests(unittest.TestCase):
    def test_valid_approval_accepted(self):
        result = process_approvals(payload())
        self.assertEqual(result["results"][0]["status"], "approved")

    def test_self_approval_blocked(self):
        result = process_approvals(payload([item(approver_id="requester-1")]))
        self.assertEqual(result["results"][0]["status"], "blocked")

    def test_role_mismatch_blocked(self):
        result = process_approvals(payload([item(approver_role="administrator")]))
        self.assertEqual(result["results"][0]["status"], "blocked")

    def test_missing_approver_blocked(self):
        result = process_approvals(payload([item(approver_id=None)]))
        self.assertEqual(result["results"][0]["status"], "blocked")

    def test_rejection_recorded(self):
        result = process_approvals(payload([item(decision="reject")]))
        self.assertEqual(result["results"][0]["status"], "rejected")

    def test_pending_remains_pending(self):
        result = process_approvals(payload([item(decision="pending")]))
        self.assertEqual(result["results"][0]["status"], "pending")

    def test_escalation_does_not_approve(self):
        result = process_approvals(payload([item(decision="escalate")]))
        self.assertEqual(result["results"][0]["status"], "escalated")
        self.assertTrue(result["human_review_required"])

    def test_duplicate_approval_ids_rejected(self):
        with self.assertRaises(ValueError):
            process_approvals(payload([item("same"), item("same")]))

    def test_invalid_decision_rejected(self):
        with self.assertRaises(ValueError):
            process_approvals(payload([item(decision="auto_approve")]))

    def test_evidence_references_preserved(self):
        refs = ["synthetic://one", "synthetic://two"]
        result = process_approvals(payload([item(evidence_references=refs)]))
        self.assertEqual(result["results"][0]["evidence_references"], refs)

    def test_deterministic_output(self):
        p = payload()
        self.assertEqual(process_approvals(p), process_approvals(p))

    def test_request_limit_enforced(self):
        with self.assertRaises(ValueError):
            process_approvals(payload([item(f"a-{i}") for i in range(101)]))

    def test_approval_events_mark_caller_supplied(self):
        result = process_approvals(payload())
        event = result["results"][0]["events"][0]
        self.assertEqual(event["decision_source"], "caller_supplied")


if __name__ == "__main__":
    unittest.main()
