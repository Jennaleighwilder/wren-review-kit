import unittest
from wren_review.seal import packet, verify_claim

class SemanticClaimTests(unittest.TestCase):
    def test_integrity_does_not_imply_semantics(self):
        p = packet("demo", {"value": 9})
        with self.assertRaises(ValueError):
            verify_claim(p, protocol="demo", anchor=p["seal"], validate_payload=lambda data: data["value"] == 8)
        self.assertEqual(verify_claim(p, protocol="demo", anchor=p["seal"], validate_payload=lambda data: data["value"] == 9), {"value": 9})
    def test_nonfinite_values_are_rejected(self):
        with self.assertRaises(ValueError):
            packet("demo", {"value": float("nan")})
