from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta

from .forms import SignupForm, ProfileForm
from .models import Profile
from ideas.models import Idea


def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Compte créé avec succès. Bienvenue !")
            return redirect('home')
    else:
        form = SignupForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour.")
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'registration/profile.html', { 'form': form })


@login_required
def dashboard(request):
    """Dashboard personnalisé selon le rôle de l'utilisateur"""
    user_role = getattr(request.user.profile, 'role', 'contributor')
    
    # Statistiques de base
    if user_role == 'contributor':
        # Contributeur : ses propres idées
        ideas_qs = Idea.objects.filter(created_by=request.user)
    else:
        # Reviewer/Admin : toutes les idées
        ideas_qs = Idea.objects.all()
    
    # Statistiques générales
    stats = {
        'total': ideas_qs.count(),
        'submitted': ideas_qs.filter(status=Idea.STATUS_SUBMITTED).count(),
        'in_review': ideas_qs.filter(status=Idea.STATUS_REVIEW).count(),
        'approved': ideas_qs.filter(status=Idea.STATUS_APPROVED).count(),
        'rejected': ideas_qs.filter(status=Idea.STATUS_REJECTED).count(),
        'contracted': ideas_qs.filter(status=Idea.STATUS_CONTRACTED).count(),
    }
    
    # Idées récentes
    recent_ideas = ideas_qs.order_by('-updated_at')[:8]
    
    # Statistiques spécifiques au rôle
    role_stats = {}
    if user_role in ['reviewer', 'admin']:
        # Idées assignées au reviewer
        assigned_ideas = Idea.objects.filter(assigned_reviewer=request.user)
        role_stats['assigned_total'] = assigned_ideas.count()
        role_stats['assigned_pending'] = assigned_ideas.filter(
            status__in=[Idea.STATUS_SUBMITTED, Idea.STATUS_REVIEW]
        ).count()
        
        # Activité récente (7 derniers jours)
        week_ago = timezone.now() - timedelta(days=7)
        role_stats['recent_activity'] = Idea.objects.filter(
            updated_at__gte=week_ago
        ).count()
    
    context = {
        'user_role': user_role,
        'stats': stats,
        'recent_ideas': recent_ideas,
        'role_stats': role_stats,
    }
    
    return render(request, 'accounts/dashboard.html', context)


@login_required
def notifications(request):
    """Afficher toutes les notifications de l'utilisateur"""
    notifications = request.user.notifications.all()[:50]  # Limiter à 50
    
    # Marquer comme lues si demandé
    if request.method == 'POST' and 'mark_all_read' in request.POST:
        request.user.notifications.filter(is_read=False).update(is_read=True)
        messages.success(request, "Toutes les notifications ont été marquées comme lues.")
        return redirect('accounts:notifications')
    
    context = {
        'notifications': notifications,
        'unread_count': request.user.notifications.filter(is_read=False).count(),
    }
    
    return render(request, 'accounts/notifications.html', context)


@login_required
def mark_notification_read(request, notification_id):
    """Marquer une notification comme lue"""
    if request.method == 'POST':
        success = NotificationService.mark_as_read(notification_id, request.user)
        if success:
            messages.success(request, "Notification marquée comme lue.")
        else:
            messages.error(request, "Notification introuvable.")
    
    return redirect('accounts:notifications')

from django.shortcuts import render

# Create your views here.
