from .models import Notification


def notifications(request):
    """Context processor pour les notifications"""
    if request.user.is_authenticated:
        unread_notifications = request.user.notifications.filter(is_read=False)
        recent_notifications = request.user.notifications.all()[:5]
        
        return {
            'unread_notifications_count': unread_notifications.count(),
            'recent_notifications': recent_notifications,
        }
    
    return {
        'unread_notifications_count': 0,
        'recent_notifications': [],
    }