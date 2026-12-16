<img align="left" src="pfp.jpeg" width="176" height="176" hspace="20" alt="Twitter Cap mascot: a navy robot face with a cyan visor and amber progress arc." />

# Discord Message Cap
<br clear="left" />

A small standalone Discord bot for channel moderators who want a shared daily message budget. It counts each person's messages, keeps a sticky scoreboard near the bottom of one channel per server, and randomly replaces messages after the daily cap. The project demonstrates persistent event accounting, native slash-command controls, bounded background work, and deterministic tests with a small Python runtime and one Discord connection.

## Tech Stack And Why Chosen

- **Python 3.11+**: standard-library configuration, timezones, SQLite, and asynchronous coordination keep the runtime small.
- **discord.py**: the only third-party runtime dependency; handles Discord events, API requests, reconnects, and rate limits.
- **SQLite**: durable counters, personal cap overrides, reset windows, and message IDs without a database service.
- **Bash wrappers**: project-local virtual environment and configure-once startup.
- **unittest**: automated checks without another test dependency.

Browse: [Setup](#setup) · [Slash commands](#discord-slash-commands) · [Smoke tests](docs/smoke-tests.md) · [Implementation plans](plans/)

## Server isolation

Invite the same bot to multiple servers. In **each server**, run `/cap_channel channel:#your-channel` as a member with **Manage Server** or **Administrator**. If the slash command is missing, select the bot’s actual mention and send `@Twitter Cap channel here` in the desired channel. This creates or changes only that server’s monitored channel.

Each server has separate daily counts, default caps, personal overrides, reset windows, and scoreboard messages—even when the same user is present in several servers. `/cap_default` changes only the invoking server. Channel setup rejects targets from another server. Changing channels rebuilds that server's daily scope from today's surviving messages in the new channel and leaves the old channel’s messages untouched.

## Daily behavior

The default cap is **50** in **America/Toronto**; moderators can set personal overrides with `/cap_user`. `/cap_clear` exempts the selected member from all caps until a moderator assigns a new personal cap. Each eligible member message (including other bot accounts) in the configured channel increases that user's daily sent count. Messages up to the effective cap are allowed. For accounts other than Pistol/SaucyBot (see paired cleanup below), each further message triggers one uniformly random deletion among that user's tracked messages from today, including the new message, as long as another tracked message remains. If the new message is the only tracked one, it stays. Other users and yesterday's messages are never deletion candidates.

The scoreboard shows only users with an explicit personal cap. Each row shows the number of tweets sent and retained, plus the cap (for example, `🐦 53 tweets sent · 📥 50 retained · 🎯 cap 50`). Users with only the channel default and users cleared from caps are omitted. Deletions reduce retained count, not sent count. Edits, this bot’s own messages, webhooks, direct messages, and other channels do not count. Other bot accounts can be selected in `/cap_user`, `/cap_status`, `/cap_reset`, and `/cap_clear` and follow the same cap rules.

Pistol (`142822767497052161`) counts only when the message contains an HTTP(S) X/Twitter tweet URL, such as `https://x.com/nocontextmemes/status/2112284659266568471`. Ordinary chat, emoji-only posts and profile links do not count or become cap-deletion candidates. Commentary around a tweet URL is allowed; a message containing several tweet links counts once. The same filter applies to restart history. History recovery also corrects previously counted ordinary chat in both sent and retained totals, even if an earlier recovery already reduced retained to zero. Correction is applied once without deleting Discord messages. Missing/deleted messages keep their sent count because their content is unavailable. Other accounts still count all eligible messages. Enable **Message Content Intent** in the Developer Portal before restarting this version.

Preview the exact filter offline with `.venv/bin/python scripts/preview_pistol_filter.py 'ordinary chat'`. Supply message text as the positional argument, `--user-id` to check another author (default Pistol), or `--plain` for ASCII output. It needs no credentials and changes no saved data. To preview saved-count correction, run `.venv/bin/python scripts/preview_pistol_recovery.py --scenario chat`; `--scenario mixed` preserves a surviving and a deleted tweet, `--scenario reset` checks reset protection, and `--plain` removes emojis. These recovery previews use temporary SQLite databases and assert their results after two scans.

Pistol and SaucyBot (`647368715742216193`) share one summary row showing **max(Pistol sent, SaucyBot sent)** and **max(Pistol retained, SaucyBot retained)**. Their stored counters and cap enforcement stay separate. The row uses SaucyBot's personal cap when set, otherwise Pistol's; either account needs a personal cap for the row to appear. Both accounts contribute to both maxima even when only one has a personal cap. Deleting posts can reduce retained but never sent. The two maxima are calculated independently and need not come from the same account. Resetting one account only resets its input, so reset both to zero the shared count; the row says **since reset** if either input has been reset. This is a maximum of existing message counts, not a deduplicated count of distinct tweet links.

Preview without credentials or changing saved state: `.venv/bin/python scripts/preview_summary.py --pistol 5 --saucy 3`. The script accepts `--pistol` and `--saucy` counts from 0 to 10000 and `--plain` for ASCII; it uses synthetic messages and a temporary database with SaucyBot's cap set to 50.

SaucyBot replies leave the original human post and its X/Twitter link in place. Caps remain per account. Pistol/SaucyBot cleanup protects the incoming message and a new Saucy reply's source. Among older eligible messages, unmatched posts take priority; otherwise a random older complete pair is selected and cleanup tries to remove both its exact reply/source members. These two accounts trigger cleanup only when retained messages exceed their cap, so Saucy's later reply fills the space created by an earlier paired deletion without deleting a second pair. Sent totals remain cumulative; `/cap_status` shows remaining retained capacity for these two accounts. Pairing uses same-channel Discord reply IDs and survives restarts/history recovery. Exempt and pre-reset counterparts stay untouched; other authors retain ordinary same-author cleanup. If only protected candidates remain (for example duplicate replies to one source), cleanup keeps them even above cap. A failed second deletion can leave half a pair, with retained counts reflecting only confirmed deletions.

Preview isolated cleanup without connecting to Discord: `.venv/bin/python scripts/preview_pair_cleanup.py --scenario unmatched` (also `paired` or `exempt`; `--plain` removes emojis). The default scenario sends a new original and its reply, asserts one old pair was deleted, and keeps both new messages. See [the current pair cleanup plan](plans/keep-new-tweet-pair.md) for verification and rollback.

The bot edits existing status messages at most once per second when counts or the jump change, and skips identical updates. After new tracked posts, it relocates the summary to the bottom on the next worker tick (about one second), replacing the old status batch; reactions alone edit it in place. Discord cannot permanently anchor a message there. Large scoreboards use multiple messages. At local midnight, tracking and the displayed day reset without deleting yesterday's human messages.

### Jump directly to the oldest unreacted tweet

After restarting the updated bot, run `/cap_source user:@SaucyBot` and `/cap_reader user:@YourWife` in the monitored channel as a moderator, selecting SaucyBot as the posting source and her Discord account as the reader. The bottom summary gains **Jump to unreacted**: tapping it opens today's oldest surviving post **from the selected source** she has not reacted to, directly in Discord. The button uses the selected reader for everyone who clicks it. Human posts are skipped when SaucyBot is selected. Both settings persist per server; the button is hidden until both are set. Run `/cap_reader` or `/cap_source` without a member to remove the button.

Any reaction by that reader, including a super reaction, marks the post seen for this feature. Other people's reactions do not. Removing the reader's last reaction makes the post eligible again. The search includes only the selected source's posts (human or bot), skips the reader's own posts, this bot, webhooks, system messages and setup/sync requests, and uses the configured timezone (America/Toronto by default). It reads Discord history independently of quota resets and messages observed while online; Message Content intent is required for Pistol's tweet-only quota filter.

The link updates from an in-memory cache and live events, normally on the next one-second worker tick when Discord is responsive. Confirmed reactions survive successful refreshes. Reader additions update cached posts directly without reaction-membership requests; removing a reaction or clearing one emoji rechecks only that post so other normal or super reactions still count. Deletions and new source posts update the cached order. Counts publish independently of reader scans, and servers have separate background tasks.

A versioned, ID-only reader cache lives in the existing private SQLite database and is scoped to channel, local day, reader and source. Cached membership is provisional after a restart or fresh Gateway session: the jump stays temporarily unavailable while current history/reactions are reconciled, and does not falsely claim caught up. Background reconciliation starts every minute to recover missed events; Discord pacing can extend completion. Completed reaction checks survive timeouts so retries advance. Each attempt keeps its two-minute budget, and discord.py honors Discord's rate-limit waits. Cold scans and reconciliation still require API requests; caching cannot eliminate those waits. Generation and per-message versions protect results against events arriving during a scan. A displayed link can still briefly race a reaction or deletion.

On startup, saved counts are available while history recovery runs separately; a complete snapshot then adds surviving offline posts and repairs retained counts. Live sends, deletions and moderator resets keep progressing during that read. Reader/source selection and the cache survive quota resets; selection, channel and midnight changes rebuild the eligible scope. Warnings include exception type, HTTP status when available, and completed-check count. A single request repeatedly exceeding its budget remains a limitation.

## Setup

Requirements: Python 3.11+ with venv support, internet access for dependency installation, and permission to invite a bot to the server. The supplied scripts require Bash. No sudo is required by these scripts.

Clone the project and enter its directory:

```bash
git clone https://github.com/Kevin-Mok/msg-cap-discord-bot.git
cd msg-cap-discord-bot
```

1. Open the [Discord Developer Portal](https://discord.com/developers/applications), create an application, and open its **Bot** page. Obtain its bot token; treat it like a password.
2. Enable **Message Content Intent** under **Bot → Privileged Gateway Intents** so Pistol's tweet links can be distinguished from chat. Leave **Server Members** and **Presence** off. Both live counting and history filtering need message bodies; see the [discord.py intents documentation](https://discordpy.readthedocs.io/en/stable/intents.html).
3. In **OAuth2 → URL Generator**, select the **bot** and **applications.commands** scopes and permissions **View Channel**, **Send Messages**, **Read Message History**, and **Manage Messages**. Use the resulting URL to invite it to your server. Ensure channel overrides allow those permissions; Administrator is unnecessary. Discord documents message deletion permissions in its [Message API](https://github.com/discord/discord-api-docs/blob/main/developers/resources/message.mdx).
4. Enable Discord's **User Settings → Advanced → Developer Mode**, then right-click the target text channel and choose **Copy Channel ID**.
5. From this project directory, run:

```bash
./scripts/setup.sh
```

Setup creates `.venv`, installs `requirements.txt`, and asks for the token with hidden input, channel ID, cap, and timezone. Press Enter to accept the cap/timezone defaults. It stores `config.json` with owner-only permissions and uses `data.sqlite3` for message state. Both are ignored by Git. The initial channel is a legacy/bootstrap setting; configure additional servers inside Discord. Keep this directory on a private local filesystem and do not share the config file.

Invite the bot using your saved token (this prints a URL and exits without tracking messages):

```bash
./scripts/run.sh --invite
```

Open the printed link, choose the server containing your configured channel, and authorize the requested permissions. The link includes the bot and application-command scopes. If startup cannot access the channel, the bot stays online and prompts for a replacement channel ID. Press Enter to skip the terminal prompt and configure it in Discord as described below. The replacement is checked and saved without re-entering your token. Optional PyNaCl/davey voice warnings do not prevent this text bot from working.

Subsequent starts need no token entry:

```bash
./scripts/run.sh
```

Stop with Ctrl+C. Keep one process running for this bot token; that process handles all configured servers. Both wrappers forward options to the Python CLI. Setup adds `--setup` automatically; for example, `./scripts/setup.sh --cap 3` selects a test-cap prompt default. Run supports options such as `./scripts/run.sh --check`.

### Run as a systemd user service

`scripts/twitter-cap-bot.service` runs `bot.py` with the project virtual environment, restarts it if it exits, and starts it at boot. It assumes the project is at `~/coding/twitter-cap-bot`; edit `WorkingDirectory` and `ExecStart` in the installed copy if your checkout differs. Stop any manually started bot first so only one process uses the token.

```bash
mkdir -p ~/.config/systemd/user
cp scripts/twitter-cap-bot.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now twitter-cap-bot.service
loginctl enable-linger "$USER"
```

Check status or follow logs with `systemctl --user status twitter-cap-bot.service` and `journalctl --user -u twitter-cap-bot.service -f`. Restart after code updates with `systemctl --user restart twitter-cap-bot.service`; stop it with `systemctl --user disable --now twitter-cap-bot.service`.

## Set or repair a server’s channel

Run `/cap_channel channel:#your-channel` in that server. You can change a working channel or repair an unavailable one without restarting. If slash commands are missing, select the actual bot mention and send:

```text
@Twitter Cap channel here
```

`@Twitter Cap channel #your-channel` (a real channel mention) or a numeric channel ID also works. Requires **Manage Server** or **Administrator**. The target must be in the same server. The bot checks View Channel, Send Messages, Read Message History, and Manage Messages before saving. It starts counting and registers all nine slash commands automatically; then try `/cap_help`. Setup messages do not consume allowance.

If the initial channel is inaccessible and no server is configured, an interactive terminal offers a replacement ID; press Enter to configure in Discord. The bot stays online. Other servers continue working if one server’s channel is unavailable.

## Register slash commands inside Discord

After updating, restart once with Ctrl+C and `./scripts/run.sh`. In the configured channel, select the bot’s real mention and send:

```text
@Twitter Cap slash sync
```

You need **Manage Server** or **Administrator**. The bot replies publicly with the registered command names; then run `/cap_help`. `@Twitter Cap sync` also works. Sync requests do not consume your message allowance, are limited to once per 30 seconds, and do not require Message Content intent. A plain mention still counts as a normal message for other accounts; Pistol also needs a tweet link. Startup also registers commands automatically.

If registration fails, the reply includes a re-authorization link with `applications.commands`. Authorize it and retry. If registration succeeds but commands remain hidden, reopen the command picker and check **Use Application Commands** and server integration permissions.

## Discord slash commands

Use cap/status/reset commands in **this server’s configured text channel**. `/cap_channel` is also available elsewhere in the same server. Select members from Discord's native picker; do not type a user ID. All replies are private to the requester, and the public scoreboard updates through its normal one-second edit throttle and relocates after new tracked posts.

| Command | Who can use it | Effect |
| --- | --- | --- |
| `/cap_channel channel:#channel` | Manage Server / Administrator | Set or change this server’s monitored channel; can run elsewhere in the same server. |
| `/cap_status` | Everyone | Show your effective cap, sent/retained counts, remaining allowance, accounting window, channel, timezone, and next reset. |
| `/cap_status user:@Alice` | Everyone | Inspect another member’s status privately, including bots. |
| `/cap_help` | Everyone | Show command examples and explain random replacement and reset. |
| `/cap_source user:@SaucyBot` | Moderators | Select the only posting account eligible for unreacted jumps (human or bot); omit the member to disable. |
| `/cap_reader user:@Alice` | Moderators | Set the reader whose reactions determine the summary's direct jump button; omit the member to remove it. |
| `/cap_user user:@Alice limit:25` | Moderators | Save a personal cap; report the previous and new effective limits. |
| `/cap_default limit:50` | Moderators | Change and save the channel default immediately; personal overrides remain. |
| `/cap_clear user:@Alice` | Moderators | Remove Alice's personal cap and exempt her from all caps until `/cap_user` assigns one. |
| `/cap_reset user:@Alice` | Moderators | Ask for confirmation to start Alice's accounting again. |
| `/cap_reset` | Moderators | Ask for confirmation to start accounting again for everyone in the monitored channel. |

Moderators need **Manage Messages in this channel** or **Administrator**. Runtime checks enforce this even if server command settings allow broader command visibility. Other channels receive a private response directing the requester to the configured channel; DMs are unsupported. Caps must be positive integers. Other bot accounts can be selected; this bot itself is excluded to protect its scoreboard and replies.

A personal cap takes priority over the channel default and survives midnight/restarts until cleared. `/cap_clear` exempts the member from cap enforcement and persists across restarts. Changing a cap preserves counts and never immediately deletes messages. A remaining allowance of zero means each additional message triggers one random replacement when another tracked message exists; the sole tracked message stays. It does not block sending. Lowering a cap does not bulk-delete earlier messages.

Reset confirmations explain their exact scope and offer **Reset counters** and **Cancel** for 30 seconds. Only the requester can confirm, permissions are checked again, and expired or already-used confirmations cannot execute. A reset leaves existing Discord messages in place and excludes them from subsequent random deletions. The new window displays **since reset**, survives restart, and returns to normal daily accounting at local midnight. Reset never changes caps or personal overrides.

Each joined server receives `/cap_channel`; configured servers also receive the cap/status/reset commands. Commands register at startup, server join, and channel setup, or through manual sync. After upgrading, stop the old process and run `./scripts/run.sh` again. If commands are missing, check the startup log for registration errors, confirm the bot was invited with **applications.commands**, and check server/channel **Use Application Commands** permission and application integration settings. Reconnects do not repeatedly sync commands. Message Content Intent is required for Pistol's tweet-only counting; enable it in the Developer Portal before restarting.

## Configuration and checks

Run these commands from the project directory:

```bash
.venv/bin/python bot.py --setup
.venv/bin/python bot.py --check
.venv/bin/python bot.py --help
.venv/bin/python -m unittest discover -s tests -v
```

For a reproducible offline request-count comparison, run `.venv/bin/python scripts/benchmark_updates.py`. It uses synthetic posts and reactions, requires no token, and never calls Discord. `--baseline REV` chooses a Git revision (default `HEAD`); `--request-wait-ms N` sets the simulated membership-request delay (default 4 ms, from 0 through 100). It verifies the expected target and reports history/fetch/membership calls and elapsed times for cold, warm and reader-add updates. Timing is simulated evidence, not live Discord latency.

- `--setup` creates or edits configuration; blank input keeps existing values. It preserves message data.
- `--cap N` selects the cap prompt default during setup (press Enter to accept); for example `.venv/bin/python bot.py --setup --cap 3` prepares a short live smoke test.
- `--config PATH` selects another config file; `data.sqlite3` and `guild_data/` live beside it. Use a separate directory for isolated setup checks.
- `--check` validates the global and saved per-server configurations/databases and reports initial defaults plus the number of saved servers without logging in or printing the token. It does not verify Discord permissions or token validity.
- `--invite` authenticates using the saved token and prints this bot’s server invite URL. It does not connect the Gateway, start moderation, or open the quota database.
- `--help` lists supported CLI options.

CLI setup changes require a restart and supply login/initial defaults. Existing servers keep their own settings: use `/cap_channel` and `/cap_default` in Discord to change them. A server channel change resets only its current daily quota scope. Lowering the cap does not bulk-delete existing messages; each further over-cap send still triggers one deletion. A channel change leaves the old status batch for manual cleanup in the old channel. Follow [the live smoke checklist](docs/smoke-tests.md), then restore the default with `/cap_default limit:50` and assign test members' intended cap with `/cap_user` after using `/cap_clear`. CLI setup remains available while the bot is stopped.

## Reliability and limits

Each server stores owner-only `config.json` and `data.sqlite3` under `guild_data/<guild-id>/`, ignored by Git. These configs contain credentials; keep the whole directory private. SQLite preserves observed sent counts, retained message IDs, status IDs, personal overrides, and reset windows across restarts. On first upgrade, the legacy database is copied only to the verified server owning the original channel; existing per-server databases are never overwritten. The original database is retained as a backup. Back up the global config and entire guild_data directory while stopped. Existing version-1 databases migrate automatically without resetting counts or status IDs; keep a stopped-process backup before upgrading. Do not replace the database to enable commands. Message bodies are not stored. Already-deleted candidates are removed and selection retries. Transient transport failures are logged and the counter retries on a later refresh; local database failures stop tracking rather than silently losing accounting. Permission/API failures are logged and failed deletions are not reported as successful; fix channel permissions before relying on cap enforcement.

Restarts preserve saved sent counts and reconcile today's surviving messages from Discord history. Previously recorded IDs are not counted twice; surviving messages sent offline are added, and deleted messages are removed from retained counts without refunding sent totals. Recovery respects the configured timezone and moderator reset windows, and never deletes old posts to enforce a cap retroactively. A complete snapshot is applied atomically; a failed or ten-second timed-out fetch leaves saved counts intact and retries after 30 seconds. Accounting can briefly queue during recovery.

Messages both posted and deleted while the bot was offline cannot be recovered from Discord history. Offline/manual deletions can temporarily make retained counts stale until reconciliation or candidate checks. Discord API actions and SQLite writes cannot form one atomic transaction. Keep the saved databases: history alone cannot reconstruct deleted posts' sent counts. This is an MVP for one process and one channel per server, not a strict moderation guarantee during outages.

Automated checks exercise offline behavior. A real token and test channel are needed to validate invitation, permissions, deletion, and sticky display. See [the slash-command plan](plans/discord-cap-slash-commands.md) for current verification and [the original implementation plan](plans/discord-message-cap-mvp.md) for baseline acceptance and [the accepted slash-command prompt](prompts/discord-cap-slash-commands.md) for the command implementation contract. Offline checks do not verify live slash-command registration or Discord interaction behavior.

For ideas to improve posting, reading, reacting, and revisiting tweets together, use the [tweet-sharing quick-wins prompt](prompts/tweet-sharing-quick-wins.md) in a fresh Astra Ultra chat with this repository open. It requests read-only recommendations and three bounded implementation prompts.
