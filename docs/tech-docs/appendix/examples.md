# Приложение E. Полные примеры алгоритмов

**Зачем это читать:** три разобранных примера покрывают все типовые приёмы DSL; новые алгоритмы пишутся по их образцу.

**Что вы узнаете:** как DSL-код превращается в definition и что видит фронтенд на каждом уровне.

Все три примера — реальные фикстуры; их definition и command stream разобраны в [3.6](../backend/protocol.md) и [3.7](../backend/snapshots.md).

## E.1. Bubble-sort: простые циклы и swap

```python
w = Window("main")
v = Vector(input_array)
w.attach(v)

n = len(input_array)
for i in range(n - 1):
    for j in range(n - i - 1):
        v.highlight([j, j + 1], "orange")
        if input_array[j] > input_array[j + 1]:
            v.highlight([j, j + 1], "red")
            v.swap(j, j + 1)
            input_array[j], input_array[j + 1] = input_array[j + 1], input_array[j]
        v.unhighlight([j, j + 1])
    v.highlight(n - i - 1, "green")
v.highlight(0, "green")
```

Приёмы: вложенные `for`, условие по данным ввода, `multi_assign` для обмена, цветовая семантика из `settings.colors` (здесь — литеральные цвета, но `settings.colors.<ключ>` работал бы так же). В command stream `swap` приезжает как `swap_elements` с готовыми `element_ids` и `duration: 500` — element_ids резолвит структура, не автор.

## E.2. BST-build: дерево и методы-запросы

```python
w = Window("main")
root_id = input_array[0]
root_node = {"id": root_id, "label": str(root_id)}
t = Tree(nodes=[root_node], edges=[], root_id=root_id, layout="hierarchical")
w.attach(t)
t.highlight_node(root_id, "green")
wait(300)

for i in range(1, len(input_array)):
    value = input_array[i]
    current = root_id
    while True:
        t.highlight_node(current, "yellow")
        wait(200)
        cv = t.value_of(current)
        children = t.children_of(current)
        if value < cv:
            if len(children) > 0:
                if t.value_of(children[0]) < cv:
                    t.unhighlight_node(current)
                    current = children[0]
                    continue
            t.add_child(current, value, str(value))
            ...
```

Приёмы: конструктор с ключевыми аргументами, запросы `value_of`/`children_of` в вычислениях (в definition они не попадают), `children_of` отсортирован по значению — именно поэтому `children[0]` гарантированно меньший ребёнок, `children[-1]` больший (3.5). `add_child` с авто-генерацией id узла; структурные изменения дерева едут во фронт через `replace_graph` — полной перестройкой, а не гранулярными add/remove (4.6).

## E.3. KMP: три структуры и while с break

```python
w = Window("main")
text = Vector(input_text)
pattern = Vector(input_pattern)
pi = Vector([])
w.attach(text); w.attach(pattern); w.attach(pi)

for k in range(m):
    pi.append(0)
wait(400)

for i in range(1, m):
    pattern.highlight(i, "yellow")
    pi.highlight(i - 1, "cyan")
    wait(300)
    j = pi.value_at(i - 1)
    while j > 0:
        ...
        if pattern.value_at(i) == pattern.value_at(j):
            ...
            break
        ...
        j = pi.value_at(j - 1)
```

Приёмы: три структуры в одном окне (порядок attach = порядок отображения), построение вспомогательного вектора методами (`append`), `while` с `break`, перекрёстные подсветки между структурами. Хорошо показывает читаемость DSL: телеграфный код KMP остаётся узнаваемым, а вся анимационная механика — в командах.

## Как читать трассировку примера

1. DSL-фрагмент → поле `definition_python` фикстуры.
2. Компиляция (3.3) → definition с `steps[0].commands`.
3. Исполнение интерпретатором (3.4) → command stream + снапшоты.
4. Фронтенд (4.3–4.6) → проигрывание по командам, seek по снапшотам.
