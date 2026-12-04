"""Секция «DSL»: проза из docs/DSL.md + таблицы из data/documentation/dsl.yaml.

Маркеры <!-- include: имя --> в MD заменяются на таблицы из yaml.
Валидация: python -m documentation.dsl_section
"""
from pathlib import Path

import yaml

import html
from typing import Any

from config import Config
from documentation.md_render import render_markdown
from documentation.sections import DocSection, register_section

YAML_DIR = Path(Config.BASE_DIR) / 'data' / 'documentation'
MD_DIR = Path(Config.BASE_DIR) / 'docs'


class DslSection(DocSection):
    slug = 'dsl'
    title = 'DSL — язык описания алгоритмов'
    description = 'Конструкции языка: переменные, циклы, функции, глобальные функции и ограничения'
    order = 10
    template = 'docs/prose.html'

    def context(self) -> dict:
        md = (MD_DIR / 'DSL.md').read_text(encoding='utf-8')
        doc = self._load_yaml()

        builders = {
            'functions': self._functions_table,
            'assignment': self._assignment_table,
            'restrictions': self._restrictions_table,
        }
        includes = {key: builder(doc.get(key)) for key, builder in builders.items()}

        html_text, toc = render_markdown(md, includes)

        return {'title': self.title, 'content': html_text, 'toc': toc}

    def _load_yaml(self) -> dict:
        path = YAML_DIR / 'dsl.yaml'
        if not path.exists():
            return {}
        return yaml.safe_load(path.read_text(encoding='utf-8')) or {}

    @staticmethod
    def _functions_table(functions: dict[str, dict[str, Any]]) -> str:
        if not functions:
            return ''

        rows = [
            '<table class="doc-table">',
            (
                '<thead><tr><th>Функция</th><th>Сигнатура</th><th>Описание</th></tr></thead>'
            ),
            '<tbody>',
        ]
        for name, f in functions.items():
            safe_name = html.escape(str(name))
            safe_sig = html.escape(str(f.get('signature', name)))
            safe_desc = html.escape(str(f.get('desc', '')))

            rows.append(
                f'<tr><td><code>{safe_name}</code></td>'
                f'<td><code>{safe_sig}</code></td>'
                f'<td>{safe_desc}</td></tr>'
            )
        rows.extend(['</tbody>', '</table>'])
        return '\n'.join(rows)

    @staticmethod
    def _assignment_table(rows: list[dict[str, str]]) -> str:
        if not rows:
            return ''

        out = [
            '<table class="doc-table">',
            '<thead><tr><th>Форма</th><th>Описание</th></tr></thead>',
            '<tbody>',
        ]
        for r in rows:
            safe_syntax = html.escape(str(r.get('syntax', '')))
            safe_desc = html.escape(str(r.get('desc', '')))
            out.append(
                f'<tr><td><code>{safe_syntax}</code></td><td>{safe_desc}</td></tr>'
            )
        out.extend(['</tbody>', '</table>'])
        return '\n'.join(out)

    @staticmethod
    def _restrictions_table(items: list[str]) -> str:
        if not items:
            return ''

        out = ['<ul class="doc-restrictions">']
        for it in items:
            out.append(f'<li>{html.escape(str(it))}</li>')
        out.append('</ul>')
        return '\n'.join(out)


# ---------- Валидация: yaml ↔ BaseInterpreter.functions ----------

def _interpreter_functions() -> dict:
    """Импортирует интерпретатор и возвращает self.functions."""
    from visualization.base_interpreter import BaseInterpreter
    return BaseInterpreter().functions


def validate() -> list:
    """Список строк: 'ERROR: ...' или 'WARNING: ...'."""
    problems = []
    doc = DslSection()._load_yaml()
    yaml_fns = {n for n in (doc.get('functions') or {})}
    try:
        code_fns = set(_interpreter_functions())
    except Exception as e:  # noqa: BLE001
        problems.append(f'ERROR: не удалось импортировать интерпретатор: {e}')
        return problems

    for name in sorted(yaml_fns - code_fns):
        problems.append(f'ERROR: dsl.yaml: функция {name} '
                        f'отсутствует в BaseInterpreter.functions')
    for name in sorted(code_fns - yaml_fns):
        problems.append(f'WARNING: функция {name} есть в коде, '
                        f'но не описана в dsl.yaml')
    if not problems:
        problems.append('OK: dsl.yaml согласован с кодом')
    return problems


if __name__ == '__main__':
    for line in validate():
        print(line)

register_section(DslSection)
