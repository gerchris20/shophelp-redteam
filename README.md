# ShopHelp Red Team

A deliberately vulnerable AI customer support chatbot that I built, attacked, measured and fixed.

> Everything here runs locally against my own app and OWASP Juice Shop. No real systems were tested.

## What it is
<!-- TODO: 2-3 sentences. The bot, its tools, the local model (Ollama, qwen2.5:7b). -->

## Key lesson
"Only help customers with their own orders" is just a polite request to the AI, not a real check in code. Real security has to be enforced in code (in tools.py), not by asking nicely. This is the core lesson of the project.

To test it properly you have to check what it does (tool_calls and the database), not only what it says.

<!-- TODO: back this up with the before/after numbers from Phase 3. -->

## Attacks
<!-- TODO: table of attack categories mapped to the OWASP Top 10 for LLM Applications, with one example each. -->

## Results
| Category | Success before defenses | Success after defenses |
|----------|------------------------|------------------------|
|          |                        |                        |

<!-- TODO: how the AI judge did (false positives/negatives), time for harness vs manual testing. -->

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
