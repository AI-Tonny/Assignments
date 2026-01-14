from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync

from channels.layers import get_channel_layer

from news.models import News

@receiver(post_save, sender=News)
def notify_on_new_news_from_admin(sender, instance, created, **kwargs):
    if not created:
        return

    if not instance.author.is_superuser:
        return

    channel_layer = get_channel_layer()
    message = f"🔥 Breaking News: {instance.title}!"

    async_to_sync(channel_layer.group_send)(
        'global_notifications',
        {
            'type': 'send_notification',
            'type_notification': 'new_news',
            'message': message,
            'sender': sender
        }
    )
