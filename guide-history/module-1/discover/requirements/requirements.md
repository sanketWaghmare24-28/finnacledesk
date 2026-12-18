 # Requirements — Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can ask Gemini one question and return the answer with accurate token counts, retrying when Gemini is busy or unavailable.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
`call_gemini()` creates a `genai.Client` using the API key from the environment variable `GEMINI_API_KEY`, and calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant `"gemini-3.5-flash-lite"`),
- `contents=message_text`,
- `config=types.GenerateContentConfig(system_instruction=system_instruction)`.

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` checks that the fake client receives the right model, message text, and system instruction.

### FR2: Return the answer text, real token counts, and duration
The function returns a dict with three keys:
- `reply`: the text from the response (or `""` if Gemini returns no text),
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, `usage_metadata.total_token_count`,
- `duration`: the number of seconds the call took (a float), including any retries and wait time.

**Test:** `test_it_returns_the_answer` and `test_it_returns_the_real_token_counts` check the reply and token fields. `test_it_reports_how_long_the_call_took` checks that `duration` is a non-negative number.

### FR3: Retry a failed call, at most 3 attempts in all
If a call raises an exception, the function waits and tries again. It stops after 3 attempts in all, using `tenacity`'s `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. The retry catches all exceptions (`Exception`), because the test setup uses a plain `RuntimeError` to simulate server overload.

**Test:** `test_a_failure_is_retried` checks that one failure is followed by a second attempt that works. `test_it_gives_up_after_three_attempts` checks that the function stops after exactly 3 attempts.

### FR4: Raise GeminiAPIError if all 3 attempts fail
If all 3 attempts raise an exception, the function raises `GeminiAPIError` with a short message. The handler in `handler.py` catches this and shows the employee a friendly reply.

**Test:** `test_it_gives_up_after_three_attempts` checks that `GeminiAPIError` is raised when all attempts fail.

## Guardrails

### GR1: The API key never appears in code, logs, or output
The key is read from `.env` through `os.getenv("GEMINI_API_KEY")` only. It is never printed, logged, or written into any file.

**Enforcement:** The code uses `os.getenv("GEMINI_API_KEY")` once, with no print or log statements that touch the key. The Finish stage runs a key check on staged files to confirm no key was committed.

### GR2: Token counts are always real, never estimated
The `usage_metadata` dict contains only the counts read from the response's `usage_metadata` fields. The function never makes up counts or returns default values like `0`.

**Enforcement:** The code reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response and returns them as-is. No hardcoded numbers or fallback values.

### GR3: The given code stays unchanged
The imports, `MODEL_NAME`, `GeminiAPIError`, `@traceable` line, and all given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) remain exactly as they are. Only the body of `call_gemini()` is new.

**Enforcement:** The execution plan lists only `gemini_client.py` as changing. The checklist at Code and Test Run confirms that the given files are unchanged.

## Test Strategy

- **Unit tests:** The locked tests in `tests/test_module1.py` cover the five scenarios (answer returned, token counts, question sent, duration, retry, give up). They run with a fake Gemini, so no real API key is needed.
- **Integration test with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real Gemini API and prints the reply and token counts.
- **Full-stack test:** `uv run check.py` runs seven checks including a live call to Gemini and a test of the POST `/api/chat` route.
