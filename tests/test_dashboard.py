import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import dashboard


class TestCommuterRailDashboard(unittest.TestCase):
    def test_generate_data_shape_and_weekday_pattern(self):
        df = dashboard.generate_data(seed=42)
        expected_days = 366 + 365  # 2024 kabisat + 2025
        self.assertEqual(len(df), len(dashboard.STASIUN) * expected_days)
        self.assertEqual(
            set(df.columns),
            {"stasiun", "tanggal", "penumpang", "tipe_hari"},
        )
        avg_work = df.loc[df["tipe_hari"] == dashboard.KERJA, "penumpang"].mean()
        avg_weekend = df.loc[df["tipe_hari"] == dashboard.AKHIR_PEKAN, "penumpang"].mean()
        self.assertGreater(avg_work, avg_weekend)

    def test_build_dashboard_and_summary(self):
        df = dashboard.generate_data(seed=42)
        layout, summary = dashboard.build_dashboard(df)
        self.assertIsNotNone(layout)
        self.assertEqual(summary["tersibuk"], "Manggarai")
        self.assertGreater(summary["t2"], summary["t1"])


if __name__ == "__main__":
    unittest.main()
