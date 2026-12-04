"""Самостоятельный blueprint документации.

Эндпоинты:
  * /docs            — оглавление разделов;
  * /docs/<slug>     — конкретная секция (start, structures, dsl).

Ни от чего в приложении не зависит: при желании монтируется
под другим префиксом или убирается целиком.
"""
from flask import Blueprint, abort, render_template

from documentation.sections import get_section, iter_sections

docs_bp = Blueprint('docs', __name__, url_prefix='/docs')


@docs_bp.route('/')
def index():
    return render_template('docs/index.html', sections=iter_sections())


@docs_bp.route('/<slug>')
def section_page(slug):
    section = get_section(slug)
    if section is None:
        abort(404)
    return render_template(section.template,
                           sections=iter_sections(),
                           current_slug=slug,
                           **section.context())
