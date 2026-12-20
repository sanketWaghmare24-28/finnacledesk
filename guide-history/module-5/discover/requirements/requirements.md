# Requirements: Module 5 - Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` to create and verify signed approval/rejection links, so the manager can approve or reject claims through links that cannot be forged, and only the first click counts.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
The `sign()` function takes a payload string and a secret key, and returns the HMAC-SHA256 signature as 64 lowercase hexadecimal characters. This uses Python's `hmac` and `hashlib` modules.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` checks the signature matches the expected hex string, is different for different payloads or keys, and contains only hex characters.

### FR2: Build tokens with claim, decision, expiry and signature
The `make_token()` function takes a claim ID (like "EXP-0035"), a decision ("approve" or "reject"), an expiry timestamp (seconds since 1970, UTC), and the secret key. It returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is computed over the first three parts joined by dots.

**Test:** `test_a_good_link_works()` checks the token has the right structure (four dot-separated parts starting with the claim and decision), and that `check_token()` accepts it.

### FR3: Verify tokens and refuse forgeries
The `check_token()` function takes a token, the secret key, and the current time. It returns a tuple `(outcome, claim_id, decision)` where:
- outcome is "ok" if the token is valid and not expired
- outcome is "invalid" if the form is wrong (claim IDs match EXP-\d+, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters) or the signature doesn't match
- outcome is "expired" if the token is valid but `now >= expires_at`
- For "invalid", claim_id and decision are empty strings

The function uses `hmac.compare_digest()` to compare signatures, never `==`, so the time taken doesn't reveal how many characters matched (this protects against timing attacks).

**Test:** `test_a_changed_letter_is_refused()` checks that changing any character invalidates the token. `test_a_link_signed_with_another_key_is_refused()` checks that a different key fails. `test_a_badly_formed_token_is_refused()` checks malformed tokens. `test_an_expired_link_is_refused()` checks expiry logic (the boundary second counts as expired).

### FR4: Record the manager's decision exactly once
The `record_decision()` function takes a database connection, a claim_id, and a new_status ("approved" or "rejected"). It updates the claims table, setting `status` to new_status and `decided_by` to 'manager', but only WHERE claim_id matches AND status is 'manager_review'. The function returns True if the row count is 1 (this click was first), or False if the row count is 0 (someone already decided). The function does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision()` checks the first click updates the row. `test_a_second_click_changes_nothing()` checks that a second click returns False and the status stays what the first click set. `test_a_claim_that_is_not_waiting_is_never_changed()` checks that a claim with status 'refused' is never changed.

## Guardrails

**G1: Links cannot be forged or altered**  
Every token carries an HMAC-SHA256 signature. Changing a single character in the claim ID, decision, expiry, or signature breaks the signature check, and `check_token()` returns "invalid". The secret key never leaves `approvals.py` and is stored in `data/approval.key` with owner-only permissions (0o600). The key is never printed, logged, or committed (it's in `.gitignore`).

**Enforcement:** `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`. Tests verify that any character change, a different key, or malformed tokens are refused.

**G2: Only the first decision counts**  
If the manager clicks Approve twice, or Approve and then Reject, or two clicks arrive at the same moment, only the first click records a decision. The second click changes nothing.

**Enforcement:** `record_decision()` uses one guarded UPDATE with a WHERE clause that includes `status = 'manager_review'`. The row count tells us whether a row was updated (1 = first click, 0 = already decided). No separate read-then-write, so two simultaneous clicks cannot both pass a read check.

**Test:** `test_a_second_click_changes_nothing()` checks this directly. The integration test in success criteria 4 (`uv run approvals.py decide` twice) confirms the full flow.

**G3: Timing attacks cannot reveal signature prefixes**  
Comparing signatures with `==` would short-circuit on the first mismatch, so the time taken would reveal how many leading characters matched. `hmac.compare_digest()` takes constant time regardless of where the difference is.

**Enforcement:** The code uses `hmac.compare_digest()` in `check_token()`, never `==`. The requirement is in the checklist and the rules.
