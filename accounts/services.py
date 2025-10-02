from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Notification, Profile


class NotificationService:
    """Service pour gérer les notifications (dashboard et email)"""
    
    @staticmethod
    def create_notification(recipient, notification_type, title, message, link=''):
        """Créer une notification dans le dashboard"""
        return Notification.objects.create(
            recipient=recipient,
            type=notification_type,
            title=title,
            message=message,
            link=link
        )
    
    @staticmethod
    def send_email_notification(recipient_email, subject, message):
        """Envoyer une notification par email"""
        try:
            send_mail(
                subject=f"[Gipro] {subject}",
                message=message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@gipro.local'),
                recipient_list=[recipient_email],
                fail_silently=True,
            )
        except Exception:
            pass
    
    @staticmethod
    def notify_idea_created(idea):
        """Notifier la création d'une nouvelle idée"""
        # Notification pour les reviewers et admins
        reviewers = User.objects.filter(
            profile__role__in=['reviewer', 'admin']
        )
        
        for reviewer in reviewers:
            # Notification dashboard
            NotificationService.create_notification(
                recipient=reviewer,
                notification_type=Notification.TYPE_IDEA_CREATED,
                title=f"Nouvelle idée : {idea.title}",
                message=f"Une nouvelle idée a été soumise par {idea.created_by.username}",
                link=reverse('ideas:detail', args=[idea.pk])
            )
            
            # Email
            if reviewer.email:
                NotificationService.send_email_notification(
                    recipient_email=reviewer.email,
                    subject=f"Nouvelle idée soumise: {idea.title}",
                    message=f"""
Titre: {idea.title}
Domaine: {idea.domain or 'Non spécifié'}
Soumise par: {idea.created_by.username}
Description: {idea.description[:200]}...

Consultez l'idée complète sur la plateforme.
                    """.strip()
                )
    
    @staticmethod
    def notify_status_changed(idea, previous_status, new_status, changed_by):
        """Notifier le changement de statut d'une idée"""
        # Notification pour l'auteur
        NotificationService.create_notification(
            recipient=idea.created_by,
            notification_type=Notification.TYPE_STATUS_CHANGED,
            title=f"Statut mis à jour : {idea.title}",
            message=f"Le statut de votre idée est passé de '{previous_status}' à '{new_status}'",
            link=reverse('ideas:detail', args=[idea.pk])
        )
        
        # Email pour l'auteur
        if idea.created_by.email:
            NotificationService.send_email_notification(
                recipient_email=idea.created_by.email,
                subject=f"Statut mis à jour: {idea.title}",
                message=f"""
Votre idée "{idea.title}" a été mise à jour.

Ancien statut: {previous_status}
Nouveau statut: {new_status}
Modifié par: {changed_by.username if changed_by else 'Système'}

Consultez votre idée sur la plateforme pour plus de détails.
                """.strip()
            )
    
    @staticmethod
    def notify_comment_added(comment):
        """Notifier l'ajout d'un commentaire"""
        idea = comment.idea
        
        # Notifier l'auteur de l'idée (sauf si c'est lui qui commente)
        if comment.author != idea.created_by:
            NotificationService.create_notification(
                recipient=idea.created_by,
                notification_type=Notification.TYPE_COMMENT_ADDED,
                title=f"Nouveau commentaire : {idea.title}",
                message=f"{comment.author.username} a ajouté un commentaire sur votre idée",
                link=reverse('ideas:detail', args=[idea.pk])
            )
            
            if idea.created_by.email:
                NotificationService.send_email_notification(
                    recipient_email=idea.created_by.email,
                    subject=f"Nouveau commentaire: {idea.title}",
                    message=f"""
{comment.author.username} a ajouté un commentaire sur votre idée "{idea.title}":

"{comment.content[:200]}..."

Consultez l'idée complète sur la plateforme.
                    """.strip()
                )
        
        # Notifier le reviewer assigné (sauf si c'est lui qui commente)
        if idea.assigned_reviewer and comment.author != idea.assigned_reviewer:
            NotificationService.create_notification(
                recipient=idea.assigned_reviewer,
                notification_type=Notification.TYPE_COMMENT_ADDED,
                title=f"Nouveau commentaire : {idea.title}",
                message=f"{comment.author.username} a ajouté un commentaire sur une idée qui vous est assignée",
                link=reverse('ideas:detail', args=[idea.pk])
            )
    
    @staticmethod
    def get_unread_count(user):
        """Obtenir le nombre de notifications non lues pour un utilisateur"""
        return user.notifications.filter(is_read=False).count()
    
    @staticmethod
    def mark_as_read(notification_id, user):
        """Marquer une notification comme lue"""
        try:
            notification = user.notifications.get(id=notification_id)
            notification.is_read = True
            notification.save()
            return True
        except Notification.DoesNotExist:
            return False