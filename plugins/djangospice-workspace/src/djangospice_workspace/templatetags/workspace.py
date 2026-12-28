from django import template
from django.template.loader_tags import do_extends

from djangospice_workspace.apps import namespace

register = template.Library()


@register.tag("app_layout")
def app_layout(parser, token):
    token.contents = (
        f'extends "{namespace}/layouts/app.html"'
    )
    return do_extends(parser, token)


@register.tag("page_layout")
def page_layout(parser, token):
    token.contents = (
        f'extends "{namespace}/layouts/page.html"'
    )
    return do_extends(parser, token)
