"""ASGI configuration."""

import os
import sys
from pathlib import Path
from django.core.asgi import get_asgi_application
from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter

from djangospice.urls import websocket_urlpatterns


BASE_DIR = Path(__file__).resolve(strict=True).parent.parent

sys.path.append(str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")

asgi_application = get_asgi_application()

ws_patterns = websocket_urlpatterns()

application = ProtocolTypeRouter({
    "http": asgi_application,
    "websocket": AuthMiddlewareStack(
        URLRouter(ws_patterns)
    ),
})
