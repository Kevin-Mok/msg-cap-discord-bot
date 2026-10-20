# Pistol ordinary chat counted toward tweet quota

Filter Pistol's live and recovered messages by tweet URL, then verify accounting and document the Message Content requirement before activation.

## Symptom and impact

The screenshot shows ordinary Pistol chat without a tweet link. Both Discord adapters counted all messages, so chat consumed quota and could be selected for cap deletion.

## Lookup and evidence

Memory query `pistol tweet counting messages` returned unrelated gateway, reader retry and channel activation incidents; no applicable remedy. Live RED expected 2 tweet messages but counted 4 total messages. Recovery RED expected saved total plus one tweet (2), but counted 3. Stored events omit content, preventing reliable retroactive correction of sent totals.

## Investigation status

Shared predicate and adapter gates pass four focused tests. Full suite initially ran 213 tests with five errors because older SimpleNamespace fixtures omitted `content`; update fixtures to model real messages. Discovery also found Message Content disabled on both clients and in setup docs. Discord documents empty content without this intent; request it and update portal instructions. Two discovery reads referenced absent optional paths (.agents/AGENTS.md, .agent and tests/test_restart_recovery.py); actual recovery tests are tests/test_recovery.py. No files or runtime state were changed by those unsuccessful reads. Pyright is unavailable.

An initial documentation patch failed to match a partial README line and was reapplied against the full existing paragraph; no partial edit was applied. Discovery and patch failures affected only local execution, not Discord or persisted state.

## Resolution and verification

Resolved in code: a shared URL predicate filters live/history ingestion and both clients request Message Content. Two intent assertions failed before the flags were enabled; punctuation/quote cases failed before the URL boundary fix. Final full unittest discovery passed 213 tests (exit 0), compileall passed, and direct CLI previews returned no/yes/yes for Pistol chat/Pistol tweet/other-user chat. ASCII output and help also passed. No live restart or account setting change performed; activation is pending. Existing sent totals are preserved; reset/midnight establishes a clean tweet-only baseline. Recovery removes surviving non-tweet chat from retained candidates without deleting Discord messages.

## Follow-up

User follow-up: new chat is skipped but four previously counted chats still display as 4 sent / 0 retained. The initial fix deliberately preserved all saved sent totals and was incomplete for surviving chat that history can positively identify. Recovery discarded that evidence instead of marking the old active events uncounted. Memory lookup `sent retained history counters reclassify` returned no applicable correction; direct source tracing confirms retained-only removal preserves active events by design for real deletions. Add a targeted classification/refund path for known chat while preserving deleted tweets. Follow-up resolved in code: rejected IDs from complete history deactivate active Pistol events and refund sent in the same transaction. Exact four-chat and mixed deleted-tweet regressions observed RED, then all 7 focused and 216 full-suite tests passed. Repeat scan, SQLite reopen, reset and rollback checks pass; independent review found no correctness concern. Missing/deleted content is deliberately not guessed. Live activation remains pending restart.

Enable Message Content in the Developer Portal before restarting. Verify ordinary chat, tweet URLs, other users and restart recovery using docs/smoke-tests.md. Code-only checks do not prove live activation.

## Delivery privacy gate

Commit-session's required exact-candidate gate blocked delivery with 18 findings: existing home-directory paths and Git identity, and a recovery-filename heuristic that also catches public source modules. No credential/provider-token category appeared. Repository-local scanner/hook is absent; the canonical shared scanner was run with explicit repository scope. Preserve the 15 staged session files and unrelated unstaged work; no commit/push attempted. A user decision is needed before bypassing this explicit skill requirement or broadening work into scanner-policy repairs. Code remains verified by 216 tests; this is a delivery blocker, not a counting regression.

Delivery authorization: the user explicitly chose “Approve this scoped commit despite these findings.” Proceed with the reviewed session commit/push under this narrow exception; do not change scanner policy or hooks. Live activation remains separate.
