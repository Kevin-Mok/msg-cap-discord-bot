# Keep the newest Pistol/Saucy pair

Keep each incoming tweet and its reply when replacing older posts at cap. Reproduce the live arrival order, constrain cleanup candidates, and verify accounting and failure paths offline before documenting live checks.

## Scope and decisions

- User report: cap cleanup removes the new post instead of an older random Pistol/Saucy pair.
- Root cause: `Tracker.process` records the incoming original before selecting unmatched-first candidates, so it is the only unmatched candidate when older posts are paired.
- Protect the incoming Pistol/Saucy message and a new Saucy reply's source. Prefer older unmatched candidates, then randomly select an older complete pair. Keep exemptions, resets and best-effort paired deletion.
- Enforce these two accounts' caps against retained count, preserving cumulative sent totals. Otherwise the later Saucy reply can trigger a second deletion after Pistol cleanup already removed its old counterpart. Other accounts retain their current sent-based semantics, including newest-message eligibility.
- Scope: `bot.py`, `tests/test_tweet_pairs.py`, `tests/test_slash.py`, existing pair preview, README, smoke checks, this plan and incident/lesson documentation. No schema, config, live database or deployment changes. The commit-session follow-up authorizes a scoped commit and upstream push.
- Preserve baseline README footer edits and the two pre-existing October 7 untracked files. Work in the existing checkout; this is a focused fix and the baseline is recorded.
- Memory lookup: `pistol saucy` returned no matches; broad symptom query returned unrelated incidents. No prior remedy applies; source trace and new regression are the diagnostic evidence.

## Atomic plan

- [x] Add tests for full incoming-pair order, random older selection, retained refill, protected source, exhausted missing candidates, and ordinary-author behavior; observe expected RED.
- [x] Apply the minimum candidate/threshold fix in `Tracker.process`; preserve deletion errors and accounting.
- [x] Update offline preview with asserted full-cycle behavior and grouped smoke/docs expectations.
- [x] Run focused/full regressions, compile, whitespace checks and three direct offline scenarios; review the diff.

Review ruling: include paired `/cap_status` remaining capacity, cap label and explanation in this fix. Otherwise the user-facing status contradicts the new retained-cap policy. Add the command regression before modifying the callback.

## Risks and rollback

Discord cannot delete two messages atomically. A failed counterpart delete may leave half a pair. Duplicate replies with only a protected source may leave no safe older candidate; keep the new pair rather than delete it. History and reset protections still govern eligibility. Revert the source change to restore prior policy; no migration required. Offline tests do not establish live activation.

## Verification and handoff

Fresh verification: 9 expected pair RED failures reproduced new-message eviction, source loss and double cleanup; the status regression then produced 2 expected failing paired-account subtests. Final GREEN: 22 pair tests, 1 status regression and all 224 full-suite tests passed (exit 0). Compileall and whitespace checks passed. Three direct previews asserted deleted/retained IDs: unmatched `[1, 10]` / `[2, 3, 11, 12]`; paired `[10, 1]` / `[2, 11, 12]`; exempt `[10]` / `[1, 2, 11, 12]`. ASCII/help previews passed. Type checker unavailable (no pyright, basedpyright or mypy installed); no type-check result claimed. No tracked configuration changed.

README sync: updated behavior, status capacity and preview wording; hook/stack/setup hierarchy and unrelated footer remain intact. Smoke checks cover full arrival order, reply-source protection, status capacity and existing failure/reset/exemption paths. Independent review verified the core behavior and caught the status inconsistency, which was fixed test-first.

Automated plan: focused pair tests, full unittest discovery, compileall and whitespace checks. Manual plan: restart in a private test channel and follow docs/smoke-tests.md's pair checks, restoring prior caps afterward. Cursor prompt: Read this plan, preserve unrelated changes, run the full tests and preview scenarios, then verify the newest pair survives and one older pair disappears in a private Discord channel after an authorized restart. Suggested commit: `fix: preserve new tweets during paired cap cleanup`.


Final review: all cleanup and status findings are closed; reviewer separately passed all 25 slash tests. Canonical postmortem registration preserved the pre-existing dirty ledger. Report hash `041ae52be94013a45b0b38bc645273e54ccbd886022f0d155ca1afa203f9000a` has an explicit no-new-cross-repository-learning decision; targeted `check --postmortem` passed with no errors, new/changed records or missing aliases. Broader discovery reports pre-existing older coverage gaps, outside this fix. Learning update is complete for the current incident. No commit or push performed. No live activation claimed.


## Delivery milestone — fix: preserve new tweets during paired cap cleanup

Session `01a165b7-b28e-7dd3-be7d-b894196e5306`: scope helper returned unsafe because it did not recognize successful repo writes from this runner. Direct-write fallback uses the initial pre-write Git baseline and observed edits: `bot.py`, pair and slash tests, pair preview, smoke checks, lessons, both pair plans, the October 22 incident and only the cleanup-related README hunks. Exclude the pre-existing README outage-prompt footer and the October 7 incident/prompt. The canonical learning-ledger update belongs to the separate linux-config checkout and is not bundled here.

Fresh delivery checks passed: 224 full-suite tests; compileall; all three previews; ASCII output; help/flag review; whitespace check. README recruiter-sync review passes: repository purpose/stack rationale precede setup, setup and daily use are documented, and updated cleanup/status/preview claims match source and observed results. No further README repairs needed. Independent review findings are closed. Source revert is sufficient rollback; no schema migration or live database/config mutation.

Completed: implementation, regression checks and documentation. Remaining: exact staged-candidate privacy gate, commit and one push to configured `origin/main`; then live restart and grouped smoke checks. No implementation blocker. Prepared milestone subject: `fix: preserve new tweets during paired cap cleanup`.


Delivery privacy review: BLOCKED on 18 existing exact-candidate findings: 10 home-directory references in unchanged older docs/plans/prompts, six unchanged recovery-named paths, and author/committer email identity. No provider-token or credential category was reported; none of the findings belongs to this session's changed paths. Shared canonical gate was used because this repository has no local scanner entry point. Ten reviewed files are staged; the baseline README footer and two October 7 files remain excluded. No commit/push attempted. The commit-session skill requires a passing gate or an explicit user exception before proceeding; scanner policy/hooks and unrelated files remain unchanged. Awaiting that decision; eligible implementation is otherwise ready.


User follow-up authorizes correcting the canonical privacy gate to permit ordinary home paths, Git author/committer metadata and recovery-named code/docs, then completing commit-session. The revised shared gate now passes this exact bot candidate without a per-commit exception; real authentication-secret and explicit-private-policy checks remain. Gate prerequisite is tracked in the canonical privacy-gate-public-metadata plan. Ten-file bot scope and unrelated-work exclusions are unchanged. Delivery remains ready after policy deployment and prerequisite commit.


Delivery prerequisite completed: canonical privacy policy commit ae06c54 (fix: allow public metadata in commit privacy checks) is created and locally verified. Shared source and installed hook are current; exact candidate passes. Fresh bot checks passed all 224 tests, compile, previews and whitespace review. This ten-file bot milestone is ready for commit as fix: preserve new tweets during paired cap cleanup, followed by one upstream push per repository after the series. Remaining after delivery: restart the bot and perform grouped live pair/status checks; unrelated README footer and October 7 files remain excluded.
