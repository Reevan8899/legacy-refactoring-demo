import datetime
import os

PRICE_THRESHOLD = 1000
BIG_ORDER_THRESHOLD = 10_000
BONUS_RATE = 0.05
WHOLESALE_FACTOR = 0.95
DISCOUNT_RATE = 0.1
TAX_RATE = 0.2
LOG_FILE = "report.log"


def generate_report(items, sales_type):
    """Обработка данных и генерация отчёта.
    Функция делает всё сразу."""
    report_lines = []
    total = 0
    for item in items:
        if item['qty'] <= 0:
            continue
        price = item['price']
        if price > PRICE_THRESHOLD:
            price = price * (1 - DISCOUNT_RATE)
        if sales_type == 'retail':
            price = price * (1 + TAX_RATE)
        elif sales_type == 'wholesale':
            price = price * WHOLESALE_FACTOR
        line_total = price * item['qty']
        total += line_total
        report_lines.append(
            f"{item['name']}: {line_total:.2f}"
        )
    if total > BIG_ORDER_THRESHOLD:
        bonus = total * BONUS_RATE
        total -= bonus
        report_lines.append(f"Bonus: -{bonus:.2f}")
    # Побочный эффект: запись в файл
    with open(LOG_FILE, 'a') as f:
        f.write(
            f"{datetime.datetime.now()} "
            f"- Total: {total}\n"
        )
    # Побочный эффект: вывод в консоль
    print(f"Report generated. Total: {total}")
    print(f"Items processed: {len(report_lines)}")
    return {
        'lines': report_lines,
        'total': total,
        'count': len(report_lines),
        'date': str(datetime.datetime.now())
    }


def generate_report_v2(items, sales_type):
    """Вторая версия функции —
    почти идентична первой (дублирование)."""
    report_lines = []
    total = 0
    for item in items:
        if item['qty'] <= 0:
            continue
        price = item['price']
        if price > PRICE_THRESHOLD:
            price = price * (1 - DISCOUNT_RATE)
        if sales_type == 'retail':
            price = price * (1 + TAX_RATE)
        elif sales_type == 'wholesale':
            price = price * WHOLESALE_FACTOR
        line_total = price * item['qty']
        total += line_total
        report_lines.append(
            f"{item['name']}: {line_total:.2f}"
        )
    if total > BIG_ORDER_THRESHOLD:
        bonus = total * BONUS_RATE
        total -= bonus
        report_lines.append(f"Bonus: -{bonus:.2f}")
    with open(LOG_FILE, 'a') as f:
        f.write(
            f"{datetime.datetime.now()} "
            f"- Total: {total}\n"
        )
    print(f"Report generated. Total: {total}")
    print(f"Items processed: {len(report_lines)}")
    return {
        'lines': report_lines,
        'total': total,
        'count': len(report_lines),
        'date': str(datetime.datetime.now())
    }
