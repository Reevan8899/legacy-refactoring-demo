"""Новый договор для export. Эти проверки добавлены до реализации пошлины."""

import pytest

from app.report_generator import generate_report


@pytest.mark.parametrize("price,qty,expected,lines", [
    (100, 1, 107.0, ["A: 107.00"]),
    (1000, 1, 1070.0, ["A: 1070.00"]),
    (1500, 2, 2889.0, ["A: 2889.00"]),
    (5000, 3, 13722.75, ["A: 14445.00", "Bonus: -722.25"]),
])
def test_export(price, qty, expected, lines):
    """Пошлина 7 % после скидки за цену, без НДС, перед бонусом за объём."""
    totals, messages = [], []
    result = generate_report(
        [{"name": "A", "price": price, "qty": qty}],
        "export",
        log_writer=totals.append,
        printer=messages.append,
    )
    assert result["total"] == pytest.approx(expected)
    assert result["lines"] == lines
    assert result["count"] == len(lines)
    assert totals == [result["total"]]
    assert messages[-1] == f"Items processed: {len(lines)}"
