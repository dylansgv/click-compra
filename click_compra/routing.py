from django.urls import re_path
from click_compra.products.consumers import ConversationConsumer

websocket_urlpatterns = [
    re_path(r'ws/conversations/(?P<conv_id>[^/]+)/$', ConversationConsumer.as_asgi()),
]
