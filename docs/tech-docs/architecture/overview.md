# 2.1. Общая схема

**Зачем это читать:** это карта всей системы — все остальные главы раскрывают узлы этой диаграммы.

**Что вы узнаете:** где что исполняется, что хранится, почему выбраны глобальные снапшоты.

## Диаграмма пайплайна

```mermaid
flowchart LR
  A["definition_python<br/>(DSL, fixtures/*.yaml, БД)"] --> B["visualization/python_to_low.py"]
  B --> C["definition (JSON)<br/>initial_state + steps -> commands<br/>кеш в БД"]
  D["input_data (форма)<br/>settings (speed, colors)"] --> E["visualization/base_interpreter.py"]
  C --> E
  E --> F["commands: [{component, params, structure?}]<br/>snapshots: [{commandIndex, windows, structures}]"]
  F --> G["routes/algo_bp.py<br/>POST /algo/api/visualize"]
  G --> H["static/js/player.js<br/>(по командам, timing)"]
  H --> I["static/js/scene_renderer.js<br/>(окна, вкладки, pan/zoom)"]
  I --> J["RENDERER_BY_TYPE<br/>array / graph(+tree) / table"]
  J --> K["DOM"]
```

## Что где исполняется

| Этап | Где | Когда считается |
|---|---|---|
| Компиляция DSL → definition | сервер (`python_to_low.py`) | один раз, кеш в БД (поле `definition`) |
| Исполнение definition → commands + snapshots | сервер (`base_interpreter.py`) | каждый запуск |
| Отдача JSON | сервер (`routes/algo_bp.py`) | каждый запуск |
| Проигрывание, рендеринг | браузер (`player.js`, `scene_renderer.js`, рендереры) | каждый запуск, по требованию |

## Почему так

- **Offline-снапшоты для seek.** Снапшоты считаются заранее на сервере, поэтому фронтенд может мгновенно прыгнуть на любой шаг (`stepSlider` → ближайший снапшот → `applySnapshot` + добор команд без анимации).
- **Глобальные снапшоты для мультиоконности.** Каждый снапшот содержит **все** окна и **все** структуры (см. реальный пример в 3.7) — поэтому «all»-режим и переключение вкладок работают на любом шаге без переисполнения.
- **Definition кешируется в БД** (поле `definition` рядом с `definition_python`), потому что компиляция не зависит от input_data.

> 🚧 TODO(issue: TBD): подтвердить по коду, где именно лежит кеш (колонка Algorithm? отдельная таблица?) и как инвалидируется.
