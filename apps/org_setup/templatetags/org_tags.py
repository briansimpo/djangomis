import re

from django import template
from django.utils.html import conditional_escape, format_html
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def highlight(value, query):

    value = str(value or "")
    query = str(query or "").strip()

    if not query:
        return conditional_escape(value)

    parts = re.split(
        f"({re.escape(query)})",
        value,
        flags=re.IGNORECASE,
    )

    output = []

    for part in parts:

        if part.casefold() == query.casefold():
            output.append(
                format_html(
                    '<mark class="rounded bg-amber-200 px-0.5 text-amber-950">{}</mark>',
                    part,
                )
            )
        else:
            output.append(conditional_escape(part))

    return mark_safe("".join(map(str, output)))