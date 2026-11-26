from django.shortcuts import render, redirect
from .pagination import MessagePagination
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .pagination import ConversationPagination
from .models import UserProfile
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status
from .whatsapp_service import send_whatsapp_message
from .permissions import IsAdmin, IsAuthenticatedStaff,CanManageTeam,IsAdminOrManager
from django.contrib.auth.models import User
from .serializers import UserProfileSerializer
from rest_framework.exceptions import ValidationError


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
    permission_classes = [IsAdmin]


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    permission_classes = [IsAuthenticatedStaff]
    http_method_names = ['get', 'head', 'options']

    pagination_class = ConversationPagination
    filter_backends = [SearchFilter]
    search_fields = ['name', 'phone', 'email']


class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.select_related(
        'customer', 'platform'
    ).prefetch_related('messages')

    serializer_class = ConversationSerializer

    permission_classes = [IsAuthenticatedStaff]
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_permissions(self):
        if self.request.method == 'PATCH':
            return [IsAdminOrManager()]

        return super().get_permissions()

    pagination_class = ConversationPagination
    filter_backends = [SearchFilter, DjangoFilterBackend, OrderingFilter]

    ordering_fields = ['updated_at', 'created_at']
    ordering = ['-updated_at']

    search_fields = ['customer__name']
    filterset_fields = ['platform', 'status']


class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.select_related(
        'conversation',
        'conversation__customer',
        'conversation__platform'
    )

    serializer_class = MessageSerializer

    permission_classes = [IsAuthenticatedStaff]
    http_method_names = ['get', 'head', 'options']
    pagination_class = MessagePagination
    filter_backends = [SearchFilter, OrderingFilter]

    search_fields = ['content', 'conversation__customer__name']
    ordering_fields = ['created_at', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = super().get_queryset()

        conversation_id = self.request.query_params.get('conversation')

        if conversation_id:
            queryset = queryset.filter(conversation_id=conversation_id)

        return queryset





@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_whatsapp_api(request):

    to = request.data.get('to')
    message = request.data.get('message')

    if not to:
        return Response(
            {'error': 'Phone number is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        # Step 1: Send WhatsApp message
        result = send_whatsapp_message(to, message)

        if 'messages' in result:

            # Step 2: Get WhatsApp platform
            platform, _ = Platform.objects.get_or_create(
                name='WhatsApp'
            )

            # Step 3: Get or create customer
            customer, _ = Customer.objects.get_or_create(
                phone=to,
                defaults={'name': to}
            )

            # Step 4: Get or create conversation
           

            conversation = Conversation.objects.filter(
                customer=customer,
                platform=platform
            ).order_by('-updated_at').first()

            if conversation:
                if conversation.status == 'closed':
                    conversation.status = 'open'
                    conversation.save()
            else:
                conversation = Conversation.objects.create(
                    customer=customer,
                    platform=platform,
                    status='open'
                )

            # Step 5: Get WhatsApp message ID
            message_id = result['messages'][0]['id']

            # Step 6: Save message in database
            Message.objects.create(
                conversation=conversation,
                message_type='outgoing',
                content_type='text' if message else 'template',
                content=message if message else '[WhatsApp template: hello_world]',
                external_message_id=message_id,
                status='sent'
            )
            conversation.save()

            return Response({
                'message': 'WhatsApp message sent and saved successfully',
                'data': result
            }, status=status.HTTP_200_OK)

        return Response(
            result,
            status=status.HTTP_400_BAD_REQUEST
        )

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

        data = request.data

        for entry in data.get('entry', []):

            for change in entry.get('changes', []):

                value = change.get('value', {})

                contacts = value.get('contacts', [])
                messages = value.get('messages', [])
                statuses = value.get('statuses', [])

                # Process incoming messages
                for msg in messages:

                    message_type = msg.get('type')

                    media_id = None
                    mime_type = None
                    caption = None

                    if message_type in ['image', 'audio', 'video', 'document']:
                        media_data = msg.get(message_type, {})

                        media_id = media_data.get('id')
                        mime_type = media_data.get('mime_type')
                        caption = media_data.get('caption')


                    if message_type == 'text':
                        content = msg.get('text', {}).get('body', '')

                    elif message_type == 'image':
                        content = '[Image received]'

                    elif message_type == 'audio':
                        content = '[Audio received]'

                    elif message_type == 'video':
                        content = '[Video received]'

                    elif message_type == 'document':
                        content = msg.get('document', {}).get('filename', '[Document received]')

                    else:
                        content = f'[{message_type} received]'


                    phone = msg.get('from')
                    message_id = msg.get('id')
                    # content = msg.get('text', {}).get('body', '')

                    name = contacts[0].get(
                        'profile', {}
                    ).get('name', phone) if contacts else phone

                    if not phone or not message_id or not content:
                        continue

                    platform, _ = Platform.objects.get_or_create(
                        name='WhatsApp'
                    )

                    customer, _ = Customer.objects.get_or_create(
                        phone=phone,
                        defaults={'name': name}
                    )

                    
                    conversation = Conversation.objects.filter(
                        customer=customer,
                        platform=platform
                    ).order_by('-updated_at').first()

                    if conversation:
                        if conversation.status == 'closed':
                            conversation.status = 'open'
                            conversation.save()
                    else:
                        conversation = Conversation.objects.create(
                            customer=customer,
                            platform=platform,
                            status='open'
                        )

                    message_obj, created = Message.objects.get_or_create(
                        external_message_id=message_id,
                        defaults={
                            'conversation': conversation,
                            'message_type': 'incoming',
                            'content_type': message_type,
                            'content': content,
                            'status': 'received',
                            'media_id': media_id,
                            'mime_type': mime_type,
                            'caption': caption,
                        }
                    )

                    if created:
                        conversation.save()

                # Process outgoing message delivery statuses
                for status_data in statuses:

                    message_id = status_data.get('id')
                    message_status = status_data.get('status')

                    if message_id and message_status:

                        Message.objects.filter(
                            external_message_id=message_id
                        ).update(
                            status=message_status
                        )

                        print("Message ID:", message_id)
                        print("Delivery Status:", message_status)

        print("WhatsApp messages processed!", flush=True)

        return HttpResponse('EVENT_RECEIVED', status=200)




# Authentication and Dashboard Views

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required


# Login
def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        return render(request, 'messaging/login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'messaging/login.html')


# Dashboard
@login_required(login_url='login')
def dashboard_view(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'staff'}
    )

    if request.user.is_superuser:
        role = 'admin'
    else:
        role = profile.role

    if role == 'admin':
        return render(request, 'messaging/admin_dashboard.html')

    elif role == 'manager':
        return render(request, 'messaging/manager_dashboard.html')

    elif role == 'staff':
        return render(request, 'messaging/staff_dashboard.html')

    return redirect('login')

# Logout
@login_required(login_url='login')
def logout_view(request):

    logout(request)

    return redirect('login')


class TeamMemberViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.select_related('user').all()
    serializer_class = UserProfileSerializer
    permission_classes = [CanManageTeam]

    def get_permissions(self):
        if self.action == 'destroy':
            return [IsAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.request.user.profile.role == 'manager':
            queryset = queryset.filter(role='staff')

        return queryset

    def perform_destroy(self, instance):
        if instance.user == self.request.user:
            raise ValidationError(
                "You cannot delete your own account."
            )

        if instance.user.is_superuser:
            raise ValidationError(
                "Superuser account cannot be deleted."
            )

        instance.user.delete()

    http_method_names = [
        'get',
        'post',
        'put',
        'patch',
        'delete',
        'head',
        'options'
    ]


class MyAvailabilityView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request):
        profile = request.user.profile

        if profile.role != 'staff':
            return Response(
                {"error": "Only staff can update their availability."},
                status=status.HTTP_403_FORBIDDEN
            )

        availability = request.data.get('availability')

        if availability not in ['online', 'offline', 'away']:
            return Response(
                {"error": "Invalid availability status."},
                status=status.HTTP_400_BAD_REQUEST
            )

        profile.availability = availability
        profile.save(update_fields=['availability'])

        return Response({
            "message": "Availability updated successfully.",
            "availability": profile.availability
        })
