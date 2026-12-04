"""Секция «Структуры данных»: сборка контента для /docs/structures.

Источники:
  * STRUCTURE_REGISTRY (visualization.structure) — список структур и
    COMMAND_METHODS;
  * data/documentation/<type_name>.yaml — описания: конструктор, команды,
    свойства DSL, пример;
  * интроспекция — сигнатуры и docstring'ы методов-запросов берутся из кода.

YAML-файл не обязателен: без него страница всё равно собирается из кода,
а недостающие описания помечаются «описание не заполнено».

Наследование: команды родителя (Graph для Tree) берутся из yaml родителя
и на странице помечаются «унаследовано».

Проверка расхождений: python -m documentation.structures
"""
import inspect
from pathlib import Path

import yaml

from config import Config
from visualization.structure import STRUCTURE_REGISTRY
from documentation.sections import DocSection, register_section

# config.py лежит на корне проекта, значит BASE_DIR — корень проекта.
YAML_DIR = Path(Config.BASE_DIR) / 'data' / 'documentation'


# ---------- Загрузка yaml ----------

def _load_doc(type_name) -> dict:
    if not type_name:
        return {}
    path = YAML_DIR / f'{type_name}.yaml'
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding='utf-8')) or {}


# ---------- Интроспекция ----------

def _format_params(params) -> str:
    parts = []
    for p in params:
        if p.default is inspect.Parameter.empty:
            parts.append(p.name)
        elif p.default is None:
            parts.append(f'{p.name}=None')
        else:
            parts.append(f'{p.name}={p.default!r}')
    return ', '.join(parts)


def _signature(cls, name: str) -> str:
    """Сигнатура метода класса без self: 'name(index, value)'."""
    method = getattr(cls, name)
    params = list(inspect.signature(method).parameters.values())[1:]
    return f'{name}({_format_params(params)})'


def _inherited_command(cls, name: str) -> bool:
    """Команда объявлена в родителе (Tree наследует команды Graph)."""
    return any(name in getattr(k, 'COMMAND_METHODS', set())
               for k in cls.__mro__[1:])


def _inherited_query(cls, name: str) -> bool:
    """Метод-запрос определён в родителе, а не в самом классе."""
    return any(name in vars(k) for k in cls.__mro__[1:])


# ---------- Сборка данных ----------

def _collect_commands(cls) -> list:
    """
    Команды в порядке: свои (по yaml) -> унаследованные (по yaml родителей,
    от ближайшего) -> оставшиеся из COMMAND_METHODS (по алфавиту).

    Сигнатура: из yaml; иначе интроспекция публичного метода с тем же
    именем. Описание: из yaml (своего или родителя); иначе docstring
    метода; иначе «описание не заполнено».
    """
    own_doc = _load_doc(getattr(cls, 'type_name', None))
    yaml_cmds = own_doc.get('commands') or {}

    ordered = []   # (name, entry, inherited)
    seen = set()

    for name, entry in yaml_cmds.items():
        if name in cls.COMMAND_METHODS:
            ordered.append((name, entry, False))
            seen.add(name)

    for parent in cls.__mro__[1:]:
        parent_cmds = getattr(parent, 'COMMAND_METHODS', set())
        if not parent_cmds:
            continue
        parent_doc = _load_doc(getattr(parent, 'type_name', None))
        parent_yaml = parent_doc.get('commands') or {}
        for name, entry in parent_yaml.items():
            if name in parent_cmds and name not in seen:
                ordered.append((name, entry, True))
                seen.add(name)
        for name in sorted(set(parent_cmds) - seen):
            ordered.append((name, {}, True))
            seen.add(name)

    commands = []
    for name, entry, inherited in ordered:
        if isinstance(entry, str):        # шорткат: 'highlight: описание'
            entry = {'desc': entry}

        signature = entry.get('signature')
        desc = entry.get('desc')
        method = getattr(cls, name, None)

        if signature is None and callable(method):
            signature = _signature(cls, name)
        if not desc and callable(method) and inspect.getdoc(method):
            desc = inspect.getdoc(method)

        commands.append({
            'name': name,
            'signature': signature or f'{name}(...)',
            'desc': desc or 'описание не заполнено',
            'filled': bool(desc),
            'inherited': inherited,
        })
    return commands


def _collect_queries(cls) -> list:
    """Запросы: имена из yaml, сигнатуры и docstring'и — из кода."""
    doc = _load_doc(getattr(cls, 'type_name', None))
    queries = []
    for item in doc.get('queries') or []:
        if isinstance(item, dict):
            name, override = item['name'], item.get('desc')
        else:
            name, override = item, None

        method = getattr(cls, name, None)
        if not callable(method) or name in cls.COMMAND_METHODS:
            continue  # корректность проверяет validate_structure

        docstring = inspect.getdoc(method)
        desc = override or docstring
        queries.append({
            'name': name,
            'signature': _signature(cls, name),
            'desc': desc or 'описание не заполнено',
            'filled': bool(desc),
            'inherited': _inherited_query(cls, name),
        })
    return queries


def collect_structure(type_name: str, cls) -> dict:
    doc = _load_doc(type_name)
    return {
        'type_name': type_name,
        'anchor': type_name,
        'name': cls.python_class_name,
        'constructor': doc.get('constructor') or f'{cls.python_class_name}(...)',
        'properties': doc.get('properties') or {},
        'example': doc.get('example') or '',
        'commands': _collect_commands(cls),
        'queries': _collect_queries(cls),
    }


# ---------- Валидация: yaml <-> код ----------

def validate_structure(type_name: str, cls) -> list:
    doc = _load_doc(type_name)
    issues = []
    yaml_cmds = doc.get('commands') or {}

    for name in yaml_cmds:
        if name not in cls.COMMAND_METHODS:
            issues.append({
                'level': 'error', 'structure': type_name,
                'message': f"команда '{name}' есть в yaml, но её нет "
                           f"в COMMAND_METHODS",
            })

    for command in _collect_commands(cls):
        if not command['filled']:
            issues.append({
                'level': 'warning', 'structure': type_name,
                'message': f"у команды '{command['name']}' нет описания — "
                           f"добавьте в {type_name}.yaml или docstring метода",
            })

    for item in doc.get('queries') or []:
        qname = item['name'] if isinstance(item, dict) else item
        method = getattr(cls, qname, None)
        if not callable(method):
            issues.append({
                'level': 'error', 'structure': type_name,
                'message': f"запрос '{qname}' из yaml не найден как метод "
                           f"класса",
            })
        elif qname in cls.COMMAND_METHODS:
            issues.append({
                'level': 'error', 'structure': type_name,
                'message': f"'{qname}' перечислен в queries, но является "
                           f"командой",
            })
    return issues


def validate_all() -> list:
    issues = []
    for type_name, cls in STRUCTURE_REGISTRY.items():
        issues.extend(validate_structure(type_name, cls))
    return issues


if __name__ == '__main__':
    found = validate_all()
    if not found:
        print('OK: расхождений между yaml и кодом нет')
    for issue in found:
        print(f"[{issue['level'].upper()}] {issue['structure']}: "
              f"{issue['message']}")


# ---------- Секция ----------

@register_section
class StructuresSection(DocSection):
    slug = 'structures'
    title = 'Структуры данных'
    description = 'Объекты визуализации'
    order = 20
    template = 'docs/structures.html'

    def context(self) -> dict:
        return {
            'title': self.title,
            'structures': [
                collect_structure(type_name, cls)
                for type_name, cls in STRUCTURE_REGISTRY.items()
            ],
        }
