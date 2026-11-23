from django.shortcuts import render
from .pagination import MessagePagination
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from .pagination import ConversationPagination

# Create your views here.
from rest_framework import viewsets
from .models import Platform, Customer, Conversation, Message
from .serializers import (
    PlatformSerializer,
    CustomerSerializer,
    ConversationSerializer,
    MessageSerializer
)


class PlatformViewSet(viewsets.ModelViewSet):
    queryset = Platform.objects.all()
    serializer_class = PlatformSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()    
    serializer_class = CustomerSerializer
    pagination_class = ConversationPagination
    filter_backends = [SearchFilter]
    search_fields = ['name', 'phone', 'email']


class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.select_related('customer', 'platform').prefetch_related('messages')
    serializer_class = ConversationSerializer

    pagination_class = ConversationPagination

    filter_backends = [
        SearchFilter,
        DjangoFilterBackend,
    ]

    search_fields = [
        'customer__name',
    ]

    filterset_fields = [
        'platform',
        'status',
    ]


class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.select_related(
    'conversation',
    'conversation__customer',
    'conversation__platform')
    serializer_class = MessageSerializer

    pagination_class = MessagePagination

    filter_backends = [SearchFilter]
    search_fields = [
        'content',
        'conversation__customer__name',
    ]

    def get_queryset(self):
        queryset = super().get_queryset()

        conversation_id = self.request.query_params.get('conversation')

        if conversation_id:
            queryset = queryset.filter(
                conversation_id=conversation_id
            )

        return queryset