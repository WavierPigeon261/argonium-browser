import unittest

from check_upstream_version import is_newer_version


class UpstreamVersionTests(unittest.TestCase):
    def test_detects_newer_upstream_version(self):
        self.assertTrue(
            is_newer_version('156.0.8078.47', '159.0.8154.112'))

    def test_equal_versions_are_not_updates(self):
        self.assertFalse(
            is_newer_version('159.0.8154.112', '159.0.8154.112'))

    def test_older_upstream_version_is_not_an_update(self):
        self.assertFalse(
            is_newer_version('159.0.8154.112', '158.0.8127.107'))

    def test_rejects_malformed_version(self):
        with self.assertRaises(ValueError):
            is_newer_version('156.0.8078', '159.0.8154.112')


if __name__ == '__main__':
    unittest.main()
