#!/usr/bin/env python3
"""Show saved chat-count correction using isolated SQLite and synthetic history."""
import argparse
import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot import Store, Tracker
from restart_recovery import RestartRecovery
from tweet_pairs import PISTOL_ID


async def preview(scenario: str, plain: bool) -> None:
    with tempfile.TemporaryDirectory() as directory:
        store = Store(Path(directory) / 'preview.sqlite3')
        try:
            now = datetime(2026, 10, 20, 16, tzinfo=timezone.utc)

            async def delete(mid: int) -> None:
                raise AssertionError('Recovery must never delete Discord messages')

            tracker = Tracker(store, 123, 50, 'America/Toronto', now=lambda: now, delete=delete)
            for mid in range(1, 5):
                await tracker.process(mid, PISTOL_ID, 'Pistol', now)
            tracker._reconcile_history([], 100)  # Previous filter left 4 sent / 0 retained.
            posts = [(mid, 'ordinary chat') for mid in range(1, 5)]
            if scenario == 'mixed':
                await tracker.process(5, PISTOL_ID, 'Pistol', now)
                await tracker.process(6, PISTOL_ID, 'Pistol', now)
                await tracker.removed([6])  # Deleted tweet still counts as sent.
                posts.append((5, 'https://x.com/example/status/123'))
            elif scenario == 'reset':
                await tracker.reset(PISTOL_ID)
            before = tracker.users[PISTOL_ID][1]
            now += timedelta(minutes=1)

            async def history(**kwargs):
                for mid, content in posts:
                    yield SimpleNamespace(id=mid, author=SimpleNamespace(id=PISTOL_ID, bot=False,
                        display_name='Pistol'), content=content, created_at=now,
                        channel=SimpleNamespace(id=123), guild=object(), webhook_id=None, reference=None)

            recovery = RestartRecovery(tracker)
            for _ in range(2):
                recovery.request()
                await recovery.refresh(SimpleNamespace(history=history), 999)
            sent = tracker.users[PISTOL_ID][1]
            retained = len(tracker.retained[PISTOL_ID])
            assert (sent, retained) == ((2, 1) if scenario == 'mixed' else (0, 0))
            print(f'{"" if plain else "🐦 "}Saved sent: {before} -> {sent}; retained: {retained}')
        finally:
            store.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenario', choices=('chat', 'mixed', 'reset'), default='chat')
    parser.add_argument('--plain', action='store_true', help='Use ASCII output without emojis.')
    args = parser.parse_args()
    asyncio.run(preview(args.scenario, args.plain))
