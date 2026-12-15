# Генератор отчётов о продажах

Модуль [report_generator.py](app/report_generator.py) формирует строки отчёта, вычисляет итог и выводит сводку. Расчёт позиций отделён от записи в файл и вывода в консоль.

## Запуск тестов

Проверено на Python 3.12.14. В Windows создайте окружение командами `py -3.12 -m venv .venv` и `.\.venv\Scripts\Activate.ps1`. В Linux выполните `python3.12 -m venv .venv` и `source .venv/bin/activate`. Затем из корня проекта запустите следующие команды.

```sh
python -m pip install -r requirements.txt
python -m pytest -v tests/test_report_generator_characterization.py
python -m pytest -q --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=90 tests
python -m pylint app
python -m scripts.measure_module
```

В итоговой версии 74 теста. Из них 20 проверяют отдельные сценарии, 50 сверяют отчёт с эталоном и 4 проверяют экспорт. [Workflow](.github/workflows/tests.yml) также сравнивает вновь сгенерированный JSON с эталоном из Git.

## Пример без записи на диск

```python
from app.report_generator import generate_report

totals, messages = [], []
report = generate_report(
    [{"name": "Чай", "price": 1500, "qty": 2}],
    "export",
    log_writer=totals.append,
    printer=messages.append,
)
assert report["lines"] == ["Чай: 2889.00"]
assert totals == [2889.0]
```

Без обработчиков функция добавляет строку в `report.log` и печатает два сообщения. Ошибка записи прерывает обработку до вывода сводки.

## Правила расчёта

1. Количество меньше единицы для целочисленного ввода пропускается. При цене единицы строго выше 1000 действует скидка 10 %.
2. Для `retail` начисляется налог 20 %, для `wholesale` действует коэффициент 0,95. В режиме `export` начисляется только пошлина 7 %. Прочие режимы не меняют цену после скидки.
3. Итог строго выше 10 000 уменьшается на 5 %. Отдельная строка бонуса входит в `count`. Округление до двух знаков применяется при выводе строк. Поле `total` сохраняет результат расчёта без промежуточного округления.

## Проверка истории

| Тег | Содержимое |
|---|---|
| `v0-legacy` | Две версии исходного кода без тестов |
| `v0-tested` | Исходный код и 69 успешных проверок |
| `v1-refactored` | Пять шагов рефакторинга до добавления экспорта |
| `v1-clean` | Итоговая версия с экспортом |

Вызовы `proc(data, typ)` и `proc_v2(data, typ)` нужно заменить на `generate_report(items, sales_type)`. Для позиционных аргументов порядок сохранён. Новые обработчики передаются только по имени.

## Воспроизведение Golden Master

[Эталон](tests/golden_master.json) получен на исходной функции с начальным значением генератора 17041 и фиксированным временем. При проверке тесты только читают этот файл. Для независимого сравнения можно создать новый файл.

```sh
python -m scripts.generate_golden_master --output replay.json
git diff --no-index -- tests/golden_master.json replay.json
```

Код 0 означает совпадение. Генератор отказывается перезаписывать существующий файл без явного параметра `--replace`. В эталоне представлены только исходные режимы продаж. Проверки экспорта находятся в [отдельном файле](tests/test_export.py).

[Описание изменений для ревью](PULL_REQUEST.md) · [Прогон до правок](docs/baseline.jpg) · [Итоговое покрытие](docs/coverage.jpg)
