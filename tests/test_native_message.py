import unittest

from rebili_sdk.native_message import validate


class NativeMessagePresentationTests(unittest.TestCase):
    def test_min_max_and_partial_stay_unmodified(self):
        for args in [(0, 4, 0, 1, 0, 0, 48), (24, 16, 12, 2, 28, 8, 64)]:
            r, i, g, c, dr, dg, h = args
            validate({"bubbleRadiusDp": r, "bubbleInsetDp": i, "rowGapDp": g, "toolColumns": c,
                      "ordinaryDialog": {"panelRadiusDp": dr, "rowGapDp": dg, "rowMinHeightDp": h}})
        partial = {"ordinaryDialog": {"rowGapDp": 0}}
        validate(partial)
        self.assertEqual({"ordinaryDialog": {"rowGapDp": 0}}, partial)

    def test_rejects_actions_data_extensions_wrong_types_and_wrapping(self):
        bad = [None, [], {}, {"ordinaryDialog": {}}, {"ordinaryDialog": None},
               {"ordinaryDialog": {"confirm": 1}}, {"action": "send"}, {"bind": "message.text"},
               {"bubbleInsetDp": 3}, {"bubbleRadiusDp": 25}, {"rowGapDp": -1}, {"rowGapDp": 2**32},
               {"toolColumns": True}, {"toolColumns": "2"}, {"toolColumns": 2.0}, {"toolColumns": 0},
               {"ordinaryDialog": {"rowGapDp": 9}}, {"ordinaryDialog": {"rowMinHeightDp": 47}},
               {"ordinaryDialog": {"panelRadiusDp": 29}}]
        for obj in bad:
            with self.subTest(obj=obj), self.assertRaises(ValueError):
                validate(obj)
