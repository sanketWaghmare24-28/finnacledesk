# Execution Plan: Module 5

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload: str, key: bytes) -> str`**
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
   - Return `.hexdigest()` to get 64 lowercase hex characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign(payload, key)` to get the signature
   - Return `f"{payload}.{signature}"`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Parse the token: split by dots, expect exactly 4 parts
   - Validate the form: claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters
   - If form is invalid, return `("invalid", "", "")`
   - Recompute the signature over the first three parts
   - Compare with `hmac.compare_digest()`: if mismatch, return `("invalid", "", "")`
   - Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Get the row count from the cursor: `cursor.rowcount`
   - Return `True` if row count is 1, `False` otherwise
   - Do not commit

## Tests to run

1. `uv run pytest tests/test_module5.py` - the locked tests for this module
2. `uv run pytest` - all tests including earlier modules
3. `uv run approvals.py list` - shows waiting claims with links (file RC-10 as E013 first if needed)
4. `uv run approvals.py decide "<approve link>"` twice - first prints "Decision recorded: approved", second prints "Decision already recorded"
5. `uv run check.py` - linting and type checking

## What we will NOT do

- Not changing `approvals.py`, `approval_pages.py`, or any other given files
- Not changing the locked test file `tests/test_module5.py`
- Not adding any extra features beyond the four functions
- Not handling the secret key (it's already managed by `approvals.py`)
- Not creating database tables or managing transactions (handled by the given code)
