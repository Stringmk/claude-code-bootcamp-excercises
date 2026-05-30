#!/usr/bin/env python3
"""Tests for greet.py."""

from __future__ import annotations

import pytest

from greet import main


def test_hello_prints_greeting(capsys):
    assert main(["hello", "World"]) == 0
    assert capsys.readouterr().out == "Hello, World!\n"


def test_hello_upper(capsys):
    assert main(["hello", "World", "--upper"]) == 0
    assert capsys.readouterr().out == "HELLO, WORLD!\n"


def test_missing_command_exits_2(capsys):
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2
    assert "required" in capsys.readouterr().err.lower()


def test_hello_missing_name_exits_2():
    with pytest.raises(SystemExit) as exc:
        main(["hello"])
    assert exc.value.code == 2
