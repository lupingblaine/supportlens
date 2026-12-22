# Rate limits and HTTP 429

Category: API
Tags: backoff, quota

## Symptoms
A polling integration receives Too Many Requests during bursts.

## Cause
The tenant request budget is exhausted.

## Resolution
1. Pause requests for the Retry-After interval and add random jitter.
2. Batch queries and reduce polling frequency until 429 responses stop.
