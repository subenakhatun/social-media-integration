from django.shortcuts import render, redirect
from .pagination import MessagePagination
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .pagination import ConversationPagination
from .models import UserProfile
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from django.db.models import Q
from django.db import transaction
from rest_framework.response import Response
from rest_framework import status
from .whatsapp_service import send_whatsapp_message,send_messenger_message
from .permissions import IsAdmin, IsAuthenticatedStaff, CanManageTeam, IsAdminOrManager, get_user_role
from django.contrib.auth.models import User
from .serializers import UserProfileSerializer
from rest_framework.exceptions import ValidationError


from django.http import HttpResponse
from django.conf import settings


# Create your views here.
from rest_framework import viewsets
from .models import (
    Platform,
    Customer,
    Conversation,
    Message,
    CustomerRating,
    WhatsAppTestRecipient,
    WorkspaceSetting
)
from .serializers import (
    PlatformSerializer,
    CustomerSerializer,
    ConversationSerializer,
    MessageSerializer,
    CustomerRatingSerializer,
    WorkspaceSettingSerializer
)


class PlatformViewSet(viewsets.ModelViewSet):
    queryset = Platform.objects.all()
    serializer_class = PlatformSerializer
    permission_classes = [IsAdmin]


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.annotate(
        conversation_count=Count('conversations'),
        total_messages=Count('conversations__messages')
    )
    serializer_class = CustomerSerializer

    permission_classes = [IsAuthenticatedStaff]
    http_method_names = ['get', 'head', 'options']

    pagination_class = ConversationPagination
    filter_backends = [SearchFilter]
    search_fields = ['name', 'phone', 'email', 'messenger_psid']


class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.select_related(
        'customer', 'platform'
    ).prefetch_related('messages')

    serializer_class = ConversationSerializer

    def get_queryset(self):
     return super().get_queryset()

    permission_classes = [IsAuthenticatedStaff]
    http_method_names = ['get', 'patch', 'post', 'head', 'options']

    def get_permissions(self):
        if self.request.method == 'PATCH':
            return [IsAuthenticatedStaff()]

        return super().get_permissions()

    
    def partial_update(self, request, *args, **kwargs):
        role = get_user_role(request.user)
        conversation = self.get_object()

        # Staff can take an unassigned conversation
        if role == 'staff' and set(request.data.keys()) == {'assigned_to'}:

            if str(request.data.get('assigned_to')) != str(request.user.id):
                raise PermissionDenied(
                    "You can only assign conversations to yourself."
                )

            # Atomic update: only one staff member can claim it
            updated = Conversation.objects.filter(
                pk=conversation.pk,
                assigned_to__isnull=True
            ).update(assigned_to=request.user)

            conversation.refresh_from_db()

            if not updated and conversation.assigned_to_id != request.user.id:
                raise PermissionDenied(
                    "This conversation has already been assigned to another staff member."
                )

            serializer = self.get_serializer(conversation)
            return Response(serializer.data)

        if role == 'manager' and 'assigned_to' in request.data:
            if set(request.data.keys()) != {'assigned_to'}:
                raise PermissionDenied(
                    "Managers can only assign conversations."
                )


        if role == 'staff':
            if conversation.assigned_to_id != request.user.id:
                raise PermissionDenied(
                    "You can only close conversations assigned to you."
                )

            if set(request.data.keys()) != {'status'} or request.data.get('status') != 'closed':
                raise PermissionDenied(
                    "Staff can only close their assigned conversations."
                )

        new_status = request.data.get('status')

        if new_status == 'closed' and conversation.status != 'closed':
            conversation.status = 'closed'
            conversation.resolved_by = request.user
            conversation.resolved_at = timezone.now()

            conversation.save(update_fields=[
                'status',
                'resolved_by',
                'resolved_at',
                'updated_at'
            ])

            # Send customer rating request
            customer_phone = conversation.customer.phone

            rating_message = (
                "Thank you for contacting us!\n"
                "Please rate your experience from 1 to 5.\n"
                "1 = Poor\n"
                "2 = Fair\n"
                "3 = Good\n"
                "4 = Very Good\n"
                "5 = Excellent"
            )

            try:
                recipient = str(customer_phone).strip().replace(" ", "").replace("-", "")

                if recipient.startswith("+"):
                    recipient = recipient[1:]

                if recipient.startswith("0"):
                    recipient = "880" + recipient[1:]

                send_whatsapp_message(recipient, rating_message)

            except Exception as e:
                print("Rating request sending failed:", str(e), flush=True)

            serializer = self.get_serializer(conversation)
            return Response(serializer.data)

        if new_status == 'open' and conversation.status == 'closed':
            conversation.status = 'open'
            conversation.resolved_by = None
            conversation.resolved_at = None

            conversation.save(update_fields=[
                'status',
                'resolved_by',
                'resolved_at',
                'updated_at'
            ])

            serializer = self.get_serializer(conversation)
            return Response(serializer.data)

        return super().partial_update(request, *args, **kwargs)
   

    @action(detail=True, methods=['post'], url_path='mark-read')
    def mark_read(self, request, pk=None):
        conversation = self.get_object()


        updated_count = conversation.messages.filter(
            message_type='incoming',
            is_read=False
        ).update(is_read=True)

        return Response({
            'success': True,
            'marked_read': updated_count
        })
    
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


class CustomerRatingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CustomerRating.objects.select_related(
        'customer',
        'conversation'
    ).all()

    serializer_class = CustomerRatingSerializer
    permission_classes = [IsAuthenticatedStaff]
    pagination_class = None


@api_view(['GET'])
@permission_classes([IsAuthenticatedStaff])
def whatsapp_recipient_list(request):

    recipients = []
    seen_numbers = set()

    # 1. Verified Meta Test Recipients
    test_recipients = WhatsAppTestRecipient.objects.filter(
        is_verified=True,
        is_active=True
    )

    for item in test_recipients:
        phone = item.phone.strip().replace(" ", "").replace("-", "")

        if phone.startswith("+"):
            phone = phone[1:]

        if phone.startswith("0"):
            phone = "880" + phone[1:]

        if phone not in seen_numbers:
            recipients.append({
                'id': f'test_{item.id}',
                'name': item.name,
                'phone': phone,
                'type': 'test'
            })
            seen_numbers.add(phone)

    # 2. Existing Customers
    customers = Customer.objects.exclude(
        phone__isnull=True
    ).exclude(phone='')

    for customer in customers:
        phone = customer.phone.strip().replace(" ", "").replace("-", "")

        if phone.startswith("+"):
            phone = phone[1:]

        if phone.startswith("0"):
            phone = "880" + phone[1:]

        if phone not in seen_numbers:
            recipients.append({
                'id': f'customer_{customer.id}',
                'name': customer.name,
                'phone': phone,
                'type': 'customer'
            })
            seen_numbers.add(phone)

    return Response(recipients)




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_whatsapp_api(request):

    to = request.data.get('to')
    message = request.data.get('message')
    conversation_id = request.data.get('conversation_id')

    role = get_user_role(request.user)

    try:
        with transaction.atomic():

            conversation = None

            # STAFF: Lock conversation and check ownership
            if role == 'staff':

                if not conversation_id:
                    return Response(
                        {'error': 'Conversation ID is required.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                conversation = Conversation.objects.select_for_update().filter(
                    pk=conversation_id,
                    platform__name='WhatsApp'
                ).select_related('customer', 'platform').first()

                if not conversation:
                    return Response(
                        {'error': 'Conversation not found.'},
                        status=status.HTTP_404_NOT_FOUND
                    )

                # Another staff member already owns it
                if (
                    conversation.assigned_to_id is not None
                    and conversation.assigned_to_id != request.user.id
                ):
                    return Response(
                        {'error': 'This conversation is assigned to another staff member.'},
                        status=status.HTTP_403_FORBIDDEN
                    )

                to = conversation.customer.phone

            # ADMIN / MANAGER
            elif conversation_id:

                conversation = Conversation.objects.filter(
                    pk=conversation_id,
                    platform__name='WhatsApp'
                ).select_related('customer', 'platform').first()

                if not conversation:
                    return Response(
                        {'error': 'Conversation not found.'},
                        status=status.HTTP_404_NOT_FOUND
                    )

                to = conversation.customer.phone

            if not to:
                return Response(
                    {'error': 'Phone number is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            recipient = str(to).strip().replace(" ", "").replace("-", "")

            if recipient.startswith("+"):
                recipient = recipient[1:]

            if recipient.startswith("0"):
                recipient = "880" + recipient[1:]

            # Send WhatsApp message
            result = send_whatsapp_message(recipient, message)

            if 'messages' not in result:
                return Response(
                    result,
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Find or create conversation for Admin / Manager
            if conversation is None:

                platform, _ = Platform.objects.get_or_create(
                    name='WhatsApp'
                )

                customer, _ = Customer.objects.get_or_create(
                    phone=to,
                    defaults={'name': to}
                )

                conversation = Conversation.objects.filter(
                    customer=customer,
                    platform=platform
                ).order_by('-updated_at').first()

                if conversation is None:
                    conversation = Conversation.objects.create(
                        customer=customer,
                        platform=platform,
                        status='open'
                    )

            # FIRST SUCCESSFUL STAFF REPLY: auto-assign
            if role == 'staff' and conversation.assigned_to_id is None:
                conversation.assigned_to = request.user

            if conversation.status == 'closed':
                conversation.status = 'open'

            conversation.save()

            message_id = result['messages'][0]['id']

            Message.objects.create(
                conversation=conversation,
                message_type='outgoing',
                content_type='text' if message else 'template',
                content=message if message else '[WhatsApp template: hello_world]',
                external_message_id=message_id,
                status='sent',
                created_by=request.user
            )

            return Response({
                'message': 'WhatsApp message sent and saved successfully',
                'data': result
            }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAdmin])
def whatsapp_health_check(request):
    import requests
    from django.conf import settings

    token = getattr(settings, 'WHATSAPP_ACCESS_TOKEN', '')
    phone_id = getattr(settings, 'WHATSAPP_PHONE_NUMBER_ID', '')
    webhook_token = getattr(
        settings, 'WHATSAPP_WEBHOOK_VERIFY_TOKEN', ''
    )

    token_exists = bool(token)
    phone_id_exists = bool(phone_id)
    webhook_token_exists = bool(webhook_token)

    result = {
        'platform': 'WhatsApp',
        'access_token_configured': token_exists,
        'phone_number_id_configured': phone_id_exists,
        'webhook_verify_token_configured': webhook_token_exists,
        'configuration_complete': (
            token_exists and phone_id_exists and webhook_token_exists
        ),
        'api_connected': False,
        'status': 'Not Configured',
    }

    if not token_exists or not phone_id_exists:
        return Response(result)

    url = f"https://graph.facebook.com/v26.0/{phone_id}"

    headers = {
        'Authorization': f'Bearer {token}'
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params={
                'fields': 'id,display_phone_number,verified_name'
            },
            timeout=15
        )

        data = response.json()

        if response.ok and data.get('id'):
            result.update({
                'api_connected': True,
                'status': 'Test API Connected',
                'phone_number': data.get('display_phone_number'),
                'verified_name': data.get('verified_name'),
            })
        else:
            result['status'] = 'API Connection Failed'
            result['error'] = data.get('error', {}).get(
                'message', 'Meta API request failed'
            )

    except requests.RequestException as error:
        result['status'] = 'Connection Error'
        result['error'] = str(error)

    return Response(result)




@api_view(['GET', 'POST'])
@permission_classes([])
def whatsapp_webhook_verify(request):

    if request.method == 'GET':
        print("WEBHOOK GET PARAMS:", request.GET.dict(), flush=True)
        print("WEBHOOK GET FULL URL:", request.get_full_path(), flush=True)
        print("WEBHOOK VERIFY TOKEN EXISTS:", bool(settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN), flush=True)
        
        mode = request.GET.get('hub.mode')
        token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')

        if mode == 'subscribe' and token == settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN:
            return HttpResponse(challenge, status=200)

        return HttpResponse('Verification failed', status=403)

    elif request.method == 'POST':

        data = request.data
        print("ACTUAL WEBHOOK DATA:", data, flush=True)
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



                    # Check customer rating reply
                    if message_type == 'text':
                        rating_text = content.strip()

                        if rating_text in ['1', '2', '3', '4', '5']:
                            rating_conversation = Conversation.objects.filter(
                                customer__phone=msg.get('from'),
                                platform__name='WhatsApp',
                                status='closed',
                                rating__isnull=True
                            ).order_by('-resolved_at').first()

                            if rating_conversation:
                                CustomerRating.objects.create(
                                    conversation=rating_conversation,
                                    customer=rating_conversation.customer,
                                    rating=int(rating_text)
                                )

                                print(
                                    'Customer rating saved:',
                                    rating_text,
                                    flush=True
                                )

                                continue

                    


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
                            'is_read': False,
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




@api_view(['GET', 'POST'])
@permission_classes([])
def messenger_webhook(request):

    # Meta Webhook Verification
    if request.method == 'GET':

        verify_token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')

        if verify_token == settings.MESSENGER_WEBHOOK_VERIFY_TOKEN:
            return HttpResponse(challenge)

        return HttpResponse('Verification failed', status=403)

    # Receive Messenger Messages
    if request.method == 'POST':

        print("MESSENGER POST RECEIVED:", request.data)

        payload = request.data
        saved_count = 0
        test_event_count = 0

        # Handle Meta Developer Dashboard Test Events
        for entry in payload.get('entry', []):

            for change in entry.get('changes', []):

                if change.get('field') == 'messages':
                    value = change.get('value', {})

                    if value.get('message', {}).get('mid') == 'test_message_id':
                        test_event_count += 1
                        print("META MESSENGER TEST EVENT RECEIVED")

            # Handle actual Messenger messages
            for event in entry.get('messaging', []):

                sender = event.get('sender', {})
                message = event.get('message', {})

                # Ignore outgoing echo messages
                if message.get('is_echo'):
                    continue

                psid = sender.get('id')
                message_id = message.get('mid')
                text = message.get('text')

                # Only process text messages for now
                if not psid or not message_id or not text:
                    continue

                platform, _ = Platform.objects.get_or_create(
                    name='Messenger'
                )

                customer, _ = Customer.objects.get_or_create(
                    messenger_psid=psid,
                    defaults={
                        'name': 'Messenger User'
                    }
                )

                conversation, _ = Conversation.objects.get_or_create(
                    customer=customer,
                    platform=platform,
                    status='open'
                )

                _, created = Message.objects.get_or_create(
                    external_message_id=message_id,
                    defaults={
                        'conversation': conversation,
                        'message_type': 'incoming',
                        'content_type': 'text',
                        'content': text,
                        'status': 'received',
                        'is_read': False
                    }
                )

                if created:
                    saved_count += 1

        return Response({
            'status': 'success',
            'saved_messages': saved_count,
            'test_events_received': test_event_count
        })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_messenger_api(request):

    psid = request.data.get('psid')
    message = request.data.get('message')
    conversation_id = request.data.get('conversation_id')

    if not conversation_id:
        return Response(
            {'error': 'Conversation ID is required.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            conversation = Conversation.objects.select_for_update().filter(
                pk=conversation_id,
                platform__name='Messenger'
            ).select_related('customer', 'platform').first()

            if not conversation:
                return Response(
                    {'error': 'Messenger conversation not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            role = get_user_role(request.user)

            # Staff can reply only to unassigned or own conversations
            if role == 'staff':

                if (
                    conversation.assigned_to_id is not None
                    and conversation.assigned_to_id != request.user.id
                ):
                    return Response(
                        {'error': 'This conversation is assigned to another staff member.'},
                        status=status.HTTP_403_FORBIDDEN
                    )

                psid = conversation.customer.messenger_psid

            elif not psid:
                psid = conversation.customer.messenger_psid

            if not psid or not message:
                return Response(
                    {'error': 'Customer PSID and message are required.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            result = send_messenger_message(psid, message)

            if 'message_id' not in result:
                return Response(
                    {'error': result.get('error', result)},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Automatically assign first successful Staff reply
            if role == 'staff' and conversation.assigned_to_id is None:
                conversation.assigned_to = request.user

            if conversation.status == 'closed':
                conversation.status = 'open'

            conversation.save()

            Message.objects.create(
                conversation=conversation,
                message_type='outgoing',
                content_type='text',
                content=message,
                external_message_id=result['message_id'],
                status='sent',
                created_by=request.user
            )

            return Response({
                'message': 'Messenger message sent and saved successfully',
                'data': result
            }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )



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
        print("ACTION:", self.action)
        print("PERMISSION:", self.permission_classes)

        if self.action == 'destroy':
            return [IsAdmin()]

        return super().get_permissions()

    def list(self, request, *args, **kwargs):
        print("USERNAME:", request.user.username)
        print("ROLE:", get_user_role(request.user))
        return super().list(request, *args, **kwargs)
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

    # Load current staff availability
    def get(self, request):
        profile = request.user.profile

        if profile.role != 'staff':
            return Response(
                {"error": "Only staff can view their availability."},
                status=status.HTTP_403_FORBIDDEN
            )

        return Response({
            "availability": profile.availability
        })

    # Update staff availability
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


class WorkspaceSettingView(APIView):

    permission_classes = [IsAdmin]

    def get(self, request):
        setting, created = WorkspaceSetting.objects.get_or_create(
            pk=1,
            defaults={'academy_name': 'SS Academy'}
        )

        serializer = WorkspaceSettingSerializer(setting)
        return Response(serializer.data)

    def patch(self, request):
        setting, created = WorkspaceSetting.objects.get_or_create(
            pk=1,
            defaults={'academy_name': 'SS Academy'}
        )

        serializer = WorkspaceSettingSerializer(
            setting,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class MyProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        return Response({
            'id': user.id,
            'username': user.username,
            'full_name': user.get_full_name() or user.username,
            'email': user.email,
            'role': get_user_role(user)
        })

    def patch(self, request):
        user = request.user

        full_name = request.data.get('full_name')
        email = request.data.get('email')

        if full_name is not None:
            full_name = full_name.strip()

            if not full_name:
                return Response(
                    {'error': 'Full name cannot be empty.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            name_parts = full_name.split(' ', 1)
            user.first_name = name_parts[0]
            user.last_name = name_parts[1] if len(name_parts) > 1 else ''

        if email is not None:
            user.email = email.strip()

        user.save()

        return Response({
            'message': 'Profile updated successfully.',
            'id': user.id,
            'username': user.username,
            'full_name': user.get_full_name() or user.username,
            'email': user.email,
            'role': get_user_role(user)
        })


class MyActivityView(APIView):

    permission_classes = [IsAuthenticatedStaff]

    def get(self, request):

        from django.utils.timesince import timesince

        user = request.user

        if get_user_role(user) != 'staff':
            return Response(
                {'error': 'Only staff can view their activity.'},
                status=status.HTTP_403_FORBIDDEN
            )

        today = timezone.localdate()
        now = timezone.now()

        # 1. Today's outgoing replies
        today_replies = Message.objects.filter(
            created_by=user,
            message_type='outgoing',
            created_at__date=today
        )

        replies_sent = today_replies.count()

        # 2. Handled conversations today
        handled_today = today_replies.values(
            'conversation_id'
        ).distinct().count()

        # 3. Resolved conversations today
        resolved_today = Conversation.objects.filter(
            resolved_by=user,
            resolved_at__date=today
        ).count()

        # 4. Average first response time
        incoming_conversations = Message.objects.filter(
            message_type='incoming',
            created_at__date=today
        ).values_list(
            'conversation_id', flat=True
        ).distinct()

        response_times = []

        for conversation_id in incoming_conversations:

            first_incoming = Message.objects.filter(
                conversation_id=conversation_id,
                message_type='incoming'
            ).order_by('created_at').first()

            if not first_incoming:
                continue

            # Only count conversations whose first incoming
            # message arrived today
            if timezone.localtime(
                first_incoming.created_at
            ).date() != today:
                continue

            first_reply = Message.objects.filter(
                conversation_id=conversation_id,
                message_type='outgoing',
                created_at__gte=first_incoming.created_at
            ).order_by('created_at').first()

            if (
                first_reply
                and first_reply.created_by_id == user.id
            ):
                seconds = (
                    first_reply.created_at -
                    first_incoming.created_at
                ).total_seconds()

                response_times.append(seconds)

        if response_times:
            avg_seconds = round(
                sum(response_times) / len(response_times)
            )

            minutes, seconds = divmod(avg_seconds, 60)

            avg_first_response = f'{minutes}m {seconds}s'
        else:
            avg_first_response = 'N/A'

        # 5. Recent outgoing replies
        recent_replies = Message.objects.filter(
            created_by=user,
            message_type='outgoing'
        ).select_related(
            'conversation__customer',
            'conversation__platform'
        ).order_by('-created_at')[:20]

        activities = []

        for msg in recent_replies:

            activities.append({
                'sort_time': msg.created_at,
                'row': [
                    'Replied to customer',
                    msg.conversation.customer.name,
                    msg.conversation.platform.name,
                    (
                        'just now'
                        if (now - msg.created_at).total_seconds() < 60
                        else timesince(msg.created_at, now).replace('\xa0', ' ') + ' ago'
                    ),
                    'Failed' if msg.status == 'failed' else 'Sent'
                ]
            })

        # 6. Recent resolved conversations
        recent_resolved = Conversation.objects.filter(
            resolved_by=user
        ).select_related(
            'customer',
            'platform'
        ).order_by('-resolved_at')[:20]

        for conversation in recent_resolved:

            resolved_time = conversation.resolved_at

            if not resolved_time:
                continue

            activities.append({
                'sort_time': resolved_time,
                'row': [
                    'Resolved conversation',
                    conversation.customer.name,
                    conversation.platform.name,
                    (
                        'just now'
                        if (now - resolved_time).total_seconds() < 60
                        else timesince(resolved_time, now).replace('\xa0', ' ') + ' ago'
                    ),
                    'Resolved'
                ]
            })

        # Latest 10 activities
        activities.sort(
            key=lambda item: item['sort_time'],
            reverse=True
        )

        recent_activity = [
            item['row'] for item in activities[:10]
        ]

        return Response({
            'handled_today': handled_today,
            'resolved_today': resolved_today,
            'resolution_rate': (
                round(resolved_today / handled_today * 100)
                if handled_today else 0
            ),
            'replies_sent': replies_sent,
            'avg_first_response': avg_first_response,
            'activities': recent_activity
        })
