from django.db.models import Q
from click_compra.products.models import Message

def unread_counts(request):
    if request.user.is_authenticated:
        try:
            qs = Message.objects.filter(read=False).exclude(sender=request.user).filter(
                Q(conversation__buyer=request.user) | Q(conversation__seller=request.user)
            )
            return {'unread_count': qs.count()}
        except Exception:
            return {'unread_count': 0}
    return {'unread_count': 0}
