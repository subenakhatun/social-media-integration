from django.db import models
from django.conf import settings
# Create your models here.

# Platform
class Platform(models.Model):
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# Customer
class Customer(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    profile_picture = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    messenger_psid = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        unique=True
    )

    def __str__(self):
        return self.name

<<<<<<< HEAD
=======





>>>>>>> 54b89f3c97c113375e233908435cb123032139dd
class Conversation(models.Model):

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('closed', 'Closed'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='conversations'
    )

    platform = models.ForeignKey(
        Platform,
        on_delete=models.CASCADE,
        related_name='conversations'
    )

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_conversations'
    )

    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_conversations'
    )

    resolved_at = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.customer.name} - {self.platform.name}"
<<<<<<< HEAD
  
class CustomerRating(models.Model):

    conversation = models.OneToOneField(
        Conversation,
        on_delete=models.CASCADE,
        related_name='rating'
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='ratings'
    )

    rating = models.PositiveSmallIntegerField()

    feedback = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.name} - {self.rating}/5"
=======


>>>>>>> 54b89f3c97c113375e233908435cb123032139dd

class Message(models.Model):

    MESSAGE_TYPE_CHOICES = [
        ('incoming', 'Incoming'),
        ('outgoing', 'Outgoing'),
    ]

    MESSAGE_STATUS_CHOICES = [
        ('received', 'Received'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('read', 'Read'),
        ('failed', 'Failed')
    ]

    conversation = models.ForeignKey(Conversation,on_delete=models.CASCADE,related_name='messages')

    message_type = models.CharField(max_length=20,choices=MESSAGE_TYPE_CHOICES)
    content_type = models.CharField(
        max_length=20,
        default='text'
    )
    media_id = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    mime_type = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    caption = models.TextField(
        blank=True,
        null=True
    )


    content = models.TextField()

    external_message_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        unique=True
    )

    status = models.CharField(max_length=20,choices=MESSAGE_STATUS_CHOICES,default='sent')
    is_read = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_messages'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.message_type} - {self.conversation.customer.name}"

# WhatsApp Test Recipients
class WhatsAppTestRecipient(models.Model):

    name = models.CharField(max_length=150)

    phone = models.CharField(
        max_length=20,
        unique=True
    )

    is_verified = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.phone}"

# For User Profile 
class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('staff', 'Staff'),
    ]

    AVAILABILITY_CHOICES = [
        ('online', 'Online'),
        ('offline', 'Offline'),
        ('away', 'Away'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='staff'
    )

    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='offline'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

<<<<<<< HEAD
=======

class CustomerRating(models.Model):

    conversation = models.OneToOneField(
        Conversation,
        on_delete=models.CASCADE,
        related_name='rating'
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='ratings'
    )

    rating = models.PositiveSmallIntegerField()

    feedback = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.name} - {self.rating}/5"



# WhatsApp Test Recipients
class WhatsAppTestRecipient(models.Model):

    name = models.CharField(max_length=150)

    phone = models.CharField(
        max_length=20,
        unique=True
    )

    is_verified = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.phone}"
        
>>>>>>> 54b89f3c97c113375e233908435cb123032139dd
class WorkspaceSetting(models.Model):
    academy_name = models.CharField(
        max_length=150,
        default='SS Academy'
    )

    admin_display_name = models.CharField(
        max_length=150,
        default='Admin'
    )

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.academy_name