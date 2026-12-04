# 4.4. SceneRenderer и BaseRenderer

**Зачем это читать:** SceneRenderer — «диспетчер» всей сцены: окна, вкладки, pan/zoom, применение снапшотов. BaseRenderer — общий каркас всех рендереров структур.

**Что вы узнаете:** карту объектов сцены, конвейер `applySnapshot`, систему координат и zoom, базовые механики (Alt+wheel, drag, pinch, info-режим, уведомления).

*Sources: `static/js/scene_renderer.js`, `static/js/base_renderer.js` (проверено по коду).*

## Карта объектов SceneRenderer

| Поле | Назначение |
|---|---|
| `container` / `_inner` | контейнер `.scene-container`; `_inner` (`.scene-inner`) — обёртка для **глобального** pan через CSS transform |
| `windows: Map` | `windowId → WindowRenderer` |
| `renderers: Map` | `structureName → BaseRenderer` (лениво создаются) |
| `windowByStructure: Map` | `structureName → windowId` |
| `activeTab` | `'all'` или `'window:<id>'` |
| `snapshots` | буфер снапшотов для seek |
| `settings` | дефолты: `speedFactor: 1.0`, `elementSize: 40`, `spacing: 10`, `table_spacing: 5`, `structureGap: 20`, `colors` (comparing `#9400D3`, swapping `#FF6B6B`, sorted `#4169E1`, default `#e0e0e0`), `showIndices: true` |

`RENDERER_BY_TYPE`: `vector → ArrayRenderer`, `graph → GraphRenderer`, `tree → GraphRenderer` (дерево рисует тот же графовый рендерер), `table → TableRenderer`.

## Конвейер применения снапшота

`applySnapshot` (вызывается и при seek, и при переключении вкладок):

1. `commitLayout` — фиксация текущих анимаций, чтобы состояние не «плавало»;
2. окна: создание/удаление/видимость по снапшоту;
3. структуры: создание недостающих рендереров, синхронизация состояний;
4. `updateWindowHeights` → пересчёт bounds → clamp pan.

Порядок обхода структур берётся из **`structureNames` снапшота**, а не из объекта `structures`: `Object.entries` идёт по ключам алфавитно, и «all»-режим располагал бы структуры не в том порядке. Это осознанное решение, не деталь.

## Система координат и zoom

- Все координаты от сервера рассчитаны под `baseElementSize = 40` (см. 3.5). Фронт рендерит элемент размером `elementSize × localZoom`, то есть серверные координаты умножаются на множители.
- **Глобальный zoom** (слайдер страницы, 15–250) двигает всё — через `settings.elementSize`.
- **Локальный zoom** (`localZoom`, Alt+wheel над конкретной структурой) — множитель только этой структуры; в «all»-режиме локальный zoom структур отключён.
- Global pan — drag по пустому месту сцены (CSS transform на `_inner`); в single-режиме — pan контейнера окна с `_userTransformed` и clamp (`_reclampSceneOffset`).
- В `BaseRenderer` есть колесо, drag, pinch, double-click, touch-жесты; события глобального уровня слушает SceneRenderer и делегирует (`alt+pan`, `wheel`).
- `ResizeObserver` вешается **на контейнер**, а не на `window` — размер меняется и при анимации сайдбара, без resize-события браузера.

## Info-режим и уведомления

- Клавиша **I** переключает `_infoMode`: наведение показывает тултип (по `_lastMouse`), клики подсвечивают значения элементов.
- `_notify` рисует всплывающие уведомления; длительность делится на `speedFactor`, поэтому при ускорении уведомления тоже живут короче.
- `onWindowsChanged` / `onSizeChanged` — колбэки для страницы (вкладки, слайдер).

## Что делать при изменениях

- Новая структура → добавить класс в `RENDERER_BY_TYPE` и рендерер (чек-лист в `extend/checklists.md`).
- Новое окно с вкладками → работает «из коробки»: вкладки строятся из `windows` снапшота.
