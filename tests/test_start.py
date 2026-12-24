"""Tests of `start.py`: it checks the frontend before it starts anything."""

import subprocess

import pytest

import start

BUN = "C:/bun/bun.exe"


def test_the_screens_can_start_when_bun_and_the_libraries_are_installed(tmp_path):
    (tmp_path / "node_modules").mkdir()
    assert start.describe_missing_part(BUN, tmp_path) is None


def test_a_computer_without_bun_is_told_where_to_get_it(tmp_path):
    message = start.describe_missing_part(None, tmp_path)
    assert "https://bun.sh" in message
    assert start.INSTALL_COMMAND in message


def test_missing_libraries_are_explained_with_the_command_to_type(tmp_path):
    message = start.describe_missing_part(BUN, tmp_path)
    assert start.INSTALL_COMMAND in message
    assert "Bun is not installed" not in message


def test_nothing_starts_when_the_screens_cannot(monkeypatch):
    def refuse_to_start(*_arguments, **_options):
        raise AssertionError("a program was started")

    monkeypatch.setattr("sys.argv", ["start.py"])
    monkeypatch.setattr(start.shutil, "which", lambda _name: None)
    monkeypatch.setattr(subprocess, "Popen", refuse_to_start)
    with pytest.raises(SystemExit) as stop:
        start.main()
    assert "Bun is not installed" in stop.value.code
