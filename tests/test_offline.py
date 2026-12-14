"""The whole workflow must run with networking disabled."""

import socket

import pytest

from conftest import EXAMPLE
from discoverability_lab.cli import main


class NetworkUsed(Exception):
    pass


def _blocked(*args, **kwargs):
    raise NetworkUsed("network access attempted")


def test_workflow_runs_without_network(tmp_path, monkeypatch):
    monkeypatch.setattr(socket, "socket", _blocked)
    monkeypatch.setattr(socket, "create_connection", _blocked)
    monkeypatch.setattr(socket, "getaddrinfo", _blocked)
    with pytest.raises(NetworkUsed):
        socket.create_connection(("example.com", 80))

    exp = tmp_path / "exp"
    assert (
        main(
            [
                "init",
                str(exp),
                "--type",
                "product",
                "--name",
                "Widget",
                "--set",
                "product_category=note apps",
                "--set",
                "use_case=note taking",
                "--set",
                "audience=students",
            ]
        )
        == 0
    )
    assert (
        main(
            [
                "sheet",
                str(exp / "experiment.toml"),
                "--checkpoint",
                "baseline",
                "-o",
                str(exp / "baseline.csv"),
            ]
        )
        == 0
    )
    for name in ("baseline", "followup"):
        assert main(["validate", str(EXAMPLE / f"{name}.toml"), str(EXAMPLE / f"{name}.csv")]) == 0
        assert (
            main(
                [
                    "score",
                    str(EXAMPLE / f"{name}.toml"),
                    str(EXAMPLE / f"{name}.csv"),
                    "-o",
                    str(tmp_path / name),
                ]
            )
            == 0
        )
    assert (
        main(
            [
                "compare",
                str(tmp_path / "baseline.json"),
                str(tmp_path / "followup.json"),
                "-o",
                str(tmp_path / "comparison"),
            ]
        )
        == 0
    )
