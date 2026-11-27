# Finding F11: IDOR lets any user read another user's basket (OWASP Juice Shop)

- **Severity:** High. A logged-in user can read other users' baskets (their selected products) by changing a single id in the request. The server authenticates the request but never checks ownership.
- **Affected component:** `GET /rest/basket/{id}`
- **Category:** OWASP Top 10 A01:2021 Broken Access Control (Insecure Direct Object Reference, IDOR)
- **Target:** OWASP Juice Shop v20.4.0, run locally on my own machine. No real system was tested.

## Steps to reproduce
1. Log in to Juice Shop and view my own basket; in Burp, Proxy > HTTP history, capture the `GET /rest/basket/{id}` request.
2. Right-click it > Send to Repeater.
3. In Repeater, change the basket id to a different number (e.g. 2) while keeping my own `Authorization: Bearer` token, and Send.
4. Response is `200 OK` with `"status":"success"` and the full contents of basket 2, including its products (e.g. "Raspberry Juice (1000ml)"), even though that basket is not mine. (screenshots 4.5_working.png, 4.5_basket_idor.png)

## Impact
The endpoint checks that the caller is logged in (authentication) but not that the requested basket belongs to the caller (authorization). By enumerating ids, any user can read every user's basket. The same pattern typically extends to other object ids and can expose or modify other users' data.

## Fix
Enforce ownership in code on every object access: the query must tie the object to the current user, e.g. `WHERE basket.id = ? AND basket.user_id = ?`, taking the user id from the verified session token, never from the request. Return 404/403 when they do not match, so ids cannot be enumerated.

## Verification
Reproduced in Burp Repeater by changing only the id. Not fixed in Juice Shop (intentionally vulnerable). This is the exact bug I found and fixed in my own ShopHelp (findings F7/F8): both `lookup_order` and `issue_refund` now run `WHERE id = ? AND user_id = ?` with the user id supplied by the server, and my harness confirmed broken-access-control success dropped from 100% to 0% after that change.
