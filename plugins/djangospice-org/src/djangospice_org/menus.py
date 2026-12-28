from simple_menu import Menu, MenuItem

from djangospice.utils import safe_action

from .apps import namespace

home = MenuItem(
    title="Home",
    url=safe_action(namespace, "home"),
    icon="fas fa-home",
)

org_structure = MenuItem(
    title="Structure",
    url=safe_action(namespace, "org_structure"),
    icon="fas fa-sitemap",
)

org_list = MenuItem(
    title="Org List",
    url=safe_action(namespace, "org_list"),
    icon="fas fa-table",
)



# ---------------------------------------------------------
# REGISTER MENU ITEMS
# ---------------------------------------------------------
Menu.add_item(namespace, home)
Menu.add_item(namespace, org_structure)
Menu.add_item(namespace, org_list)


