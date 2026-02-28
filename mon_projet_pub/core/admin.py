"""from django.contrib import admin
from .models import Entreprise, Influenceur, Campagne, Collaboration"""

from django.contrib import admin
from .models import Influenceur, Entreprise, Campagne, Collaboration
from core.services import finaliser_paiement

"""admin.site.register(Entreprise)
admin.site.register(Influenceur)
admin.site.register(Campagne)
admin.site.register(Collaboration)"""

@admin.register(Influenceur)
class InfluenceurAdmin(admin.ModelAdmin):
    list_display = ('user', 'reseau_principal', 'nombre_abonnes', 'tokens_wallet', 'trust_score')
    list_filter = ('reseau_principal',)
    search_fields = ('user__username', 'bio')
    
    # Sécurité : On empêche la modification directe du wallet depuis l'admin
    # pour forcer l'utilisation du système de transaction.
    readonly_fields = ('tokens_wallet',) 
    
    # On laisse 'trust_score' modifiable pour l'arbitrage humain
    fieldsets = (
        ("Informations Utilisateur", {'fields': ('user', 'bio', 'trust_score')}),
        ("Statistiques & Tarifs", {'fields': ('reseau_principal', 'nombre_abonnes', 'tarif_indicatif')}),
        ("Portefeuille (Lecture seule)", {'fields': ('tokens_wallet',)}),
    )

@admin.register(Collaboration)
class CollaborationAdmin(admin.ModelAdmin):
    list_display = ('influenceur', 'campagne', 'statut', 'montant_tokens', 'date_creation')
    list_filter = ('statut', 'date_creation')
    search_fields = ('influenceur__user__username', 'campagne__titre')
    
    # Actions personnalisées pour l'arbitrage
    actions = ['resoudre_litige_valider', 'resoudre_litige_annuler']

    def resoudre_litige_valider(self, request, queryset):
        # Logique pour valider manuellement après litige
        queryset.update(statut='VALIDE')
    resoudre_litige_valider.short_description = "Arbitrage : Valider la preuve (Litige résolu)"

    def resoudre_litige_annuler(self, request, queryset):
        # Logique pour annuler une collaboration litigieuse
        queryset.update(statut='RESERVE') # Ou un statut 'ANNULE'
    resoudre_litige_annuler.short_description = "Arbitrage : Rejeter la preuve"

    actions = ['declencher_paiement']

    def declencher_paiement(self, request, queryset):
        for collab in queryset:
            finaliser_paiement(collab.id)
        self.message_user(request, "Paiements effectués avec succès.")




