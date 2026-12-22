import http.client
import json
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import time
import unittest

import fixture


class BridgeTests(unittest.TestCase):
    def test_authenticated_loopback_review_and_duplicate(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = pathlib.Path(temporary)
            root = fixture.make_repository(base)
            config = fixture.configuration(base)
            state = base / "state"
            (root / "bin/brain-sync.sh").write_text("#!/bin/bash\nexit 0\n")
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            token = "synthetic-token-that-is-long-but-not-a-secret"
            environment = dict(os.environ)
            environment.update(
                {
                    "BRAIN_BRIDGE_TOKEN": token,
                    "BRAIN_CONFIG": str(config),
                    "BRAIN_STATE": str(state),
                    "BRAIN_BRIDGE_PORT": str(port),
                }
            )
            process = subprocess.Popen(
                [sys.executable, str(root / "global/asistente/serve.py")],
                env=environment,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                for attempt in range(100):
                    try:
                        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
                        connection.request("POST", "/review/morning")
                        response = connection.getresponse()
                        response.read()
                        if response.status == 401:
                            break
                    except (ConnectionRefusedError, ConnectionResetError, http.client.HTTPException):
                        time.sleep(0.05)
                    finally:
                        connection.close()
                else:
                    self.fail("Bridge did not start")
                connection = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
                connection.request(
                    "POST", "/review/morning", headers={"Authorization": "Bearer " + token}
                )
                response = connection.getresponse()
                payload = response.read()
                self.assertEqual(response.status, 200, payload)
                self.assertEqual(json.loads(payload)["status"], "simulated_human_review_required")
                connection.close()
                connection = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
                connection.request(
                    "POST", "/review/morning", headers={"Authorization": "Bearer " + token}
                )
                response = connection.getresponse()
                response.read()
                self.assertEqual(response.status, 409)
                connection.close()
            finally:
                process.terminate()
                process.wait(timeout=10)


if __name__ == "__main__":
    unittest.main()
