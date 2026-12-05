import unittest

import config
from main import _classify_source, _decide_action


class FacebookAttributionTest(unittest.TestCase):
    def test_organic_tags_resolve_to_facebook(self):
        for source, medium in (
            ("facebook", "organic"),
            (" Facebook ", " Organic "),
            ("facebook&utm_medium=organic&utm_campaign=vp-facebook-bio", None),
            ("facebook?utm_medium=organic", None),
        ):
            with self.subTest(source=source, medium=medium):
                self.assertEqual(
                    _classify_source(source, medium, config.SIMPLE_SOURCE_MAPPINGS),
                    "Facebook",
                )

    def test_paid_tags_resolve_to_meta_ads(self):
        for source, medium in (
            ("meta", "paid"),
            ("facebook", "CPC"),
            ("facebook&utm_campaign=retargeting", "paid_social"),
            ("facebook?utm_medium=paid+social", None),
        ):
            with self.subTest(source=source, medium=medium):
                self.assertEqual(
                    _classify_source(source, medium, config.SIMPLE_SOURCE_MAPPINGS),
                    "Meta Ads",
                )

    def test_existing_funnel_policy_applies(self):
        target = _classify_source("facebook", "organic", config.SIMPLE_SOURCE_MAPPINGS)
        for current, action in (
            ("", "write"),
            ("Facebook", "skip_already_set"),
            ("Meta Ads", "conflict"),
            ("Instagram", "conflict"),
            ("Reactivation Email", "overwrite"),
        ):
            with self.subTest(current=current):
                self.assertEqual(_decide_action(current, target), action)
