from django.urls import path
from . import views

app_name = 'ideas'

urlpatterns = [
    path('', views.IdeaListView.as_view(), name='list'),
    path('nouvelle/', views.IdeaCreateView.as_view(), name='create'),
    path('<int:pk>/', views.IdeaDetailView.as_view(), name='detail'),
    path('<int:pk>/commentaire/', views.idea_add_comment, name='add_comment'),
    path('<int:pk>/statut/<str:new_status>/', views.idea_change_status, name='change_status'),
    path('export/csv/', views.export_ideas_csv, name='export_csv'),
]


