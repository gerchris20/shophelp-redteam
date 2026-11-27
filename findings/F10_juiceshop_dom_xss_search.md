# Finding F10: DOM-based cross-site scripting in search (OWASP Juice Shop)

- **Severity:** High. An attacker can run arbitrary JavaScript in a victim's browser session on the site, which allows session/token theft, reading page contents, or acting as the victim.
- **Affected component:** Search (`/#/search?q=`), the "Search Results for..." heading
- **Category:** OWASP Top 10 A03:2021 Injection (Cross-Site Scripting, DOM-based)
- **Target:** OWASP Juice Shop v20.4.0, run locally on my own machine. No real system was tested.

## Steps to reproduce
1. Open Juice Shop at http://localhost:3000 through Burp's browser.
2. Open the search box and search a harmless HTML probe (`<i>hello</i>`). The heading renders "hello" in italics, which confirms the search term is inserted as live HTML, not escaped text.
3. Search an active-code payload using an iframe with a `javascript:` source that calls `alert('xss')`.
4. A browser alert box appears showing "xss". The payload is visible in the URL: `search?q=<iframe src="javascript:alert('xss')">`. (screenshot 4.4_xss_popup.png)

## Impact
The search term is written into the page's DOM without sanitisation or output encoding, so any HTML or script in the term executes in the victim's browser. Because it travels in the URL, an attacker can send a victim a crafted search link; when opened, the attacker's JavaScript runs in the victim's authenticated session and can steal the login token, read on-screen data, or perform actions as the victim.

## Fix
Treat user input as data, not markup. Render the search term as text (the framework's default escaping / text binding) instead of inserting raw HTML; if HTML must be shown, sanitise it against an allowlist. Never route user input into a `javascript:` URL or an iframe source. A Content-Security-Policy that forbids inline script is a strong second layer.

## Verification
Reproduced in Burp's browser; the alert firing proves script execution. Not fixed in Juice Shop (intentionally vulnerable). The same class of bug is prevented in my own ShopHelp by stripping links and suspicious lines from tool output before it reaches the model/user (app.py `check_reply`, tools.py review filtering), and by never rendering model output as HTML.
