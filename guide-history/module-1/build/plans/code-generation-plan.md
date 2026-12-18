# Code Generation Plan — Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up the retry decorator
- [x] Add a helper function inside `call_gemini()` that will be decorated with `@retry`.
- [x] Apply `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)` to retry on any exception.
- [x] The helper function will accept `message_text` and `system_instruction` as parameters.

### Step 2: Implement the Gemini call inside the helper
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
- [x] Return the response object.

### Step 3: Measure duration and handle retries
- [x] Record start time before calling the helper: `start_time = time.time()`.
- [x] Wrap the helper call in a try-except block to catch the final `Exception` after 3 attempts.
- [x] If all attempts fail, raise `GeminiAPIError("Gemini unavailable after 3 attempts")`.
- [x] Calculate duration after the helper returns or raises: `duration = time.time() - start_time`.

### Step 4: Extract the response data
- [x] Get the reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`.
- [x] Extract token counts from `response.usage_metadata`: `input_tokens = response.usage_metadata.prompt_token_count`, `output_tokens = response.usage_metadata.candidates_token_count`, `total_tokens = response.usage_metadata.total_token_count`.
- [x] Build the `usage_metadata` dict: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`.

### Step 5: Return the result
- [x] Return the dict: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`.

### Step 6: Run all tests
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass (live test skipped).
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify reply and token counts are printed.
- [x] Run `uv run check.py` and verify all 7 checks PASS.

## Notes

- The `@retry` decorator goes on the helper function, not on `call_gemini()` itself, so the duration measurement covers all attempts.
- The helper function raises exceptions, and tenacity catches them to trigger retries.
- After 3 failed attempts, tenacity re-raises the last exception, which we catch and convert to `GeminiAPIError`.
- The existing `@traceable` decorator on `call_gemini()` stays in place and is never modified.
