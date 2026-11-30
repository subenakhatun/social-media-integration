from rest_framework import serializers
from django.contrib.auth.models import User

from .models import (
    Platform,
    Customer,
    Conversation,
    Message,
    UserProfile,
    CustomerRating,
    WhatsAppTestRecipient,
    WorkspaceSetting
)


class PlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = Platform
        fields = '__all__'


class CustomerSerializer(serializers.ModelSerializer):
    conversation_count = serializers.IntegerField(read_only=True)
    total_messages = serializers.IntegerField(read_only=True)

    class Meta:
        model = Customer
        fields = '__all__'


class MessageSerializer(serializers.ModelSerializer):

    created_by_name = serializers.CharField(
        source='created_by.username',
        read_only=True
    )

    class Meta:
        model = Message
        fields = '__all__'


class ConversationSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source='customer.name',
        read_only=True
    )
    customer_phone = serializers.CharField(
        source='customer.phone',
        read_only=True
    )
    platform_name = serializers.CharField(
        source='platform.name',
        read_only=True
    )
    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        allow_null=True
    )

    assigned_to_name = serializers.CharField(
        source='assigned_to.username',
        read_only=True
    )

    resolved_by = serializers.PrimaryKeyRelatedField(
        read_only=True
    )

    resolved_by_name = serializers.CharField(
        source='resolved_by.username',
        read_only=True
    )

    resolved_at = serializers.DateTimeField(
        read_only=True
    )

    messages = MessageSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Conversation
        fields = [
            'id',
            'customer',
            'customer_name',
            'customer_phone',
            'platform',
            'platform_name',
            'assigned_to',
            'assigned_to_name',
            'resolved_by',
            'resolved_by_name',
            'resolved_at',
            'status',
            'created_at',
            'updated_at',
            'messages',
            
        ]


class UserProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(source='user.username')

    email = serializers.EmailField(
        source='user.email',
        required=False,
        allow_blank=True
    )

    password = serializers.CharField(
        write_only=True,
        required=False
    )
    availability = serializers.CharField(read_only=True)
    role = serializers.ChoiceField(
        choices=[
            ('staff', 'Staff'),
            ('manager', 'Manager'),
        ]
    )

    class Meta:
        model = UserProfile
        fields = [
            'id',
            'user',
            'username',
            'email',
            'password',
            'availability',
            'role',
            'created_at',
        ]
        read_only_fields = ['id', 'user', 'created_at']

    def validate_role(self, value):
        request = self.context.get('request')

        if request.user.profile.role == 'manager' and value != 'staff':
            raise serializers.ValidationError(
                "Manager can only create Staff members."
            )

        return value

    def create(self, validated_data):
        user_data = validated_data.pop('user', {})
        password = validated_data.pop('password', None)

        if not password:
            raise serializers.ValidationError({
                'password': 'Password is required.'
            })

        username = user_data.get('username')

        if not username:
            raise serializers.ValidationError({
                'username': 'Username is required.'
            })

        user = User.objects.create_user(
            username=username,
            email=user_data.get('email', ''),
            password=password
        )

        profile = user.profile
        profile.role = validated_data.get('role', 'staff')
        profile.save()

        return profile

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})

        user = instance.user

        if 'username' in user_data:
            user.username = user_data['username']

        if 'email' in user_data:
            user.email = user_data['email']

        if 'password' in validated_data:
            user.set_password(validated_data.pop('password'))

        user.save()

        instance.role = validated_data.get('role', instance.role)
        instance.save()

        return instance


class CustomerRatingSerializer(serializers.ModelSerializer):

    class Meta:
        model = CustomerRating
        fields = [
            'id',
            'conversation',
            'customer',
            'rating',
            'feedback',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class WhatsAppTestRecipientSerializer(serializers.ModelSerializer):

    class Meta:
        model = WhatsAppTestRecipient
        fields = [
            'id',
            'name',
            'phone',
            'is_verified',
            'is_active',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class WorkspaceSettingSerializer(serializers.ModelSerializer):

    class Meta:
        model = WorkspaceSetting
        fields = [
            'id',
            'academy_name',
            'admin_display_name',
            'updated_at'
        ]
        read_only_fields = ['id', 'updated_at']