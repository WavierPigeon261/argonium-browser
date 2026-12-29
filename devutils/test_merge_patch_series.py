import unittest

from merge_patch_series import merge_patch_series


class PatchSeriesMergeTests(unittest.TestCase):
    def test_keeps_upstream_order_and_appends_local_only_patches(self):
        merged = merge_patch_series(
            'upstream-a.patch\nupstream-b.patch\n',
            'upstream-a.patch\n'
            'ungoogled-chromium/windows/windows-argonium-branding.patch\n'
            'ungoogled-chromium/windows/windows-disable-private-verification-tokens.patch\n',
        )
        self.assertEqual(
            merged,
            'upstream-a.patch\nupstream-b.patch\n'
            'ungoogled-chromium/windows/windows-argonium-branding.patch\n'
            'ungoogled-chromium/windows/windows-disable-private-verification-tokens.patch\n',
        )

    def test_drops_entries_removed_from_upstream(self):
        merged = merge_patch_series(
            'upstream-a.patch\n',
            'upstream-a.patch\n'
            'ungoogled-chromium/windows/windows-fix-removed-upstream.patch\n'
            'ungoogled-chromium/windows/windows-argonium-branding.patch\n',
        )
        self.assertEqual(
            merged,
            'upstream-a.patch\n'
            'ungoogled-chromium/windows/windows-argonium-branding.patch\n',
        )

    def test_rejects_duplicate_patch_entries(self):
        with self.assertRaises(ValueError):
            merge_patch_series(
                'upstream-a.patch\n',
                'ungoogled-chromium/windows/windows-argonium.patch\n'
                'ungoogled-chromium/windows/windows-argonium.patch\n',
            )


if __name__ == '__main__':
    unittest.main()
