# API keys
Authorization header:
``` http
Authorization: ApiKey abc123xyz
```

Cookie header:
``` http
Cookie: ApiKey abc123xyz
```

Custom header:
``` http
X-API-Key: abc123xyz
```

Sometimes in URL, but not secure:
``` http
https://api.example.com/v1/devices?api_key=abc123xyz
```

* Easy to implement and test
* Works for internal, non-critical, tightly controlled environments
* Static keys, no rotation
* No granularity, full access
* No scope-based limitations

# Bearer tokens

1. Client authenticates (with username and password or client creds)
2. API responds with a time-limited access token
3. The token is used in `Authorization` header in subsequent requests

``` http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6
```

* Tokens may be short-lived, less exposure
* Often include metatada (expiration, scopes, userID)
* More secure
* Scripts must handle token generation and refresh

# Basic HTTP Auth

"admin:password" encoded in base64:

``` http
Authorization: Basic YWRtaW46cGFzc3dvcmQ=
```

* Very easy to implement in scripts
* Supported by some legacy API
* Password only obfuscated, not encrypted
* Creds are sent with every request
* No support for token expiration, refresh, permission scopes

# OAuth 2.0

1. User sends authentication request
2. Server redirects to the SSO service with enclosed `client_id`, `scope`, `redirect_uri`.
3. SSO service validates the user identity and redirects user to the `redirect_uri` with enclosed OAuth `code`. 
4. User makes request to API server with the auth `code` and obtains `access_token` and `refresh_token`.
5. `access_token` is used for subsequent requests.

# JWT (JSON Web Token)

1. Client sends a POST auth request with credentials to API server
2. Server checks creds and creates a JWT that is *Base64UrlEncoded*, looks like `xxxxx.yyyyy.zzzzz`, and contains:
    * **Header**: defines the algorithm (HS256)
    * **Payload**: "claims" (`user_id: 123, role: admin, exp: 1 hour`)
    * **Signature**: based on header and payload signed using a **Secret Private Key** (only known by server)
3. Server sends the JWT back to the client in response body.
4. Client saves the token in memory or local storage.
5. Client attaches the token to the ``Authorization`` header of every subsequent request: ``Authorization: Bearer xxxxx.yyyyy.zzzzz``
6. Server **does not** lookup the token in a database. Instead, it:

    1. Takes the **Header** and **Payload** from the incoming request
    2. Recalculates the signature using the **Secret Private Key**
    3. Compares the results with the **Signature** provided in the token.
    4. Checks the `exp` (expiration) claim
    5. Checks other claims to grant access to requested resource.

# Authentication best practices

* Never hardcode secrets
* Rotate tokens regularly
* Use least privilege
* Log carefully and sanitize output
