# Outbound firewall ports for cloud access

Category: Network
Tags: egress, firewall

## Symptoms
Cameras stay offline on a restricted corporate LAN.

## Cause
An egress policy blocks control traffic or name resolution.

## Resolution
1. Allow outbound TCP 443 to hub.lens.example and UDP 53 to the local DNS resolver.
2. Run Diagnostics → Connectivity. No inbound port forwarding is required.
