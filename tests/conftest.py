import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest

# Aliased: pytest requires the pytest_configure hook parameter to be named
# exactly "config", which would otherwise shadow this import.
from jobfinder import config as jf_config


@pytest.fixture(scope="session")
def master_tex() -> str:
    """The real master resume, so the guards are tested against real markup
    rather than a toy sample."""
    return Path(jf_config.DEFAULT_MASTER_TEX).read_text(encoding="utf-8")


_LOOPBACK = {"127.0.0.1", "::1", "localhost", "", "0.0.0.0"}


def _is_loopback(address) -> bool:
    """Loopback and AF_UNIX are local IPC, not the network.

    asyncio builds a self-pipe with a 127.0.0.1 socketpair on Windows, and
    FastAPI's TestClient runs the ASGI app through a thread portal that needs
    it. Blocking those would make the web tests impossible to write while
    catching nothing real.
    """
    if not isinstance(address, tuple) or not address:
        return True  # AF_UNIX path or an unrecognised shape
    host = address[0]
    return isinstance(host, str) and host in _LOOPBACK


@pytest.fixture(autouse=True)
def no_network(monkeypatch, request):
    """Fail loudly on any outbound connection.

    Without this, a stub that silently fails to apply lets the suite hit the
    real internet: a mispatched board adapter once made a live request to
    boards-api.greenhouse.io and took 60 seconds to fail. "No network" should
    be enforced, not hoped for.

    Mark a test with @pytest.mark.network to opt out.
    """
    if request.node.get_closest_marker("network"):
        return

    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex
    real_create = socket.create_connection

    def guard(name, real, address_index):
        def wrapper(*args, **kwargs):
            address = args[address_index] if len(args) > address_index else None
            if _is_loopback(address):
                return real(*args, **kwargs)
            raise AssertionError(
                f"This test attempted a real network connection via {name} to "
                f"{address!r}. Stub the fetch layer, or mark the test with "
                f"@pytest.mark.network."
            )
        return wrapper

    monkeypatch.setattr(socket.socket, "connect",
                        guard("socket.connect", real_connect, 1))
    monkeypatch.setattr(socket.socket, "connect_ex",
                        guard("socket.connect_ex", real_connect_ex, 1))
    monkeypatch.setattr(socket, "create_connection",
                        guard("create_connection", real_create, 0))


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "network: test is allowed to make real network calls")
