# KT №2 – Модульное тестирование веб-приложений

Этот репозиторий содержит отчет и автоматизированные тесты (Selenium WebDriver + pytest) для демонстрационного веб-приложения.

## Состав
- Отчет: `/Users/arseniylebedev/tests-kt-2/report.md`
- Тесты: `/Users/arseniylebedev/tests-kt-2/tests/test_saucedemo.py`
- Зависимости: `/Users/arseniylebedev/tests-kt-2/requirements.txt`

## Требования
- Python 3.10+
- Установленный браузер Chrome или Firefox
- Драйверы: Selenium Manager попытается скачать автоматически при первом запуске

## Установка зависимостей
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск тестов
```bash
pytest -q
```

## Переменные окружения
- `BASE_URL` – адрес тестируемого приложения (по умолчанию `https://www.saucedemo.com/`)
- `BROWSER` – `chrome` или `firefox` (по умолчанию `chrome`)
- `HEADLESS` – `1` или `0` (по умолчанию `1`)
- `STANDARD_USER` – логин демо-пользователя (по умолчанию `standard_user`)
- `STANDARD_PASSWORD` – пароль демо-пользователя (по умолчанию `secret_sauce`)
