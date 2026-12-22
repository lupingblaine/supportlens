# DNS lookup failures

Category: Network
Tags: resolver, hostname

## Symptoms
Connectivity reports NXDOMAIN for hub.lens.example although IP connectivity works.

## Cause
A local resolver has a stale negative entry or filtering rule.

## Resolution
1. Check the hostname with the assigned resolver and review DNS filtering.
2. Clear the stale entry and repeat the cloud connectivity check.
