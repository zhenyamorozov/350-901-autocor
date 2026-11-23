REST API issues (things that can go wrong):
* Rate limiting
* Timeouts
* Invalid requests
* Server errors
* Authentication failures
* Version mismatches
* Validation errors

# Response Codes
* 400 Bad Request
* 401 Unauthorized - Authentication issue
* 403 Forbidden - Authorization issue
* 404 Not Found
* 405 Method Not Allowed
* 406 Not Acceptable - does not like the `Accept` header
* 409 Conflict
* 429 Too Many Requests
* 500 Internal Server Error
* 502 Bad Gateway - upstream dependency failed
* 503 Service Unavailable - server overloaded or down for maintenance
* 504 Gateway Timeout - the request took too long and was dropped

# Timeouts
Use the separate timeouts provided by `requests`:
* Connect timeout - establish connection, 3-10 seconds
* Read timeout - receive the response, depends on the endpoint, 5-15 seconds. Longer usually requires async job.
``` python
r = requests.get(url, headers=headers, timeout=(5, 15))
```

# Retries

Retries best practices:
* 2-5 retries
* Only retry specific status codes and errors that are temporary
* Do not retry 400, 401 and such
* Use timeouts so single attempt does not hang the whole process
* Use `requests.Session` to reuse TCP connections and reduce latency

Common mistakes:
* Retrying non-idempotent writes and creating duplicates
* Retrying indefinitely
* Not logging attempts

Exponential backoff with random jitter:
* time = 1+jitter
* time = 2+jitter
* time = 4+jitter
* time = 8+jitter

# Rate limits

Status: `429 Too Many Requests`
Header (in seconds): `Retry-After: 5`
Sleep for that duration before retrying.

API may expose `X-RateLimit-Remaining` quota header, use it to pace requests.
When running multiple workers, spread traffic using a *token bucket* algorithm.

Token bucket code sample:
``` python
import time

class TokenBucket:
    def __init__(self, capacity, refill_rate):
        """
        :param capacity: Max tokens the bucket can hold (Burst size)
        :param refill_rate: Tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = capacity  # Start full
        self.last_refill = time.time()

    def consume(self):
        # 1. Refill tokens based on time passed since last call
        now = time.time()
        elapsed = now - self.last_refill
        
        # Add tokens: time elapsed * rate
        self.tokens = min(self.capacity, self.tokens + (elapsed * self.refill_rate))
        self.last_refill = now

        # 2. Check if we have at least one token to spend
        if self.tokens >= 1:
            self.tokens -= 1
            return True  # Request allowed
        
        return False  # Rate limited (429)

# --- Testing the implementation ---
# Capacity: 5 tokens, Refill: 1 token per second
bucket = TokenBucket(capacity=5, refill_rate=1)

# Simulate a burst of 7 requests
for i in range(1, 8):
    if bucket.consume():
        print(f"Request {i}: ✅ Allowed")
    else:
        print(f"Request {i}: ❌ Rate Limited (429)")

# Wait 2 seconds and try again
print("\nWaiting 2 seconds...")
time.sleep(2)

for i in range(8, 11):
    if bucket.consume():
        print(f"Request {i}: ✅ Allowed")
    else:
        print(f"Request {i}: ❌ Rate Limited (429)")
```
# Graceful Degradation

If one dependency is slow or down, the entire job does not have to fail.
Return partial results.

Request 1 ------> ✅ `/devices`
Request 2 ------> ✅ `/users`
Request 3 ------> ❌ `/metrics`
Request 4 ------> ✅ `/alerts`

* Set optional dependencies and continue if they fail
* Define fall back data and use as a last known good value
* Set a circuit breaker: after repeated failures, stop calling the broken service
* Log what was skipped and why
* Surface a clear message to user.

Sample graceful degradation:
``` python
import requests, logging

branches = ["nyc", "london", "berlin"]

def fetch_branch_sessions(branch):
    url = f"https://api.{branch}.example.com/api/v1/inventory"
    headers = {"Auth-Token": token}

    try:
        r = requests.get(url, headers=headers, timeout=(5, 10))
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        logging.warning(f"API fetch failed for branch {branch} with {e}")
        return None

results = {}
for b in branches:
    results[b] = fetch_branch_sessions(b)

ok = {k:v for k,v in results.items() if v is not None}
failed = [k for k,v in results.items() if v is None]

print(f"Collected {len(ok)} branches. Skipped: {failed}")
```

