"""Расчёт стоимости и формирование отчёта о продажах."""

import datetime
from collections.abc import Callable
from typing import Final

PRICE_THRESHOLD: Final = 1000
BIG_ORDER_THRESHOLD: Final = 10_000
BONUS_RATE: Final = 0.05
WHOLESALE_FACTOR: Final = 0.95
EXPORT_DUTY_RATE: Final = 0.07
DISCOUNT_RATE: Final = 0.1
TAX_RATE: Final = 0.2
LOG_FILE: Final = "report.log"


def _apply_item_discount(price: float) -> float:
    """Снизить цену единицы только при строгом превышении порога."""
    if price > PRICE_THRESHOLD:
        return price * (1 - DISCOUNT_RATE)
    return price


def _apply_sales_type_price(price: float, sales_type: str) -> float:
    """Учесть вид продажи, сохранив базовую цену для неизвестного вида."""
    if sales_type == "retail":
        return price * (1 + TAX_RATE)
    if sales_type == "wholesale":
        return price * WHOLESALE_FACTOR
    return price


def _apply_export_price(price: float) -> float:
    """Начислить экспортную пошлину 7 % при нулевом НДС."""
    return price * (1 + EXPORT_DUTY_RATE)


def _calculate_line_total(price: float, quantity: int) -> float:
    """Сохранить полную точность до вывода строки."""
    return price * quantity


def _apply_big_order_bonus(total: float) -> tuple[float, str | None]:
    """Вернуть сумму после бонуса и дополнительную строку при его наличии."""
    if total > BIG_ORDER_THRESHOLD:
        bonus = total * BONUS_RATE
        return total - bonus, f"Bonus: -{bonus:.2f}"
    return total, None


def _build_lines(items: list[dict], sales_type: str) -> tuple[list[str], float]:
    """Рассчитать строки и итог без чтения часов и внешних эффектов."""
    report_lines = []
    total = 0
    for item in items:
        if item["qty"] <= 0:
            continue
        price = _apply_item_discount(item["price"])
        if sales_type == "export":
            price = _apply_export_price(price)
        else:
            price = _apply_sales_type_price(price, sales_type)
        line_total = _calculate_line_total(price, item["qty"])
        total += line_total
        report_lines.append(f"{item['name']}: {line_total:.2f}")
    total, bonus_line = _apply_big_order_bonus(total)
    if bonus_line:
        report_lines.append(bonus_line)
    return report_lines, total


def _default_file_log_writer(total: float) -> None:
    """Добавить запись, не перезаписывая существующий журнал."""
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"{datetime.datetime.now()} - Total: {total}\n")


def _print_summary(total: float, count: int, printer: Callable[[str], None]) -> None:
    """Вывести две строки в прежнем порядке."""
    printer(f"Report generated. Total: {total}")
    printer(f"Items processed: {count}")


def generate_report(
    items: list[dict],
    sales_type: str,
    *,
    log_writer: Callable[[float], None] | None = None,
    printer: Callable[[str], None] | None = None,
) -> dict:
    """Сформировать отчёт. По умолчанию писать в report.log и в консоль."""
    report_lines, total = _build_lines(items, sales_type)
    writer = _default_file_log_writer if log_writer is None else log_writer
    writer(total)
    _print_summary(total, len(report_lines), print if printer is None else printer)
    return {
        "lines": report_lines,
        "total": total,
        "count": len(report_lines),
        "date": str(datetime.datetime.now()),
    }
