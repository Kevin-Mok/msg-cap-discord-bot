# New tweet selected before older pairs at cap

This report tracks why cap cleanup deletes a newly posted Pistol tweet and how to verify that older candidates replace it instead.

## Symptom and impact

The user reports new posts disappear at cap instead of an older random Pistol/Saucy pair. New tweets may disappear before Saucy replies, preventing a new complete pair.

## Evidence and diagnosis

`Tracker.process` records the incoming message before building the unmatched-first pool. When all older originals have replies, the incoming original is the only unmatched candidate. The existing test explicitly expects message 3 to be deleted. Cleanup also uses cumulative sent count, so deleting an older pair for Pistol can be followed by another cleanup when the new Saucy reply arrives despite available retained capacity.

Memory lookup `pistol saucy` found no matches. The broad symptom query returned unrelated entries; none applies. Diagnosis comes from source tracing and the existing intentional newest-deletion assertion.

## Resolution and verification

Protect incoming pair members and exclude older replies whose source is protected. Select older unmatched messages first, then a random older pair. Pistol/Saucy cleanup uses retained capacity to avoid another deletion on the new reply's arrival; sent remains cumulative. Missing-candidate retries stop when capacity is restored. Other authors retain the original sent-based policy. Review found `/cap_status` still described sent-based replacement for paired accounts; a defining command regression preceded the retained-based remaining count, label and explanation correction.

Nine expected pair RED failures reproduced the bug (including deleted IDs `[3, 12]` instead of `[1, 10]`). The command regression produced two expected failing subtests showing 0 rather than 1 remaining. Final checks passed: 22 pair cases, one status regression and 224 full-suite tests; compileall and whitespace checks. Three credential-free preview scenarios assert actual deletions and retained IDs, including the full original-then-reply sequence. Independent review verified core cleanup and the follow-up status correction. README, grouped smoke checks and the active plan describe the new policy.

## Status and limits

Code-level fix verified; live activation pending restart and private-channel smoke checks. No live Discord changes or deletes performed. Paired deletion remains best effort: API failure can leave half a pair, and duplicate replies sharing only a protected source can leave no safe candidate. No type checker is installed. No schema/config changes, commit or push performed. Roll back the source changes to restore the previous policy.

## Learning

The repo-specific lesson is recorded in tasks/lessons.md. Canonical memory registration uses an explicit no-new-cross-repository-learning decision: this is a product-specific change to newest-pair eligibility and per-account retention policy, with no additional general remedy. The original report and verification evidence remain the authoritative account.
