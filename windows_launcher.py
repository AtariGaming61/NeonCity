"""Windows paketinin giriş noktası."""
import sys
import tempfile
import threading
from urllib.request import urlopen

import main


def smoke_test():
    with tempfile.TemporaryDirectory() as directory:
        server, url = main.create_server(main.PAGE, directory, token="smoke")
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for suffix in ("", "styles.css", "game.js", "update.js"):
                with urlopen(url + suffix, timeout=10) as response:
                    if response.status != 200 or not response.read():
                        raise RuntimeError(f"Asset failed: {suffix}")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    if "--smoke-test" in sys.argv[1:]:
        smoke_test()
    else:
        main.main()

