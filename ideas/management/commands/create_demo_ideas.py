from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from ideas.models import Idea, IdeaComment
from accounts.services import NotificationService


class Command(BaseCommand):
    help = 'Créer des idées de démonstration'

    def handle(self, *args, **options):
        # Récupérer les utilisateurs
        try:
            admin = User.objects.get(username='admin')
            reviewer = User.objects.get(username='reviewer')
            contributeur = User.objects.get(username='contributeur')
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('Veuillez d\'abord créer les utilisateurs de démonstration avec: python manage.py create_demo_users'))
            return

        # Créer des idées de démonstration
        ideas_data = [
            {
                'title': 'Application mobile de gestion des tâches',
                'description': 'Développer une application mobile innovante pour la gestion des tâches quotidiennes avec synchronisation cloud et interface intuitive.',
                'domain': 'Technologie',
                'objectives': 'Améliorer la productivité des utilisateurs, offrir une expérience utilisateur exceptionnelle, intégrer des fonctionnalités d\'IA pour la priorisation automatique.',
                'status': 'submitted',
                'created_by': contributeur,
                'assigned_reviewer': reviewer,
            },
            {
                'title': 'Plateforme de formation en ligne',
                'description': 'Créer une plateforme d\'apprentissage en ligne avec des cours interactifs, des quiz et un système de certification.',
                'domain': 'Éducation',
                'objectives': 'Démocratiser l\'accès à la formation, proposer des parcours personnalisés, intégrer des outils de collaboration.',
                'status': 'in_review',
                'created_by': contributeur,
                'assigned_reviewer': reviewer,
            },
            {
                'title': 'Système de gestion énergétique intelligent',
                'description': 'Développer un système IoT pour optimiser la consommation énergétique des bâtiments avec des capteurs intelligents.',
                'domain': 'Environnement',
                'objectives': 'Réduire la consommation énergétique de 30%, automatiser la gestion des équipements, fournir des rapports détaillés.',
                'status': 'approved',
                'created_by': admin,
                'assigned_reviewer': reviewer,
            },
            {
                'title': 'Marketplace pour produits locaux',
                'description': 'Créer une plateforme e-commerce dédiée aux producteurs locaux avec système de livraison et paiement intégré.',
                'domain': 'Commerce',
                'objectives': 'Soutenir l\'économie locale, réduire l\'empreinte carbone, faciliter les échanges producteur-consommateur.',
                'status': 'contracted',
                'created_by': contributeur,
                'assigned_reviewer': reviewer,
            },
            {
                'title': 'Assistant virtuel pour personnes âgées',
                'description': 'Développer un assistant vocal intelligent pour aider les personnes âgées dans leurs tâches quotidiennes.',
                'domain': 'Santé',
                'objectives': 'Améliorer l\'autonomie des seniors, faciliter l\'accès aux services, assurer une surveillance discrète.',
                'status': 'rejected',
                'created_by': contributeur,
                'assigned_reviewer': reviewer,
            },
        ]

        for idea_data in ideas_data:
            idea, created = Idea.objects.get_or_create(
                title=idea_data['title'],
                defaults=idea_data
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Idée créée: {idea.title}'))
                
                # Ajouter quelques commentaires
                if idea.status in ['in_review', 'approved', 'contracted']:
                    comment = IdeaComment.objects.create(
                        idea=idea,
                        author=reviewer,
                        content=f'Excellente proposition ! Cette idée présente un fort potentiel d\'innovation.'
                    )
                    
                if idea.status in ['approved', 'contracted']:
                    comment = IdeaComment.objects.create(
                        idea=idea,
                        author=admin,
                        content=f'Projet validé. Nous pouvons procéder à la phase suivante.'
                    )

        self.stdout.write(self.style.SUCCESS('Idées de démonstration créées avec succès!'))
