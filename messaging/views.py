from django.shortcuts import render
from .pagination import MessagePagination
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from .pagination import ConversationPagination

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .whatsapp_service import send_whatsapp_message


from django.http import HttpResponse
from django.conf import settings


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




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_whatsapp_api(request):

    to = request.data.get('to')

    if not to:
        return Response(
            {'error': 'Phone number is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        result = send_whatsapp_message(to)

        if 'messages' in result:
            return Response({
                'message': 'WhatsApp message sent successfully',
                'data': result
            }, status=status.HTTP_200_OK)

        return Response(result, status=status.HTTP_400_BAD_REQUEST)

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET', 'POST'])
@permission_classes([])
def whatsapp_webhook_verify(request):

    if request.method == 'GET':

        mode = request.GET.get('hub.mode')
        token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')

        if mode == 'subscribe' and token == settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN:
            return HttpResponse(challenge, status=200)

        return HttpResponse('Verification failed', status=403)

    elif request.method == 'POST':

        print("Incoming WhatsApp Webhook:")
        print(request.data)

        return HttpResponse('EVENT_RECEIVED', status=200)