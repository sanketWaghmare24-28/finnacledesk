# Requirement Verification Questions — Module 1

These questions cover the few places where the prompt leaves room for a choice.
Answer by filling in `[Answer]:` under each question.

---

**Q1 — What should `call_gemini()` return when Gemini sends back an empty text field?**

The response object has a `.text` attribute. Occasionally Gemini returns a response with
no text (for example when it blocks content). The docstring says `reply` should be `""` in
that case — this question confirms that is enough.

- A. Return `""` for `reply` (matches the docstring).
- B. Raise `GeminiAPIError` so the desk shows the friendly error message.
- C. Return a fixed string like `"(no reply)"`.
- D. Other (please describe).

**Recommended: A** — the docstring is explicit and `handler.py` can display an empty reply gracefully.

[Answer]:A

---

**Q2 — Should the retry cover *every* exception, or only network/server errors?**

Tenacity can catch all exceptions or only specific ones (e.g. `Exception` vs a named list).
The tests raise a plain `RuntimeError("503 …")`, so the retry must catch at least `Exception`.

- A. Catch all exceptions (simplest; matches the test setup).
- B. Catch only `google.api_core.exceptions.ServiceUnavailable` and `ResourceExhausted`.
- C. Catch `Exception` but log a warning for unexpected types.
- D. Other (please describe).

**Recommended: A** — the test uses a plain `RuntimeError`, so catching `Exception` is the only option that lets the tests pass without changing them.

[Answer]:A

---

**Q3 — Does the `duration` clock run over *all* attempts including wait time, or only the last successful call?**

The docstring says "the seconds the call took, **including any retries**", so the clock should start before the first attempt.

- A. Clock starts before attempt 1, stops after the final attempt (matches the docstring).
- B. Clock covers only the successful (or final failing) attempt.
- C. Other (please describe).

**Recommended: A** — matches the docstring exactly and gives the desk an honest total latency.

[Answer]:A

---

**Assumptions I am making (no question needed)**

These are clear from the prompt and the given code. I will follow them unless you say otherwise.

1. The `@traceable` decorator and all imports in `gemini_client.py` stay exactly as they are.
2. `tenacity` is already installed (it is in `pyproject.toml`).
3. The retry waits use `wait_exponential(multiplier=1, min=1, max=4)` exactly as the prompt states; I will not change the numbers.
4. The API key is read with `os.getenv("GEMINI_API_KEY")` only; I will never open or print `.env`.
5. Only `gemini_client.py` changes (plus an optional extra test file I may add).
