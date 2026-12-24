import tempfile
import threading
import unittest
from urllib.request import urlopen

import main


class GameServerTests(unittest.TestCase):
    def test_page_and_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            server, url = main.create_server(main.PAGE, directory, token="test")
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with urlopen(url, timeout=5) as response:
                    page = response.read().decode("utf-8")
                self.assertIn("window.NEON_BOOT_SAVE", page)
                self.assertIn('href="styles.css"', page)
                self.assertIn('src="game.js"', page)
                for filename, content_type in (
                    ("styles.css", "text/css"),
                    ("game.js", "text/javascript"),
                ):
                    with urlopen(url + filename, timeout=5) as response:
                        self.assertEqual(response.headers.get_content_type(), content_type)
                        self.assertTrue(response.read())
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
