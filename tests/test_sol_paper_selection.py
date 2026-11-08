"""Guard selection-table denominators and imperfect nesting in the paper build."""
from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Sol_paper'))
from selection_evidence import selection_tables


class SelectionTableTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame(dict(reference_id=['a', 'b', 'c', 'd', 'e'], review_id=['1', '1', '2', '3', '4'],
            raw_present=[True]*5, verified_present=[True]*4+[False],
            raw_detected=[1, 1, 0, 1, 1], verified_detected=[1, 0, 1, 0, 0],
            direction=['improve', 'no_change', 'worsen', 'unclear', 'mixed'],
            reference_review=['supported', 'supported', 'supported', 'unclear', 'supported']))

    def test_retention_uses_intersection_not_net_stage_count(self):
        table, overlap = selection_tables(self.fixture())
        total = table[(table.population == 'original_reference') & (table.direction == 'all')].iloc[0]
        self.assertEqual(total.raw_detected, 3)
        self.assertEqual(total.retained_detected, 2)
        self.assertEqual(total.raw_and_retained_detected, 1)
        self.assertAlmostEqual(total.retention_among_raw_detected, 1/3)
        self.assertEqual(overlap.iloc[0].retained_only, 1)
        self.assertEqual(overlap.iloc[0].raw_only, 2)

    def test_missing_stage_and_unclear_reference_remain_distinct(self):
        table, _ = selection_tables(self.fixture())
        original = table[(table.population == 'original_reference') & (table.direction == 'all')].iloc[0]
        supported = table[(table.population == 'supported_subset_sensitivity') & (table.direction == 'all')].iloc[0]
        self.assertEqual(original.reference_forecasts, 4)
        self.assertEqual(supported.reference_forecasts, 3)
        self.assertEqual(table[(table.population == 'original_reference') & (table.direction == 'unclear')].iloc[0].reference_forecasts, 1)

    def test_duplicate_reference_ids_are_rejected(self):
        data = self.fixture()
        data.loc[1, 'reference_id'] = data.loc[0, 'reference_id']
        with self.assertRaises(ValueError):
            selection_tables(data)


if __name__ == '__main__':
    unittest.main()
