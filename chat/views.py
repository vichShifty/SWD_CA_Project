
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from django.utils import timezone

from marketplace.models import Product
from .models import Conversation, Message
from .forms import MessageForm


@login_required
@require_POST
def start_conversation(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        status='APPROVED'
    )

    if product.seller == request.user:
        messages.error(request, "You cannot message yourself.")
        return redirect('product_detail', product_id=product.id)

    conversation, created = Conversation.objects.get_or_create(
        product=product,
        buyer=request.user,
        defaults={'seller': product.seller}
    )

    if not created and conversation.seller != product.seller:
        messages.error(request, "This conversation is no longer available.")
        return redirect('product_detail', product_id=product.id)

    return redirect('conversation_detail', conversation_id=conversation.id)


@login_required
def conversation_list(request):

    conversations = Conversation.objects.filter(
        buyer=request.user
    ) | Conversation.objects.filter(
        seller=request.user
    )

    conversations = conversations.select_related(
        'product', 'buyer', 'seller'
    ).order_by('-updated_at')

    return render(
        request,
        'chat/conversation_list.html',
        {'conversations': conversations}
    )


@login_required
def conversation_detail(request, conversation_id):

    conversation = get_object_or_404(
        Conversation.objects.select_related(
            'product', 'buyer', 'seller'
        ),
        id=conversation_id
    )

    if request.user not in [conversation.buyer, conversation.seller]:
        messages.error(request, "You cannot access this conversation.")
        return redirect('conversation_list')

    message_form = MessageForm()

    if request.method == 'POST':
        message_form = MessageForm(request.POST)

        if message_form.is_valid():
            with transaction.atomic():
                new_message = message_form.save(commit=False)
                new_message.conversation = conversation
                new_message.sender = request.user
                new_message.save()

                conversation.updated_at = timezone.now()
                conversation.save(update_fields=['updated_at'])

            return redirect(
                'conversation_detail',
                conversation_id=conversation.id
            )

    conversation_messages = conversation.messages.select_related(
        'sender'
    ).all()

    return render(
        request,
        'chat/conversation_detail.html',
        {
            'conversation': conversation,
            'conversation_messages': conversation_messages,
            'message_form': message_form,
        }
    )
