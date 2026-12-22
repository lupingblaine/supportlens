# Push failures after APNs certificate expiry

Category: Notifications
Tags: iOS, expiry

## Symptoms
All iPhone users stopped receiving motion alerts together. Android delivery continues. Delivery logs show BadCertificate.

## Cause
The tenant APNs provider certificate expired or belongs to another topic.

## Resolution
1. Open Cloud Console → Messaging → Apple. Check expiry and bundle ID.
2. Rotate the APNs certificate for the matching topic. Send a test push and confirm Accepted in Delivery.
