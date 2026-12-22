# Recover a failed firmware rollout

Category: Devices
Tags: boot loop, recovery

## Symptoms
Devices repeatedly reboot after an OTA release.

## Cause
The new image failed its startup health check.

## Resolution
1. Pause the rollout. Hold Recovery for five seconds during startup to select the previous image.
2. Verify the restored build and attach boot logs to a release case.
