from django.urls import path
from . import views


urlpatterns = [
    path("", views.index, name="index"),
    path("info", views.info, name="info"),
    path("pdf", views.fisier_pdf, name="fisier_pdf"),
    path("despre", views.despre, name="despre"),
    path("istoric", views.istoric, name="istoric"),
    path("produse", views.produse, name="produse"),
    path("contact", views.contact, name="contact"),
    path("cos_virtual", views.cos_virtual, name="cos_virtual"),
    path("servicii", views.servicii, name="servicii"),
    path("categorii", views.categorii, name="categorii"),
    path("adauga_masina", views.adauga_masina, name="adauga_masina"),
    path("inregistrare", views.inregistrare, name="inregistrare"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("profil", views.profil, name="profil"),
    path("editeaza_profil", views.editeaza_profil, name="editeaza_profil"),
    path("schimba_parola", views.schimba_parola, name="schimba_parola"),
    path("interzis", views.interzis, name="interzis"),
    path("confirma_mail/<str:cod>", views.confirma_mail, name="confirma_mail"),
    path("retrimite_mail", views.retrimite_mail, name="retrimite_mail"),
    path("masina/<int:id>", views.detaliu_masina, name="masina"),
    path("brand/<int:id>", views.detaliu_brand, name="brand"),
    path("model/<int:id>", views.detaliu_model, name="model"),
    path("categorie/<int:id>", views.detaliu_categorie, name="categorie"),
    path("sediu/<int:id>", views.detaliu_sediu, name="sediu"),
    path("serviciu/<int:id>", views.detaliu_serviciu, name="serviciu"),
]