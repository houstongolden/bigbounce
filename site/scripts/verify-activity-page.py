"""Verify the real Activity page against the rehearsal gateway."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

site = Path(__file__).resolve().parents[1]
anon_jwt = os.environ["ACTIVITY_TEST_ANON_JWT"]
for mode, rest, key, expected in [
    ("supabase", sys.argv[1], anon_jwt, "Research activity"),
    ("supabase", sys.argv[1], "sb_publishable_local_fixture", "Research activity"),
    ("supabase", "http://127.0.0.1:1", anon_jwt, "The activity history is unavailable."),
    ("snapshot", sys.argv[1], anon_jwt, "Activity feed offline"),
]:
    with socket.socket() as socket_check:
        socket_check.bind(("127.0.0.1", 0))
        port = socket_check.getsockname()[1]
    with tempfile.TemporaryFile(dir=site) as log:
        env = dict(os.environ, DATA_SOURCE=mode, SUPABASE_REST_URL=rest,
                   NEXT_PUBLIC_SUPABASE_ANON_KEY=key,
                   NEXT_PUBLIC_CONVEX_URL="")
        server = subprocess.Popen(
            [site/"node_modules/.bin/next", "dev", "--webpack", "--hostname", "127.0.0.1",
             "--port", str(port)], cwd=site, env=env, stdout=log, stderr=subprocess.STDOUT,
             start_new_session=True,
        )
        try:
            for _ in range(60):
                try:
                    with urlopen(f"http://127.0.0.1:{port}/activity", timeout=15) as response:
                        html = response.read().decode()
                    break
                except OSError:
                    if server.poll() is not None:
                        raise RuntimeError("Next server exited")
                    time.sleep(.25)
            else:
                raise RuntimeError("Activity did not load")
            assert expected in html, (mode, expected)
            if rest == sys.argv[1] and mode == "supabase":
                assert "Version v1.2.4 released" in html and "No activity in the feed yet." not in html
            else:
                assert "Version v1.2.4 released" not in html
        except BaseException:
            log.seek(0)
            print(log.read().decode(errors="replace"))
            raise
        finally:
            os.killpg(server.pid, 15)
            server.wait(timeout=10)
print("Next.js rendered research activity, unavailable history, and explicit snapshot fallback.")

if os.environ.get("VERIFY_ACTIVITY_EXPORT") == "1":
    subprocess.run(
        ["heavy-run", site / "node_modules/.bin/next", "build", "--webpack"],
        cwd=site,
        env=dict(os.environ, DATA_SOURCE="supabase", SUPABASE_REST_URL=sys.argv[1],
                 NEXT_PUBLIC_SUPABASE_ANON_KEY=anon_jwt, NEXT_PUBLIC_CONVEX_URL=""),
        check=True,
    )
    exported = (site / "out/activity.html").read_text()
    assert "Research activity" in exported and "Activity feed offline" not in exported
    assert "Version v1.2.4 released" in exported
    assert exported.count('class="timeline-list-row"') == 300
    print("The production static export contains 300 SQL-backed Activity milestones.")
