from .entreprise import Entreprise
from .influenceur import Influenceur
from .campagne import Campagne
from .collaboration import Collaboration

# Ceci permet à Django de voir tous les modèles comme s'ils étaient dans un seul fichier
__all__ = ['Entreprise', 'Influenceur', 'Campagne', 'Collaboration']