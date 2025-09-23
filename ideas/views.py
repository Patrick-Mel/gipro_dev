from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView, DetailView, CreateView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator

from .models import Idea, IdeaStatusHistory
from .forms import IdeaForm, IdeaCommentForm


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
        return qs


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
        messages.success(self.request, "Idée soumise avec succès.")
        return super().form_valid(form)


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


@login_required
def idea_change_status(request, pk, new_status):
    idea = get_object_or_404(Idea, pk=pk)
    role = user_role(request.user)
    # Permissions simples: reviewer/admin peut passer à in_review/approved/rejected/contracted
    if role not in ['reviewer', 'admin']:
        messages.error(request, "Vous n'avez pas la permission de changer le statut.")
        return redirect('ideas:detail', pk=idea.pk)
    previous = idea.status
    idea.status = new_status
    idea.save()
    IdeaStatusHistory.objects.create(
        idea=idea,
        previous_status=previous,
        new_status=new_status,
        changed_by=request.user,
    )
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

# Create your views here.
