from django.shortcuts import render, get_object_or_404, redirect
from .models import Entreprise, Influenceur, Collaboration 
from django.contrib import messages
from django.db import transaction

# 1. ACCUEIL
def index(request):
    context = {
        'entreprises': Entreprise.objects.all(),
        'influenceurs': Influenceur.objects.all(),
        'collaborations': Collaboration.objects.all(),
    }
    # On ajoute bien 'core/' car les fichiers sont dans le sous-dossier core
    return render(request, 'core/index.html', context)

# 2. ONGLETS
def entreprises(request):
    entreprises_list = Entreprise.objects.all()
    return render(request, 'core/entreprises.html', {'entreprises': entreprises_list})

def influenceurs(request):
    influenceurs_list = Influenceur.objects.all()
    return render(request, 'core/influenceurs.html', {'influenceurs': influenceurs_list})

def campagnes(request):
    return render(request, 'core/campagnes.html')

# 3. LOGIQUE DE VALIDATION
def valider_prestation(request, collab_id):
    collab = get_object_or_404(Collaboration, id=collab_id)
    try:
        with transaction.atomic():
            influenceur = collab.influenceur
            influenceur.tokens_wallet += collab.montant_tokens
            influenceur.save()
            collab.statut = 'VALIDÉ'
            collab.est_paye = True
            collab.save()
        messages.success(request, f"Fonds libérés pour {influenceur} !")
    except Exception as e:
        messages.error(request, f"Erreur : {e}")
    return redirect('dashboard')
