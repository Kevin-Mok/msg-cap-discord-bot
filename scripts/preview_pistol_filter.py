#!/usr/bin/env python3
"""Preview tweet eligibility without credentials, Discord access or saved-state changes."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tweet_pairs import PISTOL_ID, counts_message


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('content', help='Message text to check.')
    parser.add_argument('--user-id', type=int, default=PISTOL_ID, help='Author ID (default: Pistol).')
    parser.add_argument('--plain', action='store_true', help='Use ASCII output without emojis.')
    args = parser.parse_args()
    print(f'{"" if args.plain else "🐦 "}Counts toward quota: {"yes" if counts_message(args.user_id, args.content) else "no"}')
