# SupportLens evaluation

k = 3, cosine threshold = 0.6

| Hit@1 | Hit@3 | MRR | OOS refusal |
| --- | --- | --- | --- |
| 0.9412 | 1.0000 | 0.9657 | 1.0000 |

| Result | Question | Expected | Top | Cosine | Rank | Refused |
| --- | --- | --- | --- | --- | --- | --- |
| FAIL | Every Apple handset went silent overnight but Android still works. BadCertificate appears. | push-cert | push-cert | 0.508 | 1 | yes |
| FAIL | Events are visible but one user's phone shows no banner despite Accepted delivery. | push-permission | push-permission | 0.505 | 1 | yes |
| FAIL | How do I fix Unregistered after reinstalling Lens Mobile? | push-token | push-token | 0.555 | 1 | yes |
| FAIL | Why do alerts stop at exactly 9 pm every evening? | push-schedule | push-schedule | 0.516 | 1 | yes |
| FAIL | How do I pair a brand new blue blinking unit? | register | register | 0.412 | 1 | yes |
| FAIL | Secondhand unit says someone else owns it. Will wiping help? | ownership | retention | 0.139 | 2 | yes |
| PASS | My C2 cannot see my 5 GHz router during setup. | wifi | wifi | 0.651 | 1 | no |
| PASS | Which outbound firewall ports are required for cloud connectivity? | ports | ports | 0.729 | 1 | no |
| PASS | After a blackout the date is years off and TLS says not yet valid. | clock | clock | 0.627 | 1 | no |
| PASS | How can I renew an expiring mTLS identity without disconnecting a camera? | device-cert | device-cert | 0.637 | 1 | no |
| PASS | What is the procedure to upgrade camera firmware? | firmware | firmware | 0.632 | 1 | no |
| FAIL | Our fleet is stuck in a boot loop after OTA. How do we revert? | rollback | rollback | 0.597 | 1 | yes |
| PASS | Why does my REST call return 401 invalid_token? | api-token | api-token | 0.707 | 1 | no |
| PASS | Listing works but fetching clips gives insufficient_scope. Which grant do I need? | api-scope | api-scope | 0.610 | 1 | no |
| FAIL | My integration hits HTTP 429. When should it retry? | rate | rate | 0.589 | 1 | yes |
| PASS | How do I prevent processing the same webhook twice? | webhook | webhook | 0.744 | 1 | no |
| FAIL | The picture lags behind reality. How can I make it catch up? | latency | latency | 0.443 | 1 | yes |
| FAIL | Why is footage pitch black only after sundown? | black | black | 0.569 | 1 | yes |
| FAIL | I see footage but hear nothing. Can I restore old voices? | audio | audio | 0.558 | 1 | yes |
| PASS | How do I fix No card for a freshly inserted microSD? | sd | sd | 0.697 | 1 | no |
| FAIL | How can I automatically replace old footage when the card is full? | sd-full | sd-full | 0.536 | 1 | yes |
| FAIL | Can I retrieve last month's vanished footage on Basic? | retention | retention | 0.470 | 1 | yes |
| PASS | How do I save an MP4 for offline review? | export | export | 0.709 | 1 | no |
| FAIL | Which role lets staff watch without changing settings? | roles | roles | 0.484 | 1 | yes |
| PASS | My invitation link expired after a weekend. What now? | invite | invite | 0.723 | 1 | no |
| FAIL | I replaced my phone and can't generate login codes. | mfa | mfa | 0.518 | 1 | yes |
| FAIL | Several locations went down together. Who should I page and how often do I update? | escalate | escalate | 0.527 | 1 | yes |
| FAIL | How do I gather a troubleshooting bundle before restarting? | logs | logs | 0.590 | 1 | yes |
| FAIL | Every passing vehicle sets off my detector. How can I exclude the street? | zones | zones | 0.566 | 1 | yes |
| FAIL | How do I hide my neighbor's window from future recordings? | privacy | privacy | 0.428 | 1 | yes |
| FAIL | The switch overloads when IR starts and units restart. | poe | poe | 0.483 | 1 | yes |
| PASS | What causes NXDOMAIN even though IP connections work? | dns | dns | 0.624 | 1 | no |
| PASS | How do I bake banana bread? | refuse | push-token | 0.121 | — | yes |
| PASS | Who won the World Cup in 1998? | refuse | rate | 0.079 | — | yes |
| PASS | How do I change the oil in a diesel truck? | refuse | device-cert | 0.127 | — | yes |
| FAIL | Can visitors observe without making changes? | roles | escalate | 0.303 | 3 | yes |
| FAIL | Why does the picture lag behind reality? | latency | latency | 0.437 | 1 | yes |
