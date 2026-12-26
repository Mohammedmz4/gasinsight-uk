import unittest
from unittest.mock import Mock, patch

from gasinsight.analytics import track, validate


class AnalyticsTests(unittest.TestCase):
    @patch("gasinsight.analytics.TABLES", {"sample": ("code", 2)})
    def test_gate(self):
        first = dict(code="A", value=1)
        validate({"sample": [first, dict(code="B", value=None)]})
        for bad in [first, dict(code=None), dict(code="B", value=float("nan"))]:
            with self.assertRaises(ValueError):
                validate({"sample": [first, bad]})

    def test_tracking(self):
        client = Mock()
        metric = dict(sector="domestic", method="ols", fold="pooled", n=3, mae=2,
                      rmse=3, weighted_mae=1, weighted_rmse=2)
        track(client, {"model_metrics": [metric], "change_review": [{"flagged": True}]},
              "abc", "1.7.1")
        self.assertEqual(client.log_params.call_args.args[0]["git_commit"], "abc")
        self.assertEqual(client.log_metrics.call_args.args[0]["domestic.ols.pooled.mae"], 2)
        client.log_metric.assert_called_once_with("review_flags", 1)
