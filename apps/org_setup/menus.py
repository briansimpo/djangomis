from simple_menu import Menu, MenuItem

from djangospice.utils import safe_action

from .apps import namespace

home = MenuItem(
    title="Home",
    url=safe_action(namespace, "home"),
    icon="fas fa-home",
)

org_structure = MenuItem(
    title="Org Structure",
    url=safe_action(namespace, "org_structure"),
    icon="fas fa-sitemap",
)



# ---------------------------------------------------------
# REGISTER MENU ITEMS
# ---------------------------------------------------------
Menu.add_item(namespace, home)
Menu.add_item(namespace, org_structure)


