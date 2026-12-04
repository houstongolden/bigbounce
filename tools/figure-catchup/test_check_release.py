import unittest
from check_release import verify


class ReleaseCheck(unittest.TestCase):
    source = '<meta name="bigbounce:figure-index-source" content="supabase">'
    mirror = '<meta name="bigbounce:figure-index-read-mode" content="supabase-verified-mirror">'

    def test_exact_mode(self):
        html = self.source + self.mirror
        self.assertEqual(verify(html, "supabase-verified-mirror")["source"], "supabase")
        with self.assertRaisesRegex(ValueError, "expected supabase-primary"):
            verify(html, "supabase-primary")

    def test_incomplete_conflicting_or_duplicate_metadata(self):
        for html in [self.source, self.source + self.mirror.replace("verified-mirror", "unknown"),
                     self.source.replace('content="supabase"', 'content="convex"') + self.mirror,
                     self.source + self.mirror + self.mirror]:
            with self.subTest(html=html), self.assertRaises(ValueError):
                verify(html, "supabase-verified-mirror")


if __name__ == "__main__":
    unittest.main()
