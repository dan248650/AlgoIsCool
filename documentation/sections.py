"""Реестр секций документации.

Новая секция = новый класс с @register_section: маршруты и движок
страниц при этом не меняются. (нужен только импорт в init)
"""


class DocSection:
    slug = None       # URL-часть: /docs/<slug>
    title = None
    description = ''  # краткое описание для карточек оглавления /docs
    order = 0         # порядок в общем оглавлении /docs
    template = None   # путь к Jinja2-шаблону относительно templates/

    def context(self) -> dict:
        """Данные для шаблона."""
        return {}


_SECTIONS: dict = {}


def register_section(cls):
    if cls.slug is None:
        raise ValueError(f"{cls.__name__}: не задан slug")
    _SECTIONS[cls.slug] = cls()
    return cls


def get_section(slug: str):
    return _SECTIONS.get(slug)


def iter_sections():
    return sorted(_SECTIONS.values(), key=lambda s: s.order)
