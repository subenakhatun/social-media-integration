from django.shortcuts import render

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


class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer


class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer