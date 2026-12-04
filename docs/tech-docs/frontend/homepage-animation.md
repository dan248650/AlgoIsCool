# 4.9. Демо-анимация главной страницы (animation.js, CanvasSquares.js)

**Зачем это читать:** чтобы не перепутать демо на главной с основным пайплайном и знать, что отсюда можно переиспользовать.

**Что вы узнаете:** что анимируется на главной, как устроен цикл демо, API утилит canvas.

## Главное

`static/js/animation.js` — **демо только для главной страницы**: `MergeSortAnimationController` рисует на canvas `#algorithmCanvas` сортировку слиянием. Это «живой экспонат» к слогану главной, а не часть основного пайплайна:

- никакой связи с DSL, commands/snapshots и VisualizationPlayer нет;
- шаги split/merge вычисляются в самом контроллере;
- это вторая, независимая реализация merge sort в проекте (основная — в фикстурах).

## Цикл демо

1. Ждёт `INITIAL_DELAY` = 3000 мс, затем крутит бесконечный цикл; пауза между циклами 2000 мс.
2. Генерирует случайный массив: 8 элементов, значения 10–99 (`generateRandomArray`).
3. `prepareSplitSteps` строит шаги разделения рекурсивно (depth, parentId); расстояние между ветками: `max(7·base·0.4^depth, минимально необходимое по ширинам детей)`.
4. Выполняет шаги: две дочерние линии выезжают вниз (`VERTICAL_SPACING` = 2·base) и в стороны, родительская линия удаляется из activeLines и mergeQueue.
5. Слияние: очередь сортируется по глубине (глубина = длина массива линии), пары сливаются снизу вверх; подсветка сравниваемых квадратов 300 мс, перенос квадратов в результирующую линию по одному.
6. Финал: финальная линия красится в `FINAL_COLOR` за 2000 мс, исчезает за 1500 мс, затем **фейерверк**: 8 снарядов, 60–90 частиц с гравитацией и свечением (`shadowBlur`), след из 10 точек; длительность ×4 и высота ×3 через `FIREWORKS_*_MULTIPLIER`.

Внутренняя скорость демо: `SPEED_MULTIPLIER = 5 / ANIMATION_SPEED` (при ANIMATION_SPEED=20 → 0.25); все паузы умножаются на него. Это **не** `speedFactor` основного пайплайна (4.7).

## Конфигурация контроллера

| Параметр | Значение | Смысл |
|---|---|---|
| `DEBUG_MODE` | true | [DEBUG]-логи в консоль |
| `ANIMATION_ENABLED` | true | вкл/выкл цикла |
| `SHOW_VISUAL_DEBUG` | false | отладочная отрисовка |
| `FIREWORKS_ENABLED` | true | фейерверк в финале |
| `BASE_SIZE` | 50 | сторона квадрата |
| `ANIMATION_SPEED` | 20 | база для SPEED_MULTIPLIER |
| `HIGHLIGHT_COLOR` | #8888ff | подсветка при сравнении |
| `FINAL_COLOR` | #32CD32 | цвет финальной линии |

Прочие цвета: FILL #ccccff, STROKE/TEXT #000000; палитра фейерверка — 10 оттенков.

## Жизненный цикл и глобальный флаг

- `initAnimation()` уничтожает предыдущий контроллер (`window.animationController.destroyAnimation()`) и создаёт новый.
- Защита от двойной инициализации: глобальный `window.animationInitialized` (ставится в `init()`, сбрасывается в `destroyAnimation()`).
- `destroyAnimation()` экспортируется отдельно — для внешнего вызова (например, при уходе со страницы).

## CanvasSquares.js — утилиты (переиспользуемые)

| Сущность | Методы | Примечание |
|---|---|---|
| `AnimationManager` | `animate(cb, duration, easing)`, `lerp`, `lerpColor` | rAF-обёртка; easing: linear, easeIn (t²), easeOut (t(2−t)), easeInOut (куски параболы); lerpColor — интерполяция hex-цветов |
| `Square` | `animateProperties({color/alpha/scale/position}, duration, easing)`, `highlight(color, 500)`, `fade`, `changeColor`, `moveTo(x, y, speed)` | highlight — двухфазный пульс: к цвету и обратно; moveTo — «подъезд» через rAF-цикл `update()` с порогом 2px |
| `SquareLine` | `fade/fadeIn/fadeOut`, `highlight`, `highlightElements(indices, ...)`, `moveTo`, `setScale` (пересоздаёт квадраты) | линия из квадратов; id — `line-<ts>-<rand>` |

Основной пайплайн этими утилитами не пользуется — анимации рендереров живут на CSS-транзишенах и FLIP (4.6). `AnimationManager` и `Square` — кандидаты на переиспользование, если когда-нибудь переводить сцену на canvas.

## Подводные камни

- Вне главной (без `#algorithmCanvas`) конструктор молча выходит с `console.error("Canvas element not found!")` — не throw; последующие вызовы контроллера дадут undefined-поведение.
- Бесконечный `while(true)` цикл сам не останавливается при уходе со страницы — нужен явный `destroyAnimation()`.

> 🚧 TODO(issue: TBD): где подключается animation.js (ожидается в block extra_js главной); в присланной выгрузке home.html подключений не видно.
