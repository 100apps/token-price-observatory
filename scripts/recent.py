"""Rank platform listings by catalog date, falling back to first observation."""
import datetime as dt
import gzip
import json

LIMIT = 6


def listing_key(row):
    return row['provider'] + '/' + row['model'].casefold()


def first_seen(root, previous):
    if 'first_seen' in previous:
        return previous['first_seen'].copy()
    dates = {}
    index = root / 'data/history/index.json'
    if index.exists():
        for name in sorted(json.loads(index.read_text())):
            path = index.parent / name
            with (gzip.open if name.endswith('.gz') else open)(path, 'rb') as stream:
                snapshot = json.load(stream)
            for row in snapshot['models']:
                dates.setdefault(listing_key(row), snapshot['collected_at'])
    return dates


def timestamp(value):
    if isinstance(value, (int, float)):
        return value
    try:
        date = dt.datetime.fromisoformat(value)
        return date.timestamp() if date.tzinfo else 0
    except (TypeError, ValueError):
        return 0


def select(rows, dates, now):
    # Preserve source order on ties. Official listings take precedence over
    # community supplements so an unverified listing cannot crowd one out.
    grouped = {}
    for row in rows:
        key = listing_key(row)
        dates.setdefault(key, row.get('observed_at') or now.isoformat())
        grouped.setdefault(row['provider'], {}).setdefault(key, []).append(row)
    result = []
    for models in grouped.values():
        def priority(key):
            row = models[key][0]
            listed = timestamp(row.get('listed_at'))
            if not 0 < listed <= now.timestamp():
                listed = timestamp(dates[key])
            fresh = any(not r.get('stale') for r in models[key])
            return (row['provenance'] == 'official', fresh, listed)
        for rank, key in enumerate(sorted(models, key=priority, reverse=True)[:LIMIT]):
            for row in models[key]:
                result.append({**row, 'recent_rank': rank})
    return result
