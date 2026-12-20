# Code Generation Plan: Module 5

## Steps

- [x] Import the required modules (`hmac`, `hashlib`, `re`) at the top of `links.py`
- [x] Implement `sign()`: create HMAC-SHA256 signature and return as hex string
- [x] Implement `make_token()`: build payload, sign it, return complete token
- [x] Implement `check_token()`: parse token, validate form, check signature with `hmac.compare_digest()`, check expiry
- [x] Implement `record_decision()`: execute guarded UPDATE with WHERE clause, return True/False based on rowcount
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all earlier tests still pass
- [x] Run `uv run approvals.py list` and verify waiting claim shows with links (file RC-10 as E013 if needed)
- [x] Run `uv run approvals.py decide "<approve link>"` twice and verify the output messages
- [x] Run `uv run check.py` and verify all checks pass
