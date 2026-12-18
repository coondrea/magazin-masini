from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from datetime import datetime
from django.http import HttpResponse
from urllib.parse import urlsplit
from django.contrib.auth import get_user_model, login, logout, update_session_auth_hash
from .forms import (
    EditareProfilForm,
    InregistrareForm,
    LoginForm,
    MasinaForm,
    SchimbareParolaForm,
)
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required
from .models import Brand, Categorie, Masina, Model, Profil, Sediu, ServiciuAditional
from .email_confirmare import cod_expirat, trimite_mail_confirmare
import logging
from django.db import DatabaseError, IntegrityError
from django.conf import settings

import os
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)

# Încărcăm DLL-urile necesare pe Windows (verifică automat calea instalată)
def incarca_weasyprint():
    # Folosim un singur folder cu DLL-uri, ca să nu amestecăm versiuni diferite
    for cale_dll in [r"C:\msys64\ucrt64\bin", r"C:\Program Files\GTK3-Runtime Win64\bin"]:
        if os.path.exists(cale_dll):
            os.add_dll_directory(cale_dll)
            break

    from weasyprint import HTML
    return HTML






def trimite_email():
    send_mail(
        subject='Salut!',
        message='Salut, cum esti?',
        html_message='<h1>Salut</h1><p>Ce mai faci?</p>',
        from_email='magazinmasinidjango@gmail.com',
        recipient_list=['magazinmasinidjango@gmail.com'],
        fail_silently=False,
    )



class Accesare:
    contor = 0

    def __init__(self, ip_client, url, parametri=None):
        Accesare.contor += 1

        self.id = Accesare.contor
        self.ip_client = ip_client
        self.url = url
        self.parametri = {} if parametri is None else parametri.copy()
        self.data = datetime.now()

    def lista_parametri(self):
        rezultat = []

        for nume, valoare in self.parametri.items():
            if valoare == "":
                valoare = None

            rezultat.append((nume, valoare))

        return rezultat
    
    def string_url(self):
        return self.url

    def pagina(self):
        cale = urlsplit(self.url).path
        cale_aplicatie = cale.removeprefix("/app_magazin")

        return cale_aplicatie or "/"
    
    def formateaza_data(self, format="%A, {zi} %B %Y"):
        zile_saptamana = [
            "Luni", "Marți", "Miercuri", "Joi",
            "Vineri", "Sâmbătă", "Duminică"
        ]

        luni = [
            "Ianuarie", "Februarie", "Martie", "Aprilie",
            "Mai", "Iunie", "Iulie", "August",
            "Septembrie", "Octombrie", "Noiembrie", "Decembrie"
        ]

        zi_saptamana = zile_saptamana[self.data.weekday()]
        luna = luni[self.data.month - 1]

        format_romanesc = format.replace("%A", zi_saptamana)
        format_romanesc = format_romanesc.replace("%B", luna)
        format_romanesc = format_romanesc.replace(
            "{zi}", str(self.data.day)
        )

        return self.data.strftime(format_romanesc)
    
    def __str__(self):
        return (
            f"id: {self.id}\n"
            f"ip_client: {self.ip_client}\n"
            f"string_url: {self.string_url()}\n"
            f"pagina: {self.pagina()}\n"
            f"calculeaza_data: {self.calculeaza_data()}\n"
            f"lista_parametri: {self.lista_parametri()}"
        )
        
    def calculeaza_data(
        self, format="%A, {zi} %B %Y", optiune=""
    ):
        if optiune == "zi":
            continut = self.formateaza_data("{zi} %B %Y")

        elif optiune == "timp":
            continut = self.formateaza_data("%H:%M:%S")

        else:
            data_formatata = self.formateaza_data(format)
            ora_formatata = self.formateaza_data("%H:%M:%S")
            continut = f"{data_formatata}, ora {ora_formatata}"

        return (
            "<section>"
            "<h2>Data și ora</h2>"
            f"<p>{continut}</p>"
            "</section>"
        )










def index(request):
    accesare = Accesare(
        ip_client=request.ip_client,
        url=request.build_absolute_uri(),
        parametri=request.GET.dict()
    )
    print(accesare)
    
    messages.debug(
        request,
        f"Accesarea #{accesare.id} de la IP-ul {accesare.ip_client}."
    )
    try:
        nr_disponibile = Masina.objects.filter(disponibila=True).count()
    except DatabaseError:
        logger.critical(
            "Baza de date este inaccesibilă: nu pot număra mașinile disponibile."
        )
        nr_disponibile = 0
    messages.info(
        request,
        f"În acest moment avem {nr_disponibile} mașini disponibile."
    )

    descriere = (
        "Magazinul nostru oferă spre vânzare autoturisme noi și "
        "second-hand. Clienții vor putea consulta ofertele disponibile "
        "și detaliile fiecărei mașini, precum marca, modelul, "
        "anul fabricației, kilometrajul și prețul."
    )

    utiliz = get_user_model().objects.filter(username='luca').first()
    are_permisiune = bool(
        utiliz and (
            utiliz.has_perm('auth.view_user')
            or utiliz.has_perm('auth.view_group')
        )
    )

    return render(request, "app_magazin/index.html", {
        "descriere": descriere,
        "utiliz": utiliz,
        "are_permisiune": are_permisiune,
    })


def info(request):
    accesare = Accesare(
        ip_client=request.ip_client,
        url=request.build_absolute_uri(),
        parametri=request.GET.dict()
    )

    print(accesare)

    optiune_data = request.GET.get("data", "")

    messages.debug(
        request,
        f"Parametri primiți în URL: {accesare.lista_parametri()}"
    )

    if optiune_data == "":
        messages.info(
            request,
            "Adaugă ?data=zi sau ?data=timp în adresă ca să vezi doar data sau doar ora."
        )
    elif optiune_data in ("zi", "timp"):
        messages.success(
            request,
            f"Opțiunea «{optiune_data}» a fost aplicată."
        )
    else:
        logger.warning(
            f"Valoare invalidă pentru parametrul data: {optiune_data!r}."
        )
        messages.error(
            request,
            f"Valoarea «{optiune_data}» nu este validă pentru parametrul data. "
            "Folosește zi sau timp."
        )

    necunoscuti = [nume for nume in request.GET if nume != "data"]
    if necunoscuti:
        messages.warning(
            request,
            f"Parametri necunoscuți, ignorați: {', '.join(necunoscuti)}."
        )

    sectiune_data = accesare.calculeaza_data(
        optiune=optiune_data
    )

    return render(request, "app_magazin/info.html", {
        "sectiune_data": sectiune_data,
    })



def fisier_pdf(request):
    try:
        HTML = incarca_weasyprint()
    except (ImportError, OSError) as e:
        logger.critical(f"WeasyPrint nu poate fi încărcat (biblioteci lipsă?): {e}")
        messages.error(request, "Generarea PDF-ului nu este disponibilă momentan.")
        return redirect("index")

    try:
        cod_html = render_to_string("app_magazin/template_pdf.html", {
            "titlu": "Buna ziua Ion!",
        })

        html = HTML(string=cod_html)
        html.write_pdf("temp.pdf")

        pdf_bytes = html.write_pdf()
        messages.success(
            request,
            "PDF-ul a fost generat cu succes și salvat pe server."
        )
        return HttpResponse(pdf_bytes, content_type="application/pdf")

    except Exception as e:
        logger.error(f"Eroare la generarea PDF-ului: {e}")
        messages.error(request, f"Eroare la generarea PDF-ului: {e}")
        return redirect("index")
    
    
    
    
def despre(request):
    sedii = [
        {
            "oras": "București",
            "adresa": "Bd. Exemplu nr. 10, Sector 1",
            "telefon": "0721 000 001",
            "program": "Luni - Vineri 09:00 - 18:00",
        },
        {
            "oras": "Cluj-Napoca",
            "adresa": "Str. Exemplu nr. 5",
            "telefon": "0721 000 002",
            "program": "Luni - Sâmbătă 09:00 - 17:00",
        },
    ]

    return render(request, "app_magazin/despre.html", {"sedii": sedii})

def pagina_in_lucru(request, nume_pagina):
    messages.warning(
        request,
        f"Pagina «{nume_pagina}» este încă în lucru. Revino în curând!"
    )
    return render(request, "app_magazin/in_lucru.html", {"nume_pagina": nume_pagina})


def istoric(request):
    return pagina_in_lucru(request, "Istoric")


def produse(request):
    return pagina_in_lucru(request, "Produse")


def contact(request):
    return pagina_in_lucru(request, "Contact")


def cos_virtual(request):
    return pagina_in_lucru(request, "Coș virtual")


def servicii(request):
    return pagina_in_lucru(request, "Servicii")


def categorii(request):
    return pagina_in_lucru(request, "Categorii")


def adauga_masina(request):
    if request.method == "POST":
        form = MasinaForm(request.POST)
        if form.is_valid():
            masina = form.save(commit=False)

            pret_achizitie = form.cleaned_data["pret_achizitie"]
            adaos = form.cleaned_data["adaos_procent"]
            masina.pret = round(pret_achizitie * (1 + adaos / 100), 2)
            logger.debug(
                f"Preț calculat: achiziție={pret_achizitie}, "
                f"adaos={adaos}%, preț final={masina.pret}."
            )

            try:
                masina.save()
            except IntegrityError as e:
                logger.error(f"Mașina nu a putut fi salvată: {e}")
                messages.error(
                    request,
                    "Mașina nu a putut fi salvată din cauza unei erori în baza de date."
                )
            else:
                messages.success(
                    request,
                    f"Mașina «{masina}» a fost adăugată. "
                    f"Prețul final a fost calculat din achiziție și adaos."
                )
                return redirect("adauga_masina")
    else:
        form = MasinaForm()

    return render(request, "app_magazin/adauga_masina.html", {"form": form})

def inregistrare(request):
    if request.method == "POST":
        form = InregistrareForm(request.POST, request.FILES)
        if form.is_valid():
            utilizator = form.save()
            logger.info(
                f"Cont nou creat: {utilizator.username} (id {utilizator.id})."
            )
            try:
                trimite_mail_confirmare(request, utilizator)
            except Exception as e:
                logger.error(
                    f"E-mailul de confirmare nu a putut fi trimis către "
                    f"{utilizator.email}: {e}"
                )
                messages.warning(
                    request,
                    f"Contul «{utilizator.username}» a fost creat, dar nu am putut "
                    "trimite e-mailul de confirmare. Încearcă să te autentifici "
                    "și cere retrimiterea lui."
                )
            else:
                messages.success(
                    request,
                    f"Contul «{utilizator.username}» a fost creat. Ți-am trimis un "
                    f"e-mail de confirmare la {utilizator.email}. Verifică și "
                    "folderul Spam."
                )
            return redirect("login")
    else:
        form = InregistrareForm()

    return render(request, "app_magazin/inregistrare.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect("profil")

    poate_retrimite = False

    if request.method == "POST":
        form = LoginForm(request=request, data=request.POST)
        if form.is_valid():
            utilizator = form.get_user()
            login(request, utilizator)
            logger.info(f"Autentificare reușită: {utilizator.username}.")
            request.session["date_utilizator"] = date_pentru_sesiune(utilizator)

            if form.cleaned_data.get("ramane_logat"):
                request.session.set_expiry(24 * 60 * 60)
            else:
                request.session.set_expiry(0)

            messages.success(request, f"Bine ai venit, {utilizator.username}!")
            return redirect("profil")

        erori = form.non_field_errors().as_data()
        if any(e.code == "email_neconfirmat" for e in erori):
            utilizator = form.utilizator_neconfirmat
            request.session["pk_neconfirmat"] = utilizator.pk
            poate_retrimite = True
            logger.warning(
                f"Autentificare respinsă: e-mailul utilizatorului "
                f"{utilizator.username} nu a fost confirmat."
            )
        else:
            logger.warning(
                f"Încercare de autentificare eșuată pentru {request.POST.get('username', '')!r}."
            )
    else:
        form = LoginForm()

    return render(request, "app_magazin/login.html", {
        "form": form,
        "poate_retrimite": poate_retrimite,
    })


def confirma_mail(request, cod):
    utilizator = get_user_model().objects.filter(cod=cod).first()

    if utilizator is None:
        logger.warning(f"Cod de confirmare inexistent: {cod!r}.")
        stare = "invalid"
    elif utilizator.email_confirmat:
        stare = "deja"
    elif cod_expirat(utilizator):
        logger.info(f"Cod de confirmare expirat pentru {utilizator.username}.")
        stare = "expirat"
    else:
        utilizator.email_confirmat = True
        utilizator.save(update_fields=["email_confirmat"])
        logger.info(f"E-mail confirmat pentru utilizatorul {utilizator.username}.")
        stare = "confirmat"

    return render(
        request,
        "app_magazin/confirmare_mail.html",
        {"stare": stare, "utilizator": utilizator},
        status=404 if stare == "invalid" else 200,
    )


def retrimite_mail(request):
    if request.method != "POST":
        return redirect("login")

    pk = request.session.pop("pk_neconfirmat", None)
    utilizator = (
        get_user_model().objects.filter(pk=pk, email_confirmat=False).first()
        if pk else None
    )
    if utilizator is None:
        messages.error(
            request,
            "Nu am găsit niciun cont care să aștepte confirmarea. "
            "Încearcă să te autentifici din nou."
        )
        return redirect("login")

    try:
        trimite_mail_confirmare(request, utilizator)
    except Exception as e:
        logger.error(
            f"Retrimiterea e-mailului de confirmare către {utilizator.email} a eșuat: {e}"
        )
        messages.error(
            request,
            "Nu am putut trimite e-mailul acum. Încearcă din nou mai târziu."
        )
    else:
        messages.success(
            request,
            f"Am retrimis e-mailul de confirmare la {utilizator.email}. "
            "Verifică și folderul Spam."
        )
    return redirect("login")


def logout_view(request):
    logout(request)
    messages.info(request, "Te-ai deconectat cu succes.")
    return redirect("index")

def date_pentru_sesiune(utilizator):
    date = {
        "username": utilizator.username,
        "prenume": utilizator.first_name,
        "nume": utilizator.last_name,
        "email": utilizator.email,
        "newsletter": utilizator.newsletter,
        "data_inregistrare": utilizator.date_joined.strftime("%d.%m.%Y %H:%M"),
        "ultima_logare": (
            utilizator.last_login.strftime("%d.%m.%Y %H:%M")
            if utilizator.last_login else None
        ),
        "profil": None,
    }

    profil = Profil.objects.filter(utilizator=utilizator).first()
    if profil:
        date["profil"] = {
            "telefon": profil.telefon,
            "data_nasterii": (
                profil.data_nasterii.strftime("%d.%m.%Y")
                if profil.data_nasterii else None
            ),
            "adresa_implicita": profil.adresa_implicita,
            "poza_profil": profil.poza_profil.url if profil.poza_profil else None,
            "limba_preferata": (
                profil.get_limba_preferata_display()
                if profil.limba_preferata else None
            ),
        }

    logger.debug(
        f"Date memorate în sesiune pentru {utilizator.username}: "
        f"profil {'completat' if date['profil'] else 'necompletat'}."
    )
    return date


@login_required
def profil(request):
    date = request.session.get("date_utilizator")
    if date is None:
        date = date_pentru_sesiune(request.user)
        request.session["date_utilizator"] = date

    return render(request, "app_magazin/profil.html", {"date": date})


@login_required
def editeaza_profil(request):
    if request.method == "POST":
        form = EditareProfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            utilizator = form.save()
            request.session["date_utilizator"] = date_pentru_sesiune(utilizator)
            messages.success(request, "Datele tale au fost actualizate.")
            return redirect("profil")
        messages.error(request, "Formularul conține erori.")
    else:
        form = EditareProfilForm(instance=request.user)

    return render(request, "app_magazin/editeaza_profil.html", {"form": form})


@login_required
def schimba_parola(request):
    if request.method == "POST":
        form = SchimbareParolaForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, "Parola a fost schimbată cu succes.")
            return redirect("profil")
        messages.error(request, "Formularul conține erori.")
    else:
        form = SchimbareParolaForm(user=request.user)

    return render(request, "app_magazin/schimba_parola.html", {"form": form})






MESAJE_403 = {
    "login": (
        "Autentificare necesară",
        "Trebuie să fii autentificat pentru a accesa această pagină.",
    ),
    "permisiuni": (
        "",
        "Contul tău nu are permisiunile necesare pentru această resursă.",
    ),
    "interzis": (
        "",
        "Accesul la această resursă este interzis tuturor utilizatorilor.",
    ),
}


def raspuns_403(request, titlu="", mesaj=""):
    request.session["nr_403"] = request.session.get("nr_403", 0) + 1

    return render(
        request,
        "403.html",
        {
            "titlu": titlu,
            "mesaj_personalizat": mesaj,
            "nr_403": request.session["nr_403"],
            "n_max_403": settings.N_MAX_403,
        },
        status=403,
    )


def eroare_403(request, exception=None):
    mesaj = str(exception) if exception else ""
    return raspuns_403(request, mesaj=mesaj)


def interzis(request):
    motiv = request.GET.get("motiv", "interzis")
    titlu, mesaj = MESAJE_403.get(motiv, MESAJE_403["interzis"])
    return raspuns_403(request, titlu=titlu, mesaj=mesaj)


def pagina_detaliu(request, titlu, campuri):
    return render(request, "app_magazin/detaliu.html", {
        "titlu_pagina": titlu,
        "campuri": campuri,
    })


def detaliu_masina(request, id):
    masina = get_object_or_404(Masina, pk=id)
    campuri = [
        ("Model", masina.model),
        ("Categorie", masina.categorie),
        ("Sediu", masina.sediu),
        ("An fabricație", masina.an_fabricatie),
        ("Kilometraj", f"{masina.kilometraj} km" if masina.kilometraj is not None else None),
        ("Preț", f"{masina.pret:.2f} €"),
        ("Combustibil", masina.get_combustibil_display()),
        ("Cutie de viteze", masina.get_cutie_viteze_display()),
        ("Stare", masina.get_stare_display()),
        ("Disponibilă", "Da" if masina.disponibila else "Nu"),
        ("Dotări", ", ".join(masina.optionale) or None),
        ("Servicii", ", ".join(s.denumire for s in masina.servicii.all()) or None),
    ]
    return pagina_detaliu(request, str(masina), campuri)


def detaliu_brand(request, id):
    brand = get_object_or_404(Brand, pk=id)
    campuri = [
        ("Țara de origine", brand.tara_origine),
        ("An fondare", brand.an_fondare),
        ("Logo", brand.logo),
        ("Modele", ", ".join(m.nume for m in brand.modele.all()) or None),
    ]
    return pagina_detaliu(request, brand.nume, campuri)


def detaliu_model(request, id):
    model = get_object_or_404(Model, pk=id)
    campuri = [
        ("Brand", model.brand),
        ("Generație", model.generatie),
        ("An lansare", model.an_lansare),
        ("Mașini în stoc", model.masini.count()),
    ]
    return pagina_detaliu(request, str(model), campuri)


def detaliu_categorie(request, id):
    categorie = get_object_or_404(Categorie, pk=id)
    campuri = [
        ("Descriere", categorie.descriere),
        ("Culoare", categorie.culoare),
        ("Mașini în categorie", categorie.masini.count()),
    ]
    return pagina_detaliu(request, categorie.nume, campuri)


def detaliu_sediu(request, id):
    sediu = get_object_or_404(Sediu, pk=id)
    campuri = [
        ("Oraș", sediu.oras),
        ("Adresă", sediu.adresa),
        ("Telefon", sediu.telefon),
        ("Program", f"{sediu.ora_deschidere:%H:%M} - {sediu.ora_inchidere:%H:%M}"),
        ("Mașini disponibile", sediu.masini.filter(disponibila=True).count()),
    ]
    return pagina_detaliu(request, sediu.denumire, campuri)


def detaliu_serviciu(request, id):
    serviciu = get_object_or_404(ServiciuAditional, pk=id)
    campuri = [
        ("Descriere", serviciu.descriere),
        ("Preț", f"{serviciu.pret:.2f} €"),
        ("Durată", f"{serviciu.durata_zile} zile" if serviciu.durata_zile else None),
    ]
    return pagina_detaliu(request, serviciu.denumire, campuri)
