# Execution Plan — Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` — Fill the body of `call_gemini()`
Replace the `raise NotImplementedError(...)` line with the implementation:
- Use `time.time()` to record start time before the first attempt.
- Wrap the Gemini call in a `@retry` decorator from `tenacity` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.
- Inside the retried function:
  - Create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
  - Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
  - If the call raises any exception, the decorator retries it.
- After the successful call (or 3 failed attempts), calculate duration as `time.time() - start_time`.
- If all attempts failed, raise `GeminiAPIError("Gemini unavailable after 3 attempts")` (or similar short message).
- If successful, extract:
  - `reply`: `response.text` (or `""` if `response.text` is empty or missing).
  - `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` from `response.usage_metadata.prompt_token_count`, `.candidates_token_count`, `.total_token_count`.
  - `duration`: the calculated duration.
- Return the dict with these three keys.

## Tests to Write

No new test files needed. The locked tests in `tests/test_module1.py` cover all scenarios.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` — all pass (the live test is skipped by default).
2. **Integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012` — prints a reply with real token counts.
3. **Full-stack check:** `uv run check.py` — all 7 checks PASS.

## What This Plan Does NOT Do

- Does not change any of the given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`).
- Does not add any extra test files (the locked tests are sufficient).
- Does not add logging for the API key (guardrail GR1).
- Does not estimate or invent token counts (guardrail GR2).
- Does not change the `@traceable` decorator, imports, or library versions.

## Work Units

This plan has **one unit of work**: fill the body of `call_gemini()` in `gemini_client.py`. The implementation is about 20-25 lines of code.
