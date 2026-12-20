# Requirement Verification Questions: Module 5

## Assumptions

Based on the given code and tests, I'm making these assumptions:

1. The token format is exactly `claim_id.decision.expires_at.signature` (four parts separated by dots)
2. The signature is computed over the first three parts joined by dots: `claim_id.decision.expires_at`
3. A token is "expired" when `now >= expires_at` (the boundary second counts as expired)
4. The `record_decision()` function sets both `status` to the new_status and `decided_by` to 'manager'
5. Invalid tokens (bad form or bad signature) return empty strings for claim_id and decision
6. The WHERE clause for the UPDATE must check both claim_id match AND status is 'manager_review'

Since the docstrings and tests are very specific, and the module says "change only `links.py`", I have no questions. The contract is clear and complete.
