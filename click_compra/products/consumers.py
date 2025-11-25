import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Conversation, Message
from django.contrib.auth import get_user_model
from django.core.mail import send_mail

User = get_user_model()

class ConversationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conv_id = self.scope['url_route']['kwargs']['conv_id']
        self.group_name = f'conversation_{self.conv_id}'

        # join group
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        # leave group
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        text = data.get('text')
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            return

        # create message in db
        msg = await database_sync_to_async(self.create_message)(user.id, int(self.conv_id), text)

        # send message to group
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'chat.message',
                'sender': user.username,
                'text': text,
                'created_at': msg.created_at.isoformat(),
            }
        )

        # send email notification to the other participant
        try:
            await database_sync_to_async(self.send_notification_email)(msg.id)
        except Exception:
            pass

    async def chat_message(self, event):
        # called for group messages
        await self.send(text_data=json.dumps({
            'sender': event['sender'],
            'text': event['text'],
            'created_at': event['created_at'],
        }))

    def create_message(self, user_id, conv_id, text):
        # synchronous DB operation
        user = User.objects.get(id=user_id)
        conv = Conversation.objects.get(id=conv_id)
        msg = Message.objects.create(conversation=conv, sender=user, text=text)
        # update conversation updated_at
        conv.save()
        return msg

    def send_notification_email(self, msg_id):
        # synchronous: send mail to other participant
        msg = Message.objects.select_related('conversation__product', 'conversation__seller', 'conversation__buyer').get(id=msg_id)
        conv = msg.conversation
        # determine recipient (other user)
        recipient = conv.seller if msg.sender_id == conv.buyer_id else conv.buyer
        subject = f"Nuevo mensaje sobre {conv.product.nombre}"
        body = f"Tienes un nuevo mensaje de {msg.sender.username}:\n\n{msg.text}\n\nIngresa a tus conversaciones: http://127.0.0.1:8000/conversations/"
        if recipient.email:
            send_mail(subject, body, 'no-reply@clickcompra.local', [recipient.email], fail_silently=True)
