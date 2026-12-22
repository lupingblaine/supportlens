# API authentication returns 401

Category: API
Tags: bearer, OAuth

## Symptoms
REST calls return 401 invalid_token even though the client ID is correct.

## Cause
The access token expired or the Authorization header is malformed.

## Resolution
1. Request a fresh token from /oauth/token with the registered client credentials.
2. Send Authorization: Bearer <token> and retry. Check the expiry before caching.
