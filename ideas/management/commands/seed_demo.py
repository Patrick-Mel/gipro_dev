from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from accounts.models import Profile
from ideas.models import Idea


class Command(BaseCommand):
    help = "Crée un superuser, des utilisateurs de démo et quelques idées."

    def handle(self, *args, **options):
        # Superuser
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin1234')
            admin.profile.role = 'admin'
            admin.profile.save()
            self.stdout.write(self.style.SUCCESS("Superuser 'admin' créé (mdp: admin1234)."))
        else:
            self.stdout.write("Superuser 'admin' déjà existant.")

        # Contributeur
        contrib, _ = User.objects.get_or_create(username='contrib', defaults={'email': 'contrib@example.com'})
        if not contrib.has_usable_password():
            contrib.set_password('contrib1234')
            contrib.save()
        contrib.profile.role = 'contributor'
        contrib.profile.save()

        # Reviewer
        reviewer, _ = User.objects.get_or_create(username='reviewer', defaults={'email': 'reviewer@example.com'})
        if not reviewer.has_usable_password():
            reviewer.set_password('reviewer1234')
            reviewer.save()
        reviewer.profile.role = 'reviewer'
        reviewer.profile.save()

        # Idées de démo
        if not Idea.objects.exists():
            Idea.objects.create(title='IA pour tri de documents', description='Prototype de classement automatique.', domain='IA', created_by=contrib)
            Idea.objects.create(title='Portail clients', description='Améliorer l’expérience client.', domain='Web', created_by=contrib)
            Idea.objects.create(title='Automatisation RH', description='Onboarding automatisé.', domain='Process', created_by=contrib)
            self.stdout.write(self.style.SUCCESS('Idées de démo créées.'))
        else:
            self.stdout.write('Des idées existent déjà, aucune nouvelle créée.')

        self.stdout.write(self.style.SUCCESS('Seed terminé.'))

