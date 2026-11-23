from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Platform, Customer, Conversation, Message


@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone', 'email', 'created_at')
    search_fields = ('name', 'phone', 'email')


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'platform', 'status', 'created_at')
    list_filter = ('platform', 'status')
    search_fields = ('customer__name',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'message_type', 'status', 'created_at')
    list_filter = ('message_type', 'status')
    search_fields = ('content',)