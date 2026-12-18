import logging
import os
import random
import subprocess
from datetime import datetime, timedelta

import django

# se incarca setarile proiectului (scriptul ruleaza in afara lui manage.py)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "magazin_masini.settings")
django.setup()

from django.conf import settings
from django.contrib.sessions.models import Session
from django.core import management
from django.core.mail import EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.utils import timezone

from .email_confirmare import ataseaza_logo
from .models import Masina, Utilizator

logger = logging.getLogger(__name__)


def afiseaza_mesaj():
    print(f"Buna ziua! ({timezone.now().strftime('%H:%M:%S')})")


def sterge_utilizatori_neconfirmati():
    """Sterge conturile mai vechi de T minute care nu si-au confirmat e-mailul."""
    limita = timezone.now() - timedelta(minutes=settings.T_VECHIME_NECONFIRMAT)
    utilizatori = Utilizator.objects.filter(
        email_confirmat=False,
        is_superuser=False,
        date_joined__lt=limita,
    )

    sterse = 0
    for utilizator in list(utilizatori):
        username, email = utilizator.username, utilizator.email
        utilizator.delete()
        sterse += 1
        logger.warning(
            f"Utilizator șters (e-mail neconfirmat de peste "
            f"{settings.T_VECHIME_NECONFIRMAT} minute): {username} ({email})."
        )

    if sterse:
        logger.info(f"Ștergere utilizatori neconfirmați: {sterse} conturi șterse.")
    else:
        logger.debug("Ștergere utilizatori neconfirmați: nu există conturi de șters.")


def trimite_newsletter():
    """Trimite un newsletter personalizat utilizatorilor mai vechi de X minute."""
    limita = timezone.now() - timedelta(minutes=settings.X_VECHIME_NEWSLETTER)
    destinatari = list(
        Utilizator.objects.filter(
            newsletter=True,
            email_confirmat=True,
            is_active=True,
            date_joined__lt=limita,
        )
    )
    if not destinatari:
        logger.info("Newsletter: nu există destinatari.")
        return

    disponibile = list(Masina.objects.filter(disponibila=True))
    masini_noi = list(
        Masina.objects.filter(disponibila=True).order_by("-data_adaugare")[:3]
    )
    azi = timezone.localdate()

    mesaje = []
    for utilizator in destinatari:
        # fiecare utilizator primeste o alta recomandare, aleasa la intamplare
        recomandata = random.choice(disponibile) if disponibile else None
        context = {
            "utilizator": utilizator,
            "masini_noi": masini_noi,
            "recomandata": recomandata,
            "nr_disponibile": len(disponibile),
            "adresa_site": settings.ADRESA_SITE,
            "data_azi": azi,
        }
        subiect = "Newsletter Magazin Mașini"
        if recomandata:
            subiect = f"Oferta săptămânii pentru tine: {recomandata.model}"

        mesaj = EmailMultiAlternatives(
            subject=subiect,
            body=render_to_string("app_magazin/email_newsletter.txt", context),
            to=[utilizator.email],
        )
        mesaj.attach_alternative(
            render_to_string("app_magazin/email_newsletter.html", context),
            "text/html",
        )
        ataseaza_logo(mesaj)
        mesaje.append(mesaj)

    try:
        trimise = get_connection().send_messages(mesaje)
    except Exception as e:
        logger.error(f"Newsletter: trimiterea a eșuat: {e}")
        return
    logger.info(f"Newsletter trimis: {trimise} din {len(mesaje)} destinatari.")


def curata_sesiuni_expirate():
    """Sterge sesiunile expirate din tabela django_session."""
    expirate = Session.objects.filter(expire_date__lt=timezone.now()).count()
    management.call_command("clearsessions")
    logger.info(f"Sesiuni expirate șterse din baza de date: {expirate}.")


def backup_baza_de_date():
    """Salveaza datele bazei de date (comenzi INSERT) intr-un fisier .sql."""
    baza = settings.DATABASES["default"]
    folder = settings.BASE_DIR / "backups"
    folder.mkdir(exist_ok=True)
    fisier = folder / f"backup_{datetime.now():%Y%m%d_%H%M%S}.sql"

    comanda = [
        settings.PG_DUMP_CALE,
        "--column-inserts",
        "--data-only",
        "--inserts",
        "-h", baza["HOST"],
        "-U", baza["USER"],
        "-p", str(baza["PORT"]),
        "--schema", settings.SCHEMA_BAZA_DATE,
        "-d", baza["NAME"],
        "-f", str(fisier),
    ]
    mediu = {**os.environ, "PGPASSWORD": baza["PASSWORD"]}

    try:
        rezultat = subprocess.run(comanda, env=mediu, capture_output=True, text=True)
    except OSError as e:
        logger.error(f"Backup: nu pot porni pg_dump: {e}")
        return

    if rezultat.returncode != 0:
        logger.error(f"Backup eșuat: {rezultat.stderr.strip()}")
        return
    logger.info(f"Backup creat: {fisier.name} ({fisier.stat().st_size} octeți).")
