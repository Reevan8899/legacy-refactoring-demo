"""Наблюдаемое поведение исходного генератора отчётов."""

from copy import deepcopy
from unittest.mock import call, mock_open, patch

import pytest

from app import report_generator as module
from app.report_generator import generate_report

SAMPLE = [
    {"name": "Widget A", "price": 500, "qty": 2},
    {"name": "Widget B", "price": 1500, "qty": 1},
    {"name": "Widget C", "price": 100, "qty": 0},
    {"name": "Widget D", "price": 200, "qty": 3},
]
LOG_TIME = "2026-01-02 09:00:00.001000"
REPORT_TIME = "2026-01-02 09:00:00.002000"


@pytest.fixture(autouse=True)
def effects():
    """Перехватить файл, консоль и два последовательных чтения часов."""
    with patch("builtins.open", mock_open()) as opened, \
         patch("builtins.print") as printed, \
         patch.object(module, "datetime") as clock:
        clock.datetime.now.side_effect = [LOG_TIME, REPORT_TIME] * 2
        yield opened, printed


def test_retail():
    """Скидка до налога, исходный порядок строк и два знака после точки."""
    assert generate_report(SAMPLE, "retail") == {
        "lines": ["Widget A: 1200.00", "Widget B: 1620.00", "Widget D: 720.00"],
        "total": 3540.0, "count": 3, "date": REPORT_TIME,
    }


def test_wholesale():
    """Оптовый коэффициент действует и на уже уценённую позицию."""
    result = generate_report(SAMPLE, "wholesale")
    assert result["total"] == 2802.5
    assert result["lines"] == ["Widget A: 950.00", "Widget B: 1282.50", "Widget D: 570.00"]


def test_large_order():
    """Бонус попадает в count как отдельная строка, хотя товар один."""
    result = generate_report([{"name": "A", "price": 5000, "qty": 3}], "retail")
    assert result["total"] == 15390.0
    assert result["lines"] == ["A: 16200.00", "Bonus: -810.00"]
    assert result["count"] == 2


def test_append_log(effects):
    """Файл открывается на добавление, для журнала берётся первое время."""
    opened, _ = effects
    generate_report(SAMPLE, "retail")
    opened.assert_called_once()
    assert opened.call_args.args == ("report.log", "a")
    opened.return_value.write.assert_called_once_with(f"{LOG_TIME} - Total: 3540.0\n")


def test_print_summary(effects):
    """В консоль выводятся ровно два сообщения в заданном порядке."""
    _, printed = effects
    generate_report(SAMPLE, "retail")
    assert printed.call_args_list == [
        call("Report generated. Total: 3540.0"), call("Items processed: 3")
    ]


def test_empty(effects):
    """Пустой вход даёт целый ноль, в сообщении нет десятичной точки."""
    opened, printed = effects
    assert generate_report([], "retail") == {
        "lines": [], "total": 0, "count": 0, "date": REPORT_TIME,
    }
    printed.assert_any_call("Report generated. Total: 0")
    opened.return_value.write.assert_called_once_with(f"{LOG_TIME} - Total: 0\n")


@pytest.mark.parametrize("quantity", [0, -2])
def test_skip_quantity(quantity):
    """При неположительном количестве обращения к цене и имени нет."""
    result = generate_report([{"qty": quantity}], "retail")
    assert (result["total"], result["lines"], result["count"]) == (0, [], 0)


def test_unknown_sale():
    """Неизвестный тип сохраняет скидку за цену без налога и оптовой скидки."""
    assert generate_report(SAMPLE, "other")["total"] == 2950.0


def test_price_boundary():
    """Скидка 10 % действует строго выше 1000, даже если количество больше 1."""
    items = [{"name": "A", "price": 1000, "qty": 2},
             {"name": "B", "price": 1001, "qty": 1}]
    assert generate_report(items, "other")["lines"] == ["A: 2000.00", "B: 900.90"]


def test_bonus_boundary():
    """Ровно 10 000 не дают бонус, превышение на копейку уже даёт."""
    items = [{"name": "A", "price": 1000, "qty": 10}]
    assert generate_report(items, "other")["lines"] == ["A: 10000.00"]
    items.append({"name": "B", "price": 0.01, "qty": 1})
    result = generate_report(items, "other")
    assert result["lines"][-1] == "Bonus: -500.00"
    assert result["total"] == pytest.approx(9500.0095)


def test_rounding():
    """Округление применяется только в строке, итог хранит исходную точность."""
    result = generate_report([{"name": "Чай", "price": 1.234, "qty": 1}], "other")
    assert result["lines"] == ["Чай: 1.23"]
    assert result["total"] == 1.234


def test_input_unchanged():
    """Подсчёт не изменяет список и вложенные словари."""
    items = deepcopy(SAMPLE)
    generate_report(items, "retail")
    assert items == SAMPLE


def test_missing_price(effects):
    """Ошибочный словарь вызывает KeyError до записи и вывода."""
    opened, printed = effects
    with pytest.raises(KeyError, match="price"):
        generate_report([{"qty": 1}], "retail")
    opened.assert_not_called()
    printed.assert_not_called()


def test_log_error(effects):
    """Ошибка открытия журнала прерывает обработку до вывода в консоль."""
    opened, printed = effects
    opened.side_effect = PermissionError("denied")
    with pytest.raises(PermissionError, match="denied"):
        generate_report(SAMPLE, "retail")
    printed.assert_not_called()


def test_only_one_entry_point():
    """Проверить удаление дубликата и обоих старых имён."""
    assert callable(module.generate_report)
    for old_name in ("proc", "proc_v2", "generate_report_v2"):
        assert not hasattr(module, old_name)


def test_custom_writer(effects):
    """Пользовательская запись заменяет файл и сохраняет обычную печать."""
    opened, printed = effects
    totals = []
    generate_report(SAMPLE, "retail", log_writer=totals.append)
    assert totals == [3540.0]
    opened.assert_not_called()
    assert printed.call_count == 2


def test_custom_printer(effects):
    """Замена принтера не отключает запись журнала."""
    opened, printed = effects
    messages = []
    generate_report(SAMPLE, "wholesale", printer=messages.append)
    assert messages == ["Report generated. Total: 2802.5", "Items processed: 3"]
    printed.assert_not_called()
    opened.return_value.write.assert_called_once_with(f"{LOG_TIME} - Total: 2802.5\n")


def test_effect_order(effects):
    """Оба эффекта заменяемы, запись всегда предшествует двум сообщениям."""
    opened, printed = effects
    events = []
    result = generate_report([], "retail", log_writer=events.append, printer=events.append)
    assert events == [0, "Report generated. Total: 0", "Items processed: 0"]
    assert result["date"] == LOG_TIME  # При замене файла остаётся одно чтение времени.
    opened.assert_not_called()
    printed.assert_not_called()


def test_writer_failure(effects):
    """Ошибка переданного обработчика не маскируется, печать не начинается."""
    _, printed = effects

    def reject(total):
        assert total == 3540.0
        raise OSError("no space")

    with pytest.raises(OSError, match="no space"):
        generate_report(SAMPLE, "retail", log_writer=reject)
    printed.assert_not_called()
