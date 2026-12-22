# API returns 403 for clip downloads

Category: API
Tags: scopes, OAuth

## Symptoms
Listing cameras succeeds but downloading recordings returns 403 insufficient_scope.

## Cause
The API application lacks clips.read for the target site.

## Resolution
1. Have an administrator grant clips.read to the integration at that site.
2. Issue a new access token and retry the download.
