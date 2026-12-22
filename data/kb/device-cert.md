# Rotate device identity certificates

Category: Security
Tags: mTLS, renewal

## Symptoms
Fleet Health shows a client identity expiring within seven days.

## Cause
The device mTLS credential needs renewal before its validity window ends.

## Resolution
1. Keep the unit online. In Fleet → Identity choose Rotate certificate.
2. Wait for a new serial and successful reconnect before revoking the old credential.
