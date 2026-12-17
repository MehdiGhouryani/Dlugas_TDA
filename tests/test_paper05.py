import json
import unittest
from scripts.audit_paper05 import RECEIPT, verify


class Paper05Test(unittest.TestCase):
    def test_receipt(self):
        verify(json.loads(RECEIPT.read_text()))

    def test_reject_changes(self):
        for path, value in [('final.full_reproduction', True), ('grid.pending', 0),
                            ('models.afib.ready', 10646), ('models.afib.positive.1.f1', .96)]:
            data = json.loads(RECEIPT.read_text())
            node = data
            *keys, last = path.split('.')
            for key in keys:
                node = node[key]
            node[last] = value
            with self.assertRaises(ValueError):
                verify(data)
