"""Воспроизводимый набор эталонов. Обновлять только после проверки поведения."""

import argparse
import json
from pathlib import Path
import random
from unittest.mock import mock_open, patch

from app import report_generator as module
from app.report_generator import proc as generate_report

MASTER = Path(__file__).resolve().parents[1] / "tests" / "golden_master.json"
SEED = 17041
FIXED_TIME = "2026-01-02 10:11:12"


def build_cases():
    """Сохранить вход, весь результат и наблюдаемые эффекты для 50 заказов."""
    rng = random.Random(SEED)
    for index in range(50):
        sales_type = rng.choice(["retail", "wholesale", "other"])
        items = [
            {"name": f"Товар {index + 1}.{j + 1}",
             "price": rng.choice([999, 1000, 1001, rng.randint(1, 350000) / 100]),
             "qty": rng.randint(-2, 8)}
            for j in range(rng.randint(0, 7))
        ]
        with patch("builtins.open", mock_open()) as opened, \
             patch("builtins.print") as printer, \
             patch.object(module, "datetime") as clock:
            clock.datetime.now.return_value = FIXED_TIME
            result = generate_report(items, sales_type)
        yield {
            "id": index + 1, "items": items, "sales_type": sales_type,
            "report": result,
            "log": opened.return_value.write.call_args.args[0],
            "console": [c.args[0] for c in printer.call_args_list],
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=MASTER)
    parser.add_argument("--replace", action="store_true", help="Явно заменить эталон")
    args = parser.parse_args()
    cases = list(build_cases())
    with args.output.open("w" if args.replace else "x", encoding="utf-8", newline="\n") as file:
        json.dump(cases, file, indent=2, ensure_ascii=False)
        file.write("\n")


if __name__ == "__main__":
    main()
