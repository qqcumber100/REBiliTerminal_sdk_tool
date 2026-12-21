import math
import unittest

from rebili_sdk.native_menu import validate


class NativeWheelContractTest(unittest.TestCase):
    def test_valid_defaults_examples_and_edges(self):
        for obj in ({}, {"paging": "adaptive", "centerPreview": "page"},
                    {"paging": "fixedPolesCyclic", "centerPreview": "label", "innerRadiusFraction": .4,
                     "outerRadiusFraction": .95, "sectorGapDeg": 4},
                    {"innerRadiusFraction": .15, "outerRadiusFraction": .7, "sectorGapDeg": 0},
                    {"innerRadiusFraction": .65, "outerRadiusFraction": 1, "sectorGapDeg": 12}):
            with self.subTest(obj=obj):
                self.assertIsNone(validate(obj))

    def test_no_actions_and_no_coercion(self):
        for obj in (None, [], {"action": "system.back"}, {"paging": "Adaptive"}, {"paging": None},
                    {"centerPreview": False}, {"innerRadiusFraction": "0.4"}, {"innerRadiusFraction": .14999},
                    {"innerRadiusFraction": .650001}, {"outerRadiusFraction": .6999}, {"outerRadiusFraction": 1.01},
                    {"sectorGapDeg": True}, {"sectorGapDeg": -1}, {"sectorGapDeg": 13},
                    {"sectorGapDeg": math.nan}, {"sectorGapDeg": math.inf}, {"sectorGapDeg": 10**500}):
            with self.subTest(obj=obj):
                with self.assertRaises(ValueError):
                    validate(obj)
