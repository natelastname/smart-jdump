import json
import os
import stat
import subprocess
import sys

import pytest


def run_cli(*args, input=None):
    return subprocess.run(
        [sys.executable, "-m", "smart_jdump", *map(str, args)],
        input=input,
        capture_output=True,
        text=True,
    )


def test_stdin_supports_repeated_key_options():
    result = run_cli(
        "--stdin",
        "-r",
        "password",
        "--redact=token",
        "-m",
        "2",
        "--no-compact=message",
        "--no-compact",
        "description",
        input='{"password": "x", "token": "x", "message": "keep", "description": "keep"}',
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.endswith("\n")
    assert json.loads(result.stdout) == {
        "password": "<redacted>",
        "token": "<redacted>",
        "message": "keep",
        "description": "keep",
    }


def test_invalid_input_keeps_inplace_file_intact(tmp_path):
    path = tmp_path / "input.json"
    path.write_text("{invalid}", encoding="utf-8")

    result = run_cli(path, "--inplace")

    assert result.returncode == 1
    assert str(path) in result.stderr
    assert "Traceback" not in result.stderr
    assert path.read_text(encoding="utf-8") == "{invalid}"


@pytest.mark.skipif(os.name == "nt", reason="requires POSIX permissions and symlinks")
def test_inplace_keeps_file_mode_and_symlink(tmp_path):
    path = tmp_path / "input.json"
    link = tmp_path / "input-link.json"
    sidecar = tmp_path / "input.json.tmp"
    path.write_text('{"token": "x"}', encoding="utf-8")
    path.chmod(0o640)
    link.symlink_to(path.name)
    sidecar.write_text("existing data", encoding="utf-8")

    result = run_cli(link, "--inplace", "--redact", "token")

    assert result.returncode == 0, result.stderr
    assert result.stdout == ""
    assert link.is_symlink()
    assert stat.S_IMODE(path.stat().st_mode) == 0o640
    assert json.loads(path.read_bytes()) == {"token": "<redacted>"}
    assert sidecar.read_text(encoding="utf-8") == "existing data"
    assert not list(tmp_path.glob(".smart-jdump-*"))


@pytest.mark.parametrize(
    "args", [(), ("--stdin", "input.json"), ("--stdin", "--inplace")]
)
def test_invalid_source_combinations_are_usage_errors(args):
    assert run_cli(*args).returncode == 2
