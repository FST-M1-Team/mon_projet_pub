from django.db import transaction
from .models import Collaboration

@transaction.atomic
def finaliser_paiement(collaboration_id):
    """
    Logique métier pour transférer les tokens du séquestre vers le wallet de l'influenceur.
    """
    collab = Collaboration.objects.select_for_update().get(id=collaboration_id)
    
    if collab.statut == 'VALIDE':
        influenceur = collab.influenceur
        # Transfert des fonds
        influenceur.tokens_wallet += collab.montant_tokens
        influenceur.save()
        
        # Mise à jour du statut
        collab.statut = 'PAYE'
        collab.save()
        return True
    return False
