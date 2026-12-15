"""Проверка 50 независимо сохранённых примеров исходного поведения."""

import json
from pathlib import Path
from unittest.mock import call, mock_open, patch

import pytest

from app import report_generator as module
from app.report_generator import proc as generate_report

CASES = json.loads(Path(__file__).with_name("golden_master.json").read_text(encoding="utf-8"))
assert len(CASES) == len({row["id"] for row in CASES}) == 50


@pytest.mark.parametrize("case", CASES, ids=lambda c: f'case-{c["id"]:02}')
def test_golden_master(case):
    """Сравнить словарь, строку журнала и оба сообщения без допуска округления."""
    with patch("builtins.open", mock_open()) as opened, \
         patch("builtins.print") as printer, \
         patch.object(module, "datetime") as clock:
        clock.datetime.now.return_value = "2026-01-02 10:11:12"
        actual = generate_report(case["items"], case["sales_type"])
    assert actual == case["report"]
    opened.return_value.write.assert_called_once_with(case["log"])
    assert printer.call_args_list == [call(line) for line in case["console"]]
