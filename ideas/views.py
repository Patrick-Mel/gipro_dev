from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView, DetailView, CreateView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse

from .models import Idea, IdeaStatusHistory
from .forms import IdeaForm, IdeaCommentForm
from accounts.models import Profile
from accounts.utils import role_required


def user_role(user):
    return getattr(getattr(user, 'profile', None), 'role', 'contributor')


@method_decorator(login_required, name='dispatch')
class IdeaListView(ListView):
    model = Idea
    paginate_by = 10
    template_name = 'ideas/idea_list.html'

    def get_queryset(self):
        qs = super().get_queryset().order_by('-created_at')
        role = user_role(self.request.user)
        if role == 'contributor':
            return qs.filter(created_by=self.request.user)
        # Filtres
        status = self.request.GET.get('status')
        domain = self.request.GET.get('domain')
        q = self.request.GET.get('q')
        if status:
            qs = qs.filter(status=status)
        if domain:
            qs = qs.filter(domain__icontains=domain)
        if q:
            qs = qs.filter(title__icontains=q) | qs.filter(description__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['filters'] = {
            'status': self.request.GET.get('status', ''),
            'domain': self.request.GET.get('domain', ''),
            'q': self.request.GET.get('q', ''),
        }
        ctx['status_choices'] = Idea.STATUS_CHOICES
        return ctx


@method_decorator(login_required, name='dispatch')
class IdeaDetailView(DetailView):
    model = Idea
    template_name = 'ideas/idea_detail.html'


@method_decorator(login_required, name='dispatch')
class IdeaCreateView(CreateView):
    model = Idea
    form_class = IdeaForm
    template_name = 'ideas/idea_form.html'
    success_url = reverse_lazy('ideas:list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        # Auto-assign a reviewer if available
        reviewer_user = (Profile.objects
                         .filter(role='reviewer')
                         .select_related('user')
                         .order_by('user__date_joined')
                         .values_list('user', flat=True)
                         .first())
        if reviewer_user:
            form.instance.assigned_reviewer_id = reviewer_user

        response = super().form_valid(form)
        files = self.request.FILES.getlist('attachments')
        if files:
            from .models import IdeaAttachment
            for f in files:
                IdeaAttachment.objects.create(idea=self.object, file=f)
        # Notifications email (console backend en dev)
        try:
            recipients = [self.request.user.email]
            if self.object.assigned_reviewer and self.object.assigned_reviewer.email:
                recipients.append(self.object.assigned_reviewer.email)
            send_mail(
                subject=f"[Gipro] Nouvelle idée soumise: {self.object.title}",
                message=(
                    f"Titre: {self.object.title}\n"
                    f"Domaine: {self.object.domain}\n"
                    f"Soumise par: {self.request.user.username}\n"
                ),
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@gipro.local'),
                recipient_list=[r for r in recipients if r],
                fail_silently=True,
            )
        except Exception:
            pass
        messages.success(self.request, "Idée soumise avec succès.")
        return response


@login_required
def idea_add_comment(request, pk):
    idea = get_object_or_404(Idea, pk=pk)
    if request.method == 'POST':
        form = IdeaCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.idea = idea
            comment.author = request.user
            comment.save()
            messages.success(request, "Commentaire ajouté.")
            return redirect('ideas:detail', pk=idea.pk)
    return redirect('ideas:detail', pk=idea.pk)


@role_required('reviewer', 'admin')
def idea_change_status(request, pk, new_status):
    idea = get_object_or_404(Idea, pk=pk)
    previous = idea.status
    idea.status = new_status
    idea.save()
    IdeaStatusHistory.objects.create(
        idea=idea,
        previous_status=previous,
        new_status=new_status,
        changed_by=request.user,
    )
    # Email de notification
    try:
        recipients = []
        if idea.created_by.email:
            recipients.append(idea.created_by.email)
        if idea.assigned_reviewer and idea.assigned_reviewer.email:
            recipients.append(idea.assigned_reviewer.email)
        send_mail(
            subject=f"[Gipro] Statut mis à jour: {idea.title}",
            message=f"Statut: {previous} -> {new_status}",
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@gipro.local'),
            recipient_list=[r for r in recipients if r],
            fail_silently=True,
        )
    except Exception:
        pass
    messages.success(request, "Statut mis à jour.")
    return redirect('ideas:detail', pk=idea.pk)


def home_with_stats(request):
    stats = {
        'submitted': Idea.objects.filter(status=Idea.STATUS_SUBMITTED).count(),
        'in_review': Idea.objects.filter(status=Idea.STATUS_REVIEW).count(),
        'approved': Idea.objects.filter(status=Idea.STATUS_APPROVED).count(),
        'rejected': Idea.objects.filter(status=Idea.STATUS_REJECTED).count(),
        'contracted': Idea.objects.filter(status=Idea.STATUS_CONTRACTED).count(),
    }
    latest = Idea.objects.order_by('-created_at')[:5]
    return render(request, 'home.html', {'stats': stats, 'latest_ideas': latest})


@login_required
def dashboard(request):
    role = user_role(request.user)
    qs = Idea.objects.all()
    if role == 'contributor':
        qs = qs.filter(created_by=request.user)
    context = {
        'role': role,
        'total': qs.count(),
        'submitted': qs.filter(status=Idea.STATUS_SUBMITTED).count(),
        'in_review': qs.filter(status=Idea.STATUS_REVIEW).count(),
        'approved': qs.filter(status=Idea.STATUS_APPROVED).count(),
        'rejected': qs.filter(status=Idea.STATUS_REJECTED).count(),
        'contracted': qs.filter(status=Idea.STATUS_CONTRACTED).count(),
        'recent': qs.order_by('-updated_at')[:8],
    }
    return render(request, 'dashboard.html', context)


@role_required('reviewer', 'admin')
def export_ideas_csv(request):
    import csv
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="gipro_idees.csv"'
    writer = csv.writer(response)
    writer.writerow(['Titre', 'Domaine', 'Statut', 'Auteur', 'Assigné', 'Créée', 'MAJ'])
    for i in Idea.objects.all().order_by('-created_at'):
        writer.writerow([i.title, i.domain, i.get_status_display(), i.created_by.username, getattr(i.assigned_reviewer, 'username', ''), i.created_at, i.updated_at])
    return response

# Create your views here.
