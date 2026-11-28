
from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    PlatformViewSet,
    CustomerViewSet,
    ConversationViewSet,
    MessageViewSet,
    TeamMemberViewSet,
    CustomerRatingViewSet,
    send_whatsapp_api,
    whatsapp_webhook_verify,
    messenger_webhook,
    login_view,
    dashboard_view,
    logout_view,
    MyAvailabilityView,
    
)


router = DefaultRouter()

router.register('platforms', PlatformViewSet)
router.register('customers', CustomerViewSet)
router.register('conversations', ConversationViewSet)
router.register('messages', MessageViewSet)
router.register(
    'team-members',
    TeamMemberViewSet,
    basename='team-member'
)
router.register(
    'customer-ratings',
    CustomerRatingViewSet,
    basename='customer-rating'
)

urlpatterns = [
    # Authentication
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('logout/', logout_view, name='logout'),

    # WhatsApp
    path('send-whatsapp/', send_whatsapp_api, name='send_whatsapp'),
    path('webhook/whatsapp/', whatsapp_webhook_verify, name='whatsapp_webhook'),
    path('webhook/messenger/', messenger_webhook, name='messenger_webhook'),
    path(
        'my-availability/',
        MyAvailabilityView.as_view(),
        name='my-availability'
    ),
] + router.urls
