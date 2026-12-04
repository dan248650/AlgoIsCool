"""Секция «Начало работы»: обзор приложения для новичков.

Проза берётся целиком из docs/Overview.md (маркеров include не
предусмотрено — уровень описания приложения меняется редко).
"""
from pathlib import Path

from documentation.md_render import render_markdown
from documentation.sections import DocSection, register_section

MD_DIR = Path(__file__).resolve().parent.parent / 'docs'


@register_section
class StartSection(DocSection):
    slug = 'start'
    title = 'Начало работы'
    description = 'Что такое AlgoIsCool и как им пользоваться: от открытия алгоритма до настроек сцены'
    order = 0
    template = 'docs/prose.html'

    def context(self) -> dict:
        md = (MD_DIR / 'Overview.md').read_text(encoding='utf-8')
        html_text, toc = render_markdown(md)
        return {'title': self.title, 'content': html_text, 'toc': toc}
