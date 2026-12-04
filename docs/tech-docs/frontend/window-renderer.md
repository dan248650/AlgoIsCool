# 4.5. WindowRenderer (window_renderer.js)

**Зачем это читать:** без понимания DOM-структуры окна нельзя исправлять/расширять раскладку сцены.

**Что вы узнаете:** DOM-иерархию, контракт методов, механизм стабилизации высоты.

## DOM-структура

```
div.scene-window [data-window-id]
├── div.scene-window-header   ← title (textContent)
└── div.scene-window-content
    └── div.scene-window-structure [data-structure-name]  ← host рендерера структуры
```

## Контракт

| Метод | Что делает |
|---|---|
| `constructor(windowId, title)` | строит DOM; `title || windowId` |
| `setTitle(title)` | обновляет заголовок |
| `setVisible(visible)` | `element.style.display = visible ? '' : 'none'` |
| `appendTo(parent)` / `remove()` | перенос/удаление из сцены |
| `ensureStructureHost(name)` | возвращает (или создаёт) host структуры; порядок hosts = порядок в `structureNames` снапшота |

## Стабилизация высоты

- `_contentHeight` кешируется; высота контента обновляется только при реальном изменении (флаг `_updatingHeights` у SceneRenderer защищает от рекурсии).
- Без этого любые анимации элементов вызывали бы «дрожание» высоты окна на каждый кадр.

## Заметки

- Фронтовый `visible` по умолчанию `true`; видимость на старте определяется снапшотами (окно становится видимым только после `add_structure_to_window` — см. 3.7).
- При переключении вкладки (`'all'` ↔ `'window:<id>'`) рендереры структур не пересоздаются — меняется только DOM-раскладка.
