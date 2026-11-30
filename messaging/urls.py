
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
    send_messenger_api,
    whatsapp_webhook_verify,
    whatsapp_health_check,
    messenger_webhook,
    login_view,
    dashboard_view,
    logout_view,
    MyAvailabilityView,
    whatsapp_recipient_list,
    WorkspaceSettingView,
    MyProfileView,
    MyActivityView
    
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
    path('whatsapp-health/', whatsapp_health_check, name='whatsapp_health_check'),
    path('webhook/messenger/', messenger_webhook, name='messenger_webhook'),
    path(
        'my-availability/',
        MyAvailabilityView.as_view(),
        name='my-availability'
    ),
    # Workspace Settings
    path(
        'workspace-settings/',
        WorkspaceSettingView.as_view(),
        name='workspace-settings'
    ),
    path(
        'my-profile/',
        MyProfileView.as_view(),
        name='my-profile'
    ),
    path(
        'my-activity/',
        MyActivityView.as_view(),
        name='my-activity'
    ),
    path(
        'send/messenger/',send_messenger_api,name='send_messenger_api'
    ),
    path(
        'whatsapp-recipients/',
        whatsapp_recipient_list,
        name='whatsapp_recipient_list'
    ),

] + router.urls
