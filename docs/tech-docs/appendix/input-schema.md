# Приложение C. Справочник input_schema

**Зачем это читать:** автор алгоритма задаёт форму ввода; валидация и генераторы формы растут отсюда (4.2).

**Что вы узнаете:** допустимые `type`, `constraints`, `depends_on`, примеры.

## Подтверждённые наблюдениями (fixtures)

| type | Пример | Constraints |
|---|---|---|
| `array` | `input_schema: {input_array: array}` (bubble-sort) | — |
| `string` | `input_pattern: {type: string, constraints: {min_length: 3, max_length: 6, alphabet: "abcd"}}` (KMP) | `min_length`, `max_length`, `alphabet` |

## Из плана (требует сверки)

`number`, `boolean`, `table`, `graph_nodes`, `graph_edges`; кросс-полевые ограничения: `same_length`, `subset`, `rows_equal_cols_of`, `max_of`, `sum_scaled`; `depends_on` (все mode) — 🚧 TODO(issue: TBD).

## Правила оформления

- Имена полей схемы = имена переменных в state: `input_array`, `input_text`, `input_pattern` прямо доступны в DSL.
- `default_input_data` задаёт значения по умолчанию; форма подхватывает их при открытии страницы.
- У строковых полей разумно ограничивать `alphabet` — иначе рендер падает на непредусмотренных символах (проверить: 🚧 TODO(issue: TBD)).
