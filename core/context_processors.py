def unread_counts(request):
    if not request.user.is_authenticated:
        return {}
        
    # Get unread notifications count using the property we added to UserProfile
    unread_count = request.user.unread_notifications_count
    
    # Get recent notifications (both read and unread)
    recent_notifications = request.user.get_recent_notifications(limit=5)
    
    # Temporarily disable unread messages count until migration is applied
    unread_messages_count = 0
    try:
        from .models import Conversation, Message
        user_conversations = Conversation.objects.filter(
            participants=request.user,
            request_status='accepted'
        )
        
        for conversation in user_conversations:
            unread_messages_count += Message.objects.filter(
                conversation=conversation,
                is_read=False
            ).exclude(sender=request.user).count()
    except:
        # Migration not applied yet, use fallback
        unread_messages_count = 0
    
    return {
        'unread_messages_count': unread_messages_count,
        'unread_notifications_count': unread_count,
        'recent_notifications': recent_notifications,
        'has_unread_notifications': unread_count > 0
    }
