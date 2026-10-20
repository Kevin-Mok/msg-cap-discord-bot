"""Exercise tweet eligibility through the real Discord adapters and SQLite."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import tempfile
import sqlite3
from types import SimpleNamespace
import unittest

import bot
import tweet_pairs
from restart_recovery import RestartRecovery
from tweet_pairs import PISTOL_ID, SAUCY_ID

TWEET = 'https://x.com/nocontextmemes/status/2112284659266568471'


class TweetLinkTests(unittest.TestCase):
    def test_accepts_tweet_urls_with_surrounding_text_and_variants(self):
        for content in (TWEET, f'look <{TWEET}?s=20> 😭', f'look {TWEET}.', f'"{TWEET}"',
                        'https://twitter.com/some_user/status/123/photo/1',
                        'http://mobile.twitter.com/user/status/123',
                        'https://www.x.com/user/status/123',
                        'https://x.com/i/web/status/123'):
            with self.subTest(content=content):
                self.assertTrue(tweet_pairs.counts_message(PISTOL_ID, content))

    def test_rejects_chat_profiles_and_lookalike_links_only_for_pistol(self):
        for content in ('', '😭', '170 dmg and then they both died by trading',
                        'https://x.com/user', 'https://x.com/user/status/nope',
                        'https://x.com/user/status/123abc',
                        'https://x.com/user/status/123.example.com',
                        'https://x.com.evil.test/user/status/123',
                        'https://evil.test/https://x.com/user/status/123',
                        'https://notx.com/user/status/123',
                        'https://x.com/user/status/', 'x.com/user/status/123'):
            with self.subTest(content=content):
                self.assertFalse(tweet_pairs.counts_message(PISTOL_ID, content))
                self.assertTrue(tweet_pairs.counts_message(7, content))
                self.assertTrue(tweet_pairs.counts_message(SAUCY_ID, content))


class PistolTweetTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = bot.Store(Path(self.tmp.name) / 'test.sqlite3')
        self.addCleanup(self.store.close)
        self.now = datetime(2026, 10, 20, 16, tzinfo=timezone.utc)
        self.deleted = []

        async def delete(mid):
            self.deleted.append(mid)

        self.tracker = bot.Tracker(self.store, 123, 1, 'America/Toronto',
                                   now=lambda: self.now, choose=lambda ids: ids[0], delete=delete)

    def message(self, mid, uid, content):
        return SimpleNamespace(id=mid, channel=SimpleNamespace(id=123), guild=SimpleNamespace(id=456),
            author=SimpleNamespace(id=uid, display_name=str(uid), bot=uid == SAUCY_ID),
            webhook_id=None, content=content, created_at=self.now - timedelta(minutes=1), reference=None)

    async def test_live_chat_does_not_count_or_become_a_deletion_candidate(self):
        client = bot.create_client(bot.Settings('unused', 123, 1), self.store)
        await client._async_setup_hook()
        self.addAsyncCleanup(client.close)
        client.tracker = self.tracker
        client.channel = SimpleNamespace(id=123)
        for post in (self.message(1, PISTOL_ID, '170 dmg and then they both died by trading 😭'),
                     self.message(2, PISTOL_ID, TWEET),
                     self.message(3, PISTOL_ID, 'ordinary chat'),
                     self.message(4, PISTOL_ID, TWEET),
                     self.message(5, 7, 'ordinary chat'),
                     self.message(6, SAUCY_ID, 'formatted tweet')):
            await client.process_message(post)
        self.assertEqual(self.tracker.users[PISTOL_ID][1], 2)
        self.assertEqual(self.deleted, [2])
        self.assertEqual(self.tracker.users[7][1], 1)
        self.assertEqual(self.tracker.users[SAUCY_ID][1], 1)
        self.assertEqual(set(self.tracker.owners), {4, 5, 6})

    async def test_recovery_filters_chat_and_preserves_saved_sent_totals(self):
        self.tracker.cap = 50
        await self.tracker.process(1, PISTOL_ID, 'Pistol', self.now - timedelta(minutes=2))
        await self.tracker.process(99, PISTOL_ID, 'Pistol', self.now - timedelta(minutes=2))
        await self.tracker.removed([99])  # A deleted tweet still belongs in sent.

        async def history(**kwargs):
            for post in (self.message(1, PISTOL_ID, 'old chat'),
                         self.message(2, PISTOL_ID, TWEET),
                         self.message(3, PISTOL_ID, '😭'),
                         self.message(4, 7, 'ordinary chat')):
                yield post

        self.assertTrue(await RestartRecovery(self.tracker).refresh(SimpleNamespace(history=history), 999))
        self.assertEqual(self.tracker.users[PISTOL_ID][1], 2)
        self.assertEqual(set(self.tracker.owners), {2, 4})
        self.assertEqual(self.deleted, [])

    async def test_recovery_corrects_four_old_chats_even_when_already_unretained(self):
        self.tracker.cap = 50
        for mid in range(1, 5):
            await self.tracker.process(mid, PISTOL_ID, 'Pistol', self.now - timedelta(minutes=2))
        # The previous recovery filter cleared retention without refunding chat.
        self.tracker._reconcile_history([], 100)
        self.assertEqual(self.tracker.users[PISTOL_ID][1], 4)
        self.assertEqual(dict(self.tracker.owners), {})

        async def history(**kwargs):
            for mid in range(1, 5):
                yield self.message(mid, PISTOL_ID, 'ordinary chat')

        recovery = RestartRecovery(self.tracker)
        for _ in range(2):
            recovery.request()
            self.assertTrue(await recovery.refresh(SimpleNamespace(history=history), 999))
            self.assertEqual(self.tracker.users[PISTOL_ID][1], 0)
            self.assertEqual(dict(self.tracker.owners), {})
        reopened = bot.Store(Path(self.tmp.name) / 'test.sqlite3')
        try:
            self.assertEqual(reopened.connection.execute('SELECT sent FROM users WHERE id=?',
                                                        (PISTOL_ID,)).fetchone(), (0,))
            self.assertEqual(reopened.connection.execute('SELECT sum(active) FROM events').fetchone(), (0,))
        finally:
            reopened.close()
        self.assertEqual(self.deleted, [])

    async def test_recovery_does_not_refund_chat_already_excluded_by_reset(self):
        await self.tracker.process(1, PISTOL_ID, 'Pistol', self.now - timedelta(minutes=2))
        await self.tracker.reset(PISTOL_ID)
        self.now += timedelta(minutes=2)
        await self.tracker.process(2, PISTOL_ID, 'Pistol', self.now)

        async def history(**kwargs):
            yield self.message(1, PISTOL_ID, 'ordinary chat')
            yield self.message(2, PISTOL_ID, TWEET)

        self.assertTrue(await RestartRecovery(self.tracker).refresh(SimpleNamespace(history=history), 999))
        self.assertEqual(self.tracker.users[PISTOL_ID][1], 1)

    async def test_failed_refund_rolls_back_database_and_memory(self):
        await self.tracker.process(1, PISTOL_ID, 'Pistol', self.now - timedelta(minutes=2))
        self.store.connection.execute('''CREATE TRIGGER reject_refund BEFORE UPDATE OF sent ON users
            WHEN NEW.sent < OLD.sent BEGIN SELECT RAISE(ABORT, 'refund rejected'); END''')

        async def history(**kwargs):
            yield self.message(1, PISTOL_ID, 'ordinary chat')

        with self.assertRaisesRegex(sqlite3.IntegrityError, 'refund rejected'):
            await RestartRecovery(self.tracker).refresh(SimpleNamespace(history=history), 999)
        self.assertEqual(self.tracker.users[PISTOL_ID][1], 1)
        self.assertIn(1, self.tracker.owners)
        self.assertEqual(self.store.connection.execute('SELECT active, retained FROM events').fetchall(), [(1, 1)])


if __name__ == '__main__':
    unittest.main()
