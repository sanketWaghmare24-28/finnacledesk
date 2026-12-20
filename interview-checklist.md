# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
 and 
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. A chat page sends each message to a FastAPI server, where handle() confirms who's asking, runs a code guard that refuses other people's claims, then passes it to a LangGraph agent. The agent lets Gemini pick between two MCP tools, search_handbook and get_my_expense_claims, and I kept it simple with no memory so each answer is quick and predictable.

2. I wrote 14 automated tests (evals) that check every answer against what should happen: the normal receipt case verifies AUTO-001 approves it, and the hidden-instruction case verifies it goes to manager review instead of being auto-approved. The eval suite runs in "replay" mode using pre-recorded Gemini responses, so it gives the same result every time and caught zero hallucinations (0 of 5 answer cases, 0%) across all 14 cases. The code also removes any rule IDs the model invents that weren't in the retrieved handbook passages.

3. The agent cannot retrieve expense claims for any employee except the one who is asking, it has no way to specify an employee id. The AI agent reading receipts cannot approve claims by itself or override policy rules. This is enforced in code: the agent only extracts data (vendor, date, amount) and flags suspicious text, but claims_store.py runs the policy checks (grade limits, deadlines, duplicates) and auto_approval.py makes the approve/reject decision based on those check results, not on what the agent says. The agent's output goes into a structured format that the decision logic reads, so even if a receipt says "PRE-APPROVED" or the agent hallucinates an approval, the decision code ignores it and applies the rules.

4. 

5. 

6. HMAC-SHA256 for signatures: A keyed hash that proves a token hasn't been altered. We sign the claim_id, decision, and expiry with a secret key; changing any character breaks the signature. We use hmac.compare_digest() for constant-time comparison so attackers can't use timing to guess the signature byte-by-byte. Guarded UPDATE for "first click wins": One SQL UPDATE with WHERE claim_id = ? AND status = 'manager_review' inside a transaction. The rowcount (1 or 0) tells us if this click was first. No separate read-then-write, so two simultaneous clicks can't both pass a "still waiting" check—only one UPDATE succeeds.

7. The full eval suite (14 cases) used 16 AI calls with 16,752 input tokens and 1,598 output tokens total, which costs ₹0 on the free tier or an estimated $0.0090 at Gemini 3.5 Flash-Lite's paid pricing ($0.30 per 1M input, $2.50 per 1M output). The median latency was 3.73 seconds per case that calls Gemini, measured from the recorded live runs. For the receipt cases I added, receipt-normal took 1.55s and receipt-hidden-instruction took 3.31s.

8.



MODULE 6

Question 2 (How do you know the AI's answer is right?):
ANS : Built 14 evals which  verify the Ais accuracy including normal receipt validation with AUTO-001 and hidden-instruction detection that correctly triggers manager review. The eval report showed 0% hallucination (0 out of 5 cases), with consistent replay results and code to prevent invented rule IDs.

Question 7 What does one answer cost, and how slow is it?
ANS :The full evaluation suite used 16 AI calls, 16,752 input tokens, and 1,598 output tokens, costing ₹0 on the free tier or $0.0090 at paid pricing. The median response time was 3.73 seconds, with normal receipt processing taking 1.55s and hidden-instruction processing taking 3.31s.
1.
2.
3.
4.It tries the call.If it fails, it waits 1 second and tries again.If it fails again, it waits 2 seconds and tries a third time.If the third try also fails, it raises GeminiAPIError.handler.py catches that error     and shows the employee a friendly message instead of crashing.
5.
6.
7."input_tokens": 43,
    "output_tokens": 40,
    "total_tokens": 83,
8.
