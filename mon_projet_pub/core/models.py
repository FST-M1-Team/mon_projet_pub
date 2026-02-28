from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import transaction
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
 
# 1. Le profil de l'Influenceur
class Influenceur(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    reseau_principal = models.CharField(max_length=50, choices=[('INSTAGRAM', 'Instagram'), ('TIKTOK', 'TikTok'), ('YOUTUBE', 'YouTube')])
    nombre_abonnes = models.PositiveIntegerField(default=0)
    tarif_indicatif = models.DecimalField(max_digits=10, decimal_places=2, help_text="Prix moyen par post")
    tokens_wallet = models.PositiveIntegerField(default=0, help_text="Gains réels accumulés")
    tokens_disponibles = models.PositiveIntegerField(default=0) 
    tokens_en_attente = models.PositiveIntegerField(default=0) # Pour le "gelé" côté influenceur
    trust_score = models.FloatField(default=5.0)
    tokens_wallet = models.PositiveIntegerField(default=0)
    trust_score = models.FloatField(
        default=5.0, 
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )
    is_premium = models.BooleanField(default=False)
    def __str__(self):
        return self.user.username
  
# 2. Le profil de l'Entreprise 
class Entreprise(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nom_societe = models.CharField(max_length=100)
    secteur = models.CharField(max_length=100)
    site_web = models.URLField(blank=True)
    solde_tokens = models.PositiveIntegerField(default=0)
    reserve_tokens = models.PositiveIntegerField(default=0)
    def __str__(self):
        return self.nom_societe
  
# 3. La Campagne Publicitaire
class Campagne(models.Model):
    STATUTS = [('OUVERT', 'Ouvert'), ('EN_COURS', 'En cours'), ('TERMINE', 'Terminé')]
    
    titre = models.CharField(max_length=200)
    description = models.TextField()
    budget_total = models.DecimalField(max_digits=12, decimal_places=2)
    date_debut = models.DateField()
    date_fin = models.DateField()
    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='campagnes')
    statut = models.CharField(max_length=20, choices=STATUTS, default='OUVERT')

    def __str__(self):
        return self.titre

class Collaboration(models.Model):
    STATUTS = [
        ('RESERVE', 'Budget Gelé (Escrow)'),# État initial dès sélection
        ('VALIDE', 'Preuve Approuvée'), # Après dépôt URL et vérification
        ('PAYE', 'Tokens Transférés'),
        ('LITIGE', 'Arbitrage en cours')
    ]

    campagne = models.ForeignKey('Campagne', on_delete=models.CASCADE)
    influenceur = models.ForeignKey('Influenceur', on_delete=models.CASCADE)
    # CHAMPS POUR LE SYSTÈME DE TOKENS
    url_preuve = models.URLField(blank=True, null=True)
    montant_tokens = models.PositiveIntegerField()
    statut = models.CharField(max_length=20, choices=STATUTS, default='RESERVE')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_paiement = models.DateTimeField(null=True, blank=True)
    montant_brut = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    commission_prelevee = models.DecimalField(max_digits=5, decimal_places=2, default=15.0) # Section 5: 10-15%
    @property
    def montant_net_influenceur(self):
        """Calcule le gain réel de l'influenceur après commission."""
        return int(self.montant_brut * (1 - (self.commission_prelevee / 100)))
 # Pour la conformité "Transactions ACID" 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.influenceur.user.username} sur {self.campagne.titre}"
def valider_prestation(collaboration_id):
    with transaction.atomic(): # Garantit l'intégrité ACID (PostgreSQL)
        collab = Collaboration.objects.select_for_update().get(id=collaboration_id)
        if collab.statut == 'VALIDE':
            influenceur = collab.influenceur
            # Transfert immédiat
            influenceur.tokens_disponibles += collab.montant_tokens
            influenceur.save()
            # Mise à jour du trust score 
            # Logique simplifiée : +0.1 par mission réussie
            influenceur.trust_score = min(5.0, influenceur.trust_score + 0.1)
            influenceur.save()


    
 

