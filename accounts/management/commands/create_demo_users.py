from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import Profile


class Command(BaseCommand):
    help = 'Créer des utilisateurs de démonstration avec différents rôles'

    def handle(self, *args, **options):
        # Créer un admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@gipro.local',
                'first_name': 'Admin',
                'last_name': 'Gipro',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'Utilisateur admin créé: admin/admin123'))
        
        # Créer ou mettre à jour le profil
        profile, profile_created = Profile.objects.get_or_create(
            user=admin_user,
            defaults={'role': 'admin'}
        )
        if not profile_created and profile.role != 'admin':
            profile.role = 'admin'
            profile.save()
            self.stdout.write(self.style.SUCCESS(f'Profil admin mis à jour'))
        
        # Créer un reviewer
        reviewer_user, created = User.objects.get_or_create(
            username='reviewer',
            defaults={
                'email': 'reviewer@gipro.local',
                'first_name': 'Marie',
                'last_name': 'Reviewer',
            }
        )
        if created:
            reviewer_user.set_password('reviewer123')
            reviewer_user.save()
            self.stdout.write(self.style.SUCCESS(f'Utilisateur reviewer créé: reviewer/reviewer123'))
        
        # Créer ou mettre à jour le profil
        profile, profile_created = Profile.objects.get_or_create(
            user=reviewer_user,
            defaults={'role': 'reviewer'}
        )
        if not profile_created and profile.role != 'reviewer':
            profile.role = 'reviewer'
            profile.save()
            self.stdout.write(self.style.SUCCESS(f'Profil reviewer mis à jour'))
        
        # Créer un contributeur
        contributor_user, created = User.objects.get_or_create(
            username='contributeur',
            defaults={
                'email': 'contributeur@gipro.local',
                'first_name': 'Jean',
                'last_name': 'Contributeur',
            }
        )
        if created:
            contributor_user.set_password('contributeur123')
            contributor_user.save()
            self.stdout.write(self.style.SUCCESS(f'Utilisateur contributeur créé: contributeur/contributeur123'))
        
        # Créer ou mettre à jour le profil
        profile, profile_created = Profile.objects.get_or_create(
            user=contributor_user,
            defaults={'role': 'contributor'}
        )
        if not profile_created and profile.role != 'contributor':
            profile.role = 'contributor'
            profile.save()
            self.stdout.write(self.style.SUCCESS(f'Profil contributeur mis à jour'))
        
        self.stdout.write(self.style.SUCCESS('Utilisateurs de démonstration créés avec succès!'))