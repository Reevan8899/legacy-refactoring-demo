"""Расчёт стоимости и формирование отчёта о продажах."""

import datetime

PRICE_THRESHOLD = 1000
BIG_ORDER_THRESHOLD = 10_000
BONUS_RATE = 0.05
WHOLESALE_FACTOR = 0.95
DISCOUNT_RATE = 0.1
TAX_RATE = 0.2
LOG_FILE = "report.log"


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


def _calculate_line_total(price: float, quantity: int) -> float:
    """Сохранить полную точность до вывода строки."""
    return price * quantity


def _apply_big_order_bonus(total: float) -> tuple[float, str | None]:
    """Вернуть сумму после бонуса и дополнительную строку при его наличии."""
    if total > BIG_ORDER_THRESHOLD:
        bonus = total * BONUS_RATE
        return total - bonus, f"Bonus: -{bonus:.2f}"
    return total, None


def generate_report(items: list[dict], sales_type: str) -> dict:
    """Сформировать отчёт, записать итог и вывести сводку."""
    report_lines = []
    total = 0
    for item in items:
        if item["qty"] <= 0:
            continue
        price = _apply_item_discount(item["price"])
        price = _apply_sales_type_price(price, sales_type)
        line_total = _calculate_line_total(price, item["qty"])
        total += line_total
        report_lines.append(f"{item['name']}: {line_total:.2f}")
    total, bonus_line = _apply_big_order_bonus(total)
    if bonus_line:
        report_lines.append(bonus_line)
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"{datetime.datetime.now()} - Total: {total}\n")
    print(f"Report generated. Total: {total}")
    print(f"Items processed: {len(report_lines)}")
    return {
        "lines": report_lines,
        "total": total,
        "count": len(report_lines),
        "date": str(datetime.datetime.now()),
    }


def generate_report_v2(items: list[dict], sales_type: str) -> dict:
    """Сформировать отчёт, записать итог и вывести сводку."""
    report_lines = []
    total = 0
    for item in items:
        if item["qty"] <= 0:
            continue
        price = _apply_item_discount(item["price"])
        price = _apply_sales_type_price(price, sales_type)
        line_total = _calculate_line_total(price, item["qty"])
        total += line_total
        report_lines.append(f"{item['name']}: {line_total:.2f}")
    total, bonus_line = _apply_big_order_bonus(total)
    if bonus_line:
        report_lines.append(bonus_line)
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"{datetime.datetime.now()} - Total: {total}\n")
    print(f"Report generated. Total: {total}")
    print(f"Items processed: {len(report_lines)}")
    return {
        "lines": report_lines,
        "total": total,
        "count": len(report_lines),
        "date": str(datetime.datetime.now()),
    }
