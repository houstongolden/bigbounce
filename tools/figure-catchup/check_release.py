"""Check the source actually served by the deployed static gallery, without credentials."""
import argparse
from html.parser import HTMLParser
import json
from urllib.request import Request, urlopen

SOURCES = {
    "supabase-primary": "supabase",
    "supabase-verified-mirror": "supabase",
    "convex-primary": "convex",
    "convex-after-mirror-error": "convex",
    "convex-after-mirror-drift": "convex",
    "snapshot-selected": "snapshot",
    "snapshot-after-legacy-error": "snapshot",
}


class ReleaseMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        name = values.get("name")
        if tag == "meta" and name in ("bigbounce:figure-index-source", "bigbounce:figure-index-read-mode"):
            if name in self.tags:
                raise ValueError("duplicate gallery source metadata")
            self.tags[name] = values.get("content")


def verify(html, expected):
    parser = ReleaseMetadata()
    parser.feed(html)
    source = parser.tags.get("bigbounce:figure-index-source")
    mode = parser.tags.get("bigbounce:figure-index-read-mode")
    if mode not in SOURCES or SOURCES[mode] != source:
        raise ValueError("incomplete or inconsistent gallery source metadata")
    if mode != expected:
        raise ValueError(f"expected {expected}, served {mode} ({source})")
    return {"source": source, "read_mode": mode}


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("expected", choices=SOURCES)
    options.add_argument("--url", default="https://bigbounce.hubify.app/explore/figures")
    args = options.parse_args()
    req = Request(args.url, headers={"Cache-Control": "no-cache"})
    with urlopen(req, timeout=20) as response:
        print(json.dumps(verify(response.read().decode(), args.expected)))
