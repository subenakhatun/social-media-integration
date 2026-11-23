from rest_framework.routers import DefaultRouter
from .views import (
    PlatformViewSet,
    CustomerViewSet,
    ConversationViewSet,
    MessageViewSet
)

router = DefaultRouter()

router.register('platforms', PlatformViewSet)
router.register('customers', CustomerViewSet)
router.register('conversations', ConversationViewSet)
router.register('messages', MessageViewSet)

urlpatterns = router.urls