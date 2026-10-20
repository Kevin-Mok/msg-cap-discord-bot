# Count only Pistol tweet messages

Filter Pistol's messages before live accounting and history recovery so ordinary chat cannot consume quota or become a deletion candidate. Keep other authors and existing accounting unchanged.

## Scope and decisions

- Pistol is account 142822767497052161. Require an HTTP(S) x.com or twitter.com URL with a username/status/numeric-ID path; allow www/mobile hosts, query strings, angle brackets and surrounding commentary.
- Share one predicate between the live adapter and recovery. Tracker remains a content-independent accounting component.
- Discovery requires revising scope: enable Message Content on both live Discord clients and in Developer Portal setup instructions. Without it Discord supplies empty content and valid tweets would be skipped. Invite-only login remains unchanged.
- Follow-up supersedes the original saved-total policy: recovery can positively identify surviving ordinary chat and must refund those active events from sent, including events already marked unretained. Preserve missing/deleted messages because their bodies cannot be classified. Apply correction atomically, once, without affecting resets or other users.
- Preserve pre-existing README changes and two untracked October 7 prompt/incident files. Commit-session follow-up authorizes a focused commit and upstream push; no config, live database or restart changes requested.
- Memory lookup: `pistol tweet counting messages` returned unrelated gateway/retry/channel incidents; none diagnose this issue. Root cause: both Discord adapters pass ordinary Pistol chat to accounting without checking content.

## Atomic plan

- [x] Add live/history regressions and observe expected RED.
- [x] Add shared URL predicate and use it in both adapters; update pair fixtures to contain tweet links.
- [x] Update README and grouped smoke checks; run full tests, compile and direct predicate checks.
- [x] Reproduce the user's four saved chats / zero retained mismatch; correct positively identified chat events and verify repeat recovery, database reopening, deleted tweets and reset windows.

## Risks and rollback

Tweet links are identified syntactically, without opening X or requiring network access. Edits do not change sent counts. Revert the two adapter gates and shared predicate to restore prior behavior; no schema changes.

## Handoff

Cursor prompt: Read this plan and docs/smoke-tests.md, preserve unrelated work, run unittest discovery, and verify the Pistol tweet-only smoke checks after an authorized deployment restart. Record live outcomes separately from offline tests.

Suggested commit: `fix: count only Pistol messages containing tweet links`.

## Verification

RED: live counted 4 instead of 2 and recovery counted 3 instead of 2. Both Message Content checks also failed before enabling the flags. URL punctuation/quote cases failed before boundary correction. Final `.venv/bin/python -m unittest discover -s tests -q` passed all 213 tests, exit 0; compileall and direct preview CLI checks passed. Preview outputs were no/yes/yes for ordinary Pistol chat/a tweet/another user's chat; ASCII and help worked. Pyright is unavailable. README sync review updated eligibility and all intent/setup claims while preserving unrelated README content. No tracked configuration changed.

Manual plan: enable Message Content in Developer Portal, restart, then perform docs/smoke-tests.md's Pistol tweet-only checks. Ordinary Pistol chat stays uncounted and undeleted, a valid tweet counts once, an unrelated user's chat still counts, and restart recovery uses the same filter. Follow-up correction refunds positively identified surviving chat automatically; missing/deleted messages cannot be classified and retain their sent totals. No live activation, commit or push performed. Rollback is the two adapter gates, predicate and intent/setup changes; no migration.

Final review: whitespace check passed. Canonical postmortem ledger was updated with an explicit no-new-general-learning decision while preserving pre-existing ledger edits; the targeted report check passed with no errors. No outstanding learning update. Documentation includes the Message Content requirement, offline preview options and live grouped checks.

## Saved-count follow-up verification

The exact four-chat regression failed at 4 sent instead of 0; the mixed deleted-tweet regression failed at 3 instead of 2. Recovery now passes known rejected IDs to the existing atomic accounting merge, deactivates matching active Pistol events and refunds sent once. Inactive resets, protected live posts and deletion tombstones are excluded. Database failure leaves memory and persisted state unchanged. Focused 7 tests and full 216-test suite passed (exit 0). Independent review found no correctness concern. New credential-free preview_pistol_recovery.py covers chat, mixed and reset scenarios using two recovery scans and asserted expectations. README and grouped smoke checks describe automatic correction and its missing-content limit. Activation still needs a restart; no live state was changed.

Direct previews observed `4 -> 0; retained: 0`, `6 -> 2; retained: 1`, and `0 -> 0; retained: 0`; ASCII/help, compilation and whitespace checks passed. Canonical report hash and ext-content-filter-counter-reconciliation guidance were updated; targeted memory validation passed with no errors. Suggested follow-up commit: `fix: refund previously counted Pistol chat during recovery`. Cursor handoff: run full unittest discovery and the three recovery preview scenarios, then restart the deployment and verify its 4/0 chat-only status becomes 0/0 after history recovery; preserve missing/deleted tweet counts and unrelated work.

## Delivery milestone — fix: count only Pistol tweet messages

Session 01a15a0e-1a13-70e3-ac21-f6191dbd98f9: helper attribution returned unsafe because no runner writes were detected. Direct-write fallback uses the initial Git baseline and observed source/test/doc/preview writes. Include the entire session change plus this plan and the October 20 incident; stage only the in-scope README hunks. Exclude its pre-existing outage-prompt footer, the October 7 incident and the outage prompt. Canonical ledger/guidance changes remain in the separate linux-config checkout.

Fresh pre-commit verification passed 216 tests and compilation. README recruiter-sync review passes: hook and stack rationale precede setup; eligibility, intent activation, preview options and recovery behavior match code. Milestone is ready for main → origin/main after exact-candidate privacy validation. Completed: filter, saved-chat correction, regressions and documentation. Remaining: live restart/portal intent and smoke checks. No implementation blocker; no schema migration. Rollback is a source revert, with corrected historical chat totals intentionally retained.

Privacy gate result: BLOCKED, 18 findings across the complete candidate tree: home_path in ten pre-existing docs/plans/prompts; sensitive_path in six recovery-named source/doc/test paths (including two session-touched sources); email for author and committer identity. The repo has no local scanner or active gate hook, so the canonical shared scanner was used with explicit --repo. No credential/provider-token category appeared. Required skill treats all findings as blocking. Fifteen reviewed session files are staged, with unrelated README footer and October 7 prompt/incident left unstaged. No commit or push attempted; user policy decision is required before proceeding without a passing gate. Do not silently weaken the scanner or rewrite unrelated files.

User approved: “Approve this scoped commit despite these findings.” This explicit exception authorizes delivery of the reviewed 15-file candidate with the described privacy findings; scanner policy and hooks remain unchanged. Milestone 1 — `fix: count only Pistol tweet messages`: filter, recovery correction, tests, previews, README, smoke checks, lesson and matching plan/incident are ready for one commit and push to origin/main. Implementation is verified; no delivery blocker remains under the user's exception. Remaining after push: enable portal intent if needed, restart and perform live smoke checks. Preserve all unrelated dirty work.
