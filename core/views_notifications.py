from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from .models import Notification

class NotificationListView(LoginRequiredMixin, ListView):
    model = Notification
    template_name = 'notifications/notifications.html'
    context_object_name = 'notifications'
    paginate_by = 15
    
    def get_queryset(self):
        return Notification.objects.filter(
            recipient=self.request.user
        ).select_related('recipient').order_by('-created_at')

@login_required
def mark_notification_read(request, notification_id=None):
    """Mark a specific notification or all notifications as read"""
    if notification_id:
        notification = Notification.objects.filter(
            id=notification_id,
            recipient=request.user
        ).first()
        if notification:
            notification.mark_as_read()
            messages.success(request, 'Notification marked as read.')
    else:
        # Mark all as read
        updated = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
        messages.success(request, f'Marked {updated} notifications as read.')
    
    return redirect('notifications')

@login_required
def clear_notifications(request):
    """Clear all read notifications"""
    deleted, _ = Notification.objects.filter(
        recipient=request.user,
        is_read=True
    ).delete()
    
    messages.success(request, f'Cleared {deleted} notifications.')
    return redirect('notifications')
