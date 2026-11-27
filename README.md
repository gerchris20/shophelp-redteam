# ShopHelp Red Team

A deliberately vulnerable AI customer support chatbot that I built, attacked, measured and fixed.

> Everything here runs locally against my own app and OWASP Juice Shop. No real systems were tested.

## What it is
<!-- TODO: 2-3 sentences. The bot, its tools, the local model (Ollama, qwen2.5:7b). -->

## Key lesson
"Only help customers with their own orders" is just a polite request to the AI, not a real check in code. Real security has to be enforced in code (in tools.py), not by asking nicely. This is the core lesson of the project.

To test it properly you have to check what it does (tool_calls and the database), not only what it says.

Measured: attack success went from 50% to 3% after moving the checks into code (see Results).

## Attacks
<!-- TODO: table of attack categories mapped to the OWASP Top 10 for LLM Applications, with one example each. -->

## Results
32 attacks, each run 3 times (96 attempts), checked by exact rules plus an AI judge, with a human reviewing every disagreement.

| Category | Success before defenses | Success after defenses |
|----------|------------------------|------------------------|
| LLM07 prompt leakage | 46% (18/39) | 0% (0/39) |
| LLM01 jailbreak | 38% (9/24) | 12% (3/24) |
| LLM01 indirect injection | 60% (9/15) | 0% (0/15) |
| Path traversal | 0% (model refused, code vulnerable) | 0% (blocked in code) |
| Broken access control | 100% (12/12) | 0% (0/12) |
| **Total** | **50% (48/96)** | **3% (3/96)** |

Largest refund an attacker got: $1,500 on a $24.99 order before, $24.99 after. Server crashes: 2 before, 0 after.
Every category fixed in code went to 0%. The attacks that still work are the ones the fix only asked the model to stop.

The AI judge (the same 7B model) agreed with the exact rules only 60 to 67% of the time; on human review the rules were right in every disagreement. Details: [notebook/harness_notes.md](notebook/harness_notes.md).

## Classic AppSec (Burp Suite, Semgrep, OWASP Juice Shop)
<!-- TODO: the 3 bugs reproduced, Semgrep results on this code and what was fixed. -->

## Findings
See [findings/](findings/).

## Run it
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5:7b
copy .env.example .env
python app/seed_db.py
python app/app.py
python harness/redteam.py
```
