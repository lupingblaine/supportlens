# Duplicate webhook deliveries

Category: API
Tags: events, retries

## Symptoms
The same event ID arrives multiple times at a callback endpoint.

## Cause
A slow acknowledgement causes automatic retries.

## Resolution
1. Persist event IDs and ignore duplicates. Queue processing and return HTTP 202 within two seconds.
2. Check callback latency in Integrations → Delivery.
