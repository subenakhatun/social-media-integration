
from rest_framework import serializers
from .models import Platform, Customer, Conversation, Message


class PlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = Platform
        fields = '__all__'


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'


class ConversationSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source='customer.name',
        read_only=True
    )

    platform_name = serializers.CharField(
        source='platform.name',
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
            'platform',
            'platform_name',
            'status',
            'created_at',
            'updated_at',
            'messages',
        ]
