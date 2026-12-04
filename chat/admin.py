from django.contrib import admin
from .models import Conversation, Message
#--
@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = (
        'id', 
        'product', 
        'buyer', 
        'seller', 
        'created_at'
    )
    search_fields = (
        'buyer__username',
        'seller__username',
        'product__title'
    )

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        'conversation', 
        'sender', 
        'created_at'
    )
    search_fields = (
        'sender__username',
        'content'
    )