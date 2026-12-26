import unittest

from gasinsight.backtest import cutoff, evaluate, fit


class TestDevelopment(unittest.TestCase):
    def test_publication_cutoff(self):
        self.assertEqual([cutoff(y) for y in (2021, 2022, 2023)], [2019, 2020, 2021])

    def test_future_values_cannot_change_fit(self):
        values = {y: y - 2014 for y in range(2015, 2024)}
        model, count = fit({"A": values}, 2019)
        self.assertEqual(count, 3)
        self.assertEqual(model.slope, 1)
        values[2020] = 1e9
        self.assertEqual(fit({"A": values}, 2019), (model, count))

    def test_identical_evaluation_sample(self):
        rows = [(y, "domestic", "A", 1000000, y - 2014) for y in range(2015, 2024)]
        rows.append((2023, "domestic", "B", 10, 1))
        pooled = [r for r in evaluate(rows) if r["year"] == "pooled"]
        self.assertEqual([(r["n"], r["mae"]) for r in pooled], [(3, 2), (3, 0)])
