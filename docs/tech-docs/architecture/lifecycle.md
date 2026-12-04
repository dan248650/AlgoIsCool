# 2.3. Жизненный цикл одного запуска визуализации

**Зачем это читать:** чтобы понимать, что происходит от клика «Запустить» до анимации на экране, и что где кешируется.

**Что вы узнаете:** sequence diagram запроса; что считается один раз, а что на каждый запуск.

```mermaid
sequenceDiagram
  participant U as Браузер
  participant R as routes/algo_bp.py
  participant I as base_interpreter.py
  U->>R: POST /algo/api/visualize {algorithm_id, input_data, settings}
  R->>R: definition берётся из БД (кеш компиляции)
  R->>I: definition + input_data + settings
  I->>I: исполнение steps -> commands + snapshots
  I->>R: {commands, snapshots}
  R->>U: JSON {commands, snapshots}
  U->>U: Player.setCommands -> play -> SceneRenderer.applySnapshot / executeCommand
```

- **Один раз** (кешируется в БД): low-level definition.
- **Каждый запуск**: commands, snapshots, валидация input_data на бэке (если есть — 🚧 TODO(issue: TBD): уточнить, какая именно серверная проверка, см. 5.2).

> 🚧 TODO(issue: TBD): сверить sequence с фактическим кодом `algo_bp.py`; описать обработку ошибок интерпретатора (какой ответ при исключении, что показывает фронт).
