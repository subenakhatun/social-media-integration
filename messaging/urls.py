from rest_framework.routers import DefaultRouter
from .views import (
    PlatformViewSet,
    CustomerViewSet,
    ConversationViewSet,
    MessageViewSet,
    send_whatsapp_api,
    whatsapp_webhook_verify
)

router = DefaultRouter()

router.register('platforms', PlatformViewSet)
router.register('customers', CustomerViewSet)
router.register('conversations', ConversationViewSet)
router.register('messages', MessageViewSet)

urlpatterns = router.urls

from django.urls import path

urlpatterns = [
    path('send-whatsapp/', send_whatsapp_api, name='send_whatsapp'),
    path('webhook/whatsapp/', whatsapp_webhook_verify, name='whatsapp_webhook'),
] + router.urls