# Локальная платформа исследования и автоматизации крипто-стратегий

Локальное приложение для исследования исторических данных, разработки стратегий, честного backtesting, walk-forward анализа, paper trading и безопасной подготовки к auto/live trading. Проект не обещает прибыль и не содержит «AI magic»: прибыльность — предмет исследования, а не гарантия.

## Принципы безопасности

- Режим по умолчанию — **paper trading**.
- Live trading отключён по умолчанию и требует явного feature-flag.
- Реальные API-ключи не хранятся в репозитории.
- Все входы проходят обязательный risk engine.
- В performance reporting учитываются комиссии, спред, slippage, задержка и partial fills.
- Исследование оценивается по drawdown, expectancy, Sortino/Sharpe/Calmar-like и устойчивости параметров, а не только по raw return.

## Архитектура

```text
app/
  api/            FastAPI API и встроенная legacy web-консоль
  backtest/       backtest engine, метрики, walk-forward, stability/sensitivity
  config/         Pydantic settings и safety validation
  core/           сборка сервиса paper/research
  data/           загрузка OHLCV, CSV import, очистка, ресемплинг, версии датасетов
  exchange/       simulated exchange и CCXT adapter boundary
  execution/      общий execution path для paper/backtest, live guard
  models/         типизированные доменные модели
  paper/          paper broker/job
  portfolio/      учёт cash/equity/positions/trades
  reports/        экспорт JSON/CSV/HTML
  risk/           обязательные risk checks и sizing
  storage/        локальное файловое хранилище JSONL/CSV
  strategies/     чистые strategy modules
  utils/          индикаторы, режимы рынка, logging
ui/
  streamlit_app.py Streamlit GUI с 11 вкладками
docs/              русская документация
storage/           локальные данные, отчёты, журналы
```

## Локальное хранение без БД

Данные сохраняются только в файлы:

- `storage/runs.jsonl` / `storage/runs.csv` — backtest/paper/research runs.
- `storage/signals.jsonl` / `storage/signals.csv` — сигналы и объяснения.
- `storage/trades.jsonl` / `storage/trades.csv` — сделки.
- `storage/events.jsonl` / `storage/events.csv` — execution/risk audit events.
- `storage/datasets/` — OHLCV datasets в Parquet, при недоступном parquet engine — CSV fallback.
- `storage/reports/` — HTML/CSV/JSON отчёты.

PostgreSQL, MySQL, Redis, SQLite и облачная инфраструктура не требуются.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,test]"
cp .env.example .env
```

## Запуск GUI

```bash
streamlit run ui/streamlit_app.py
# или
make gui
```

В GUI доступны вкладки:

1. Dashboard
2. Market Data
3. Strategies
4. Backtest
5. Optimization
6. Paper Trading
7. Live Trading
8. Risk Monitor
9. Reports
10. Settings
11. Logs

## Запуск API

```bash
uvicorn app.api.main:app --reload
# или
make api
```

Ключевые endpoint-ы:

- `GET /health`
- `GET /strategies`
- `POST /backtest/run`
- `GET /backtest/results`
- `POST /backtest/compare`
- `POST /research/split`
- `POST /research/walk-forward`
- `POST /research/sensitivity`
- `POST /research/stability`
- `POST /paper/start?steps=5`
- `GET /paper/status`
- `GET /reports/backtests/export?format=json|csv`

## Стратегии

В реестре доступны:

- `breakout` — trend following breakout.
- `mean_reversion` — откат от экстремума к среднему.
- `volatility_breakout` — импульсный пробой на расширении ATR.
- `regime_filter` — стратегия с фильтром рыночного режима.
- `ema_crossover` — legacy EMA crossover, оставлена для совместимости и сравнения.

Каждая стратегия генерирует объяснимый `StrategySignal` с reason, key_features, stop/take-profit где применимо.

## Типовой workflow

1. Импортируйте OHLCV CSV во вкладке **Market Data**.
2. Проверьте стратегию во вкладке **Strategies**.
3. Запустите **Backtest** и оцените equity/drawdown/trade quality.
4. Проведите **Optimization / walk-forward** через GUI-подсказки или API.
5. Запустите **Paper Trading** и анализируйте `storage/signals.*`, `storage/trades.*`, `storage/events.*`.
6. Экспортируйте отчёты во вкладке **Reports**.
7. Рассматривайте live trading только после длительного paper-run и отдельного pre-live checklist.

## Тестирование

```bash
pytest -q
```

## Ограничения

- Live execution намеренно защищён feature-flag и не является production-ready.
- Market impact/очередь в стакане моделируются упрощённо.
- Funding/open interest зависят от поддержки конкретной биржи и CCXT adapter.
- GUI оптимизации пока делает основной emphasis на API-backed workflow, а не на полноценный визуальный optimizer-конструктор.

## Roadmap v2

- Реальные exchange metadata checks: tick size, lot size, min notional.
- Расширенная модель funding/open interest и multi-symbol portfolio risk.
- Более глубокий UI для heatmaps, Monte Carlo и stress testing.
- Browser-based e2e smoke tests для GUI.
