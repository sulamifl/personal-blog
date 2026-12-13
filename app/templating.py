from pathlib import Path

from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def date_filter(value) -> str:
    """Format a datetime as a human-readable date."""
    if not value:
        return ""
    try:
        return value.strftime("%d.%m.%Y")
    except AttributeError:
        return str(value)


templates.env.filters["date"] = date_filter


def plural_ru(value, one: str, few: str, many: str) -> str:
    """Russian plural form for a number: 1 комментарий, 2 комментария, 5 комментариев."""
    try:
        n = abs(int(value))
    except (TypeError, ValueError):
        return many
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


templates.env.filters["plural_ru"] = plural_ru

try:
    import markdown
    from markupsafe import Markup

    def md_filter(text: str) -> Markup:
        return Markup(markdown.markdown(text or ""))

    templates.env.filters["md"] = md_filter
except Exception:
    pass
