# Clock drift and TLS validation

Category: Network
Tags: NTP, time

## Symptoms
Logs show certificate not yet valid after a power outage. Timestamps are years behind.

## Cause
The camera clock has lost synchronization.

## Resolution
1. Permit UDP 123 to the site NTP server and select Sync now in Time settings.
2. Check UTC against the console and retry the handshake.
