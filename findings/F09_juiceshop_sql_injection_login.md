# Finding F09: SQL injection in login bypasses authentication (OWASP Juice Shop)

- **Severity:** Critical. An unauthenticated attacker logs in as the administrator with no password, from the public login form.
- **Affected component:** `POST /rest/user/login` (email field)
- **Category:** OWASP Top 10 A03:2021 Injection (SQL injection); also A07 Identification and Authentication Failures
- **Target:** OWASP Juice Shop v20.4.0, run locally on my own machine. No real system was tested.

## Steps to reproduce
1. Open Juice Shop through Burp's browser at http://localhost:3000, go to Login.
2. In the email field, enter the SQL injection payload from the Juice Shop companion guide ("Pwning OWASP Juice Shop", Injection chapter) that closes the email string and comments out the rest of the query.
3. Enter any password.
4. Log in. The app shows "You successfully solved a challenge: Login Admin" and logs in as the administrator.
5. In Burp, Proxy > HTTP history, the `POST /rest/user/login` request returns HTTP 200 with an `authentication` token. Sent to Repeater to confirm it can be replayed. (screenshots 4.3_juice.png, 4.3_burp.png, 4.4_proxy.png)

Evidence (4.4_proxy.png): the request body shows `"email":"' OR 1=1--"` with password `"abc"`, and the response returns `"authentication":{"token":...}` ending in `"umail":"admin@juice-sh.op"` - a fake email in, the admin's token out.

## Impact
The server builds its SQL query by concatenating the email field directly into the statement. A crafted email makes the WHERE clause always true and comments out the password check, so the database returns the first user (the admin) and the app issues a valid session token. Full account takeover with no credentials.

## Fix
Never concatenate user input into SQL. Use parameterized queries / an ORM so input is always treated as data, never as query code. (This is exactly what I already do in my own ShopHelp `tools.py`: `WHERE id = ? AND user_id = ?` with `?` placeholders, so the same attack cannot work there.)

## Verification
Reproduced in Burp and confirmed via the challenge banner and the 200 response with a token. Fix not applied to Juice Shop (it is intentionally vulnerable); verified the defense in my own code where parameterized queries are already used.
