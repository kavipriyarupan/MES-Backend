# import os
# from django.core.asgi import get_asgi_application
# from channels.routing import ProtocolTypeRouter, URLRouter
# from channels.auth import AuthMiddlewareStack
# from Dataextraction.routing import websocket_urlpatterns  # Import WebSocket routes

# os.environ.setdefault("DJANGO_SETTINGS_MODULE", "PLC.settings")

# application = ProtocolTypeRouter(
#     {
#         "http": get_asgi_application(),
#         "websocket": AuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
#     }
# )
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import Dataextraction.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PLC.settings')

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(
            Dataextraction.routing.websocket_urlpatterns
        )
    ),
})