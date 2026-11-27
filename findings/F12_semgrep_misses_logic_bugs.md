# Finding F12: Static analysis (Semgrep) missed the project's real bugs

- **Severity:** Informational (a result about tooling, not a vulnerability in the app). Important because it shows the limits of automated scanning.
- **Affected component:** My own ShopHelp code (`app/`), scanned with Semgrep OSS
- **Category:** Tooling evaluation / methodology (relates to OWASP LLM06 Excessive Agency and A01 Broken Access Control, the bugs it missed)
- **Scope:** Semgrep OSS 1.187, `--config auto` (290 registry rules), run on my own code only.

## What I did
1. Scanned the fixed code: `semgrep --config auto app` -> 0 findings, 290 rules, 100% parsed. Expected: the fixes use parameterized SQL and no dangerous functions, so there is nothing mechanical to flag.
2. Scanned the original vulnerable code (Phase 1, commit 33e40c5) for comparison. First attempt was invalid: saving the file with PowerShell `>` produced UTF-16, and Semgrep reported "Parsed lines: ~0.0%" (it read nothing). Re-extracted as UTF-8 and reran: **0 findings, 100% parsed.**

## Result
Semgrep OSS found **0 issues in both the vulnerable and the fixed code.** The bugs it missed in the vulnerable version were:
- `issue_refund` with no limit and no ownership check (unlimited refund, IDOR)
- `lookup_order` returning any user's order (IDOR / broken access control)
- `read_review` path traversal via `REVIEWS / f"{name}.txt"`

## Why it missed them
These are **business-logic flaws**, not mechanical patterns. A missing `WHERE user_id = ?` or a missing refund cap looks like ordinary, valid Python; there is no dangerous function call or string-built SQL for a generic rule to match. Semgrep OSS is good at mechanical issues (string-concatenated SQL, `eval`, command injection, hardcoded secrets), and my code never had those, even when it was vulnerable.

## Lesson / Fix
Use SAST as a cheap first pass, not a safety net. The flaws that mattered most here were only found by **manual testing and the red-team harness** (Phases 2 and 3), where a human decides what the code is *supposed* to allow. This mirrors the AI-judge result in Phase 3: automated tools are a filter, not a replacement for human review. A gap worth noting: an evaluation sanity check (does the tool parse the file at all?) is essential; the UTF-16 mistake would have silently reported a false "clean."

## Verification
Both scans rerun with 100% parse rate; comparison based on real output, not assumption.
