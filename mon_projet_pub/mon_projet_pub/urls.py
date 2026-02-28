from django.contrib import admin
from django.urls import path
from core import views


urlpatterns = [
    path('', views.index, name='dashboard'),
    path('entreprises/', views.entreprises, name='entreprises'),
    path('influenceurs/', views.influenceurs, name='influenceurs'),
    path('campagnes/', views.campagnes, name='campagnes'),
    path('valider/<int:collab_id>/', views.valider_prestation, name='valider_prestation'),
]
