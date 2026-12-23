import argparse
import logging
import sys

import uvicorn
from pydantic import ValidationError

from .core.config import Settings
from .core.security import Sessions
from .main import create_app


def local_server(settings: Settings) -> uvicorn.Server:
    return uvicorn.Server(uvicorn.Config(
        create_app(settings), host=settings.api_host, port=settings.api_port,
        proxy_headers=False, access_log=False, log_config=None, workers=1, ws="none",
        server_header=False, lifespan="on",
    ))


def main():
    parser = argparse.ArgumentParser(prog="python -m app")
    parser.add_argument("command", choices=("serve", "pair"))
    args = parser.parse_args()
    try:
        settings = Settings.from_env()
    except ValidationError:
        parser.error("Invalid local settings. Check loopback hosts, ports and data directory.")
    if args.command == "pair":
        if not sys.stdout.isatty():
            parser.error("Pairing requires an interactive terminal.")
        try:
            code = Sessions(settings.directory).issue()
        except OSError:
            parser.error("Cannot write the local pairing verifier.")
        print(code)
        return

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    # Disable transport logs that may include request data or exception details.
    logging.getLogger("uvicorn").disabled = True
    for name in ("uvicorn.access", "uvicorn.error", "uvicorn.asgi"):
        logging.getLogger(name).disabled = True
    try:
        local_server(settings).run()
    except (OSError, SystemExit):
        parser.error("Startup failed. Check port availability, data permissions and schema revision.")


if __name__ == "__main__":
    main()
