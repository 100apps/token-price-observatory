import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import recent


class RecentTest(unittest.TestCase):
    def test_platform_limit_dates_variants_and_quarantine(self):
        now = dt.datetime(2026, 12, 15, tzinfo=dt.timezone.utc)
        rows = [dict(provider=p, model=str(i), listed_at=i, provenance='official')
                for p in ('a','b') for i in range(1,9)]
        rows += [dict(rows[6], variant='batch'), dict(rows[0], model='old', stale=True, listed_at=10)]
        selected = recent.select(rows, {}, now)
        self.assertEqual([r['model'] for r in selected if r['provider']=='a'],list('8776543'))
        self.assertEqual([r['recent_rank'] for r in selected if r['provider']=='b'],list(range(6)))

    def test_first_seen_survives_rotation(self):
        now = dt.datetime(2026, 12, 15, tzinfo=dt.timezone.utc)
        rows = [dict(provider='p', model=str(i), provenance='official') for i in range(7)]
        dates = {}
        recent.select(rows[:6], dates, now)
        selected = recent.select(rows, dates, now+dt.timedelta(days=1))
        self.assertEqual(selected[0]['model'],'6')
        self.assertEqual(dates['p/0'],now.isoformat())
