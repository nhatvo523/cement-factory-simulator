"""Run the existing Explorer handler on the container's HTTP interface."""

import signal
from http.server import ThreadingHTTPServer

from factory_sim.server import ExplorerHandler


def stop_server(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop_server)
    with ThreadingHTTPServer(("0.0.0.0", 8000), ExplorerHandler) as server:
        print(f"Explorer listening on port {server.server_port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
