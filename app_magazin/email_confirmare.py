import logging
import secrets
import string
from datetime import timedelta
from email.message import MIMEPart

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

logger = logging.getLogger(__name__)

ALFABET = string.ascii_letters + string.digits
LUNGIME_COD = 16


def genereaza_cod(lungime=LUNGIME_COD):
    # secrets e facut pentru valori de securitate (imprevizibile), spre deosebire de random
    return "".join(secrets.choice(ALFABET) for _ in range(lungime))


def cod_expirat(utilizator):
    if not utilizator.cod_generat_la:
        return True
    valabil_pana = utilizator.cod_generat_la + timedelta(
        hours=settings.ORE_VALABILITATE_COD
    )
    return timezone.now() > valabil_pana


def ataseaza_logo(mesaj):
    """Ataseaza logo-ul "inline" si ii da un Content-ID (CID).

    In HTML imaginea se refera cu src="cid:logo_site". In Django 6.x se foloseste
    MIMEPart (MIMEImage/MIMEBase din curs sunt marcate ca invechite).
    """
    with open(settings.BASE_DIR / "static" / "imagini" / "logo_email.png", "rb") as f:
        logo = MIMEPart()
        logo.set_content(
            f.read(),
            maintype="image",
            subtype="png",
            disposition="inline",
            filename="logo.png",
            cid="<logo_site>",
        )
        mesaj.attach(logo)


def trimite_mail_confirmare(request, utilizator):
    """Genereaza un cod nou, il salveaza si trimite e-mailul de confirmare."""
    utilizator.cod = genereaza_cod()
    utilizator.cod_generat_la = timezone.now()
    utilizator.save(update_fields=["cod", "cod_generat_la"])

    link = request.build_absolute_uri(
        reverse("confirma_mail", kwargs={"cod": utilizator.cod})
    )
    context = {
        "utilizator": utilizator,
        "link": link,
        "ore_valabilitate": settings.ORE_VALABILITATE_COD,
    }
    text = render_to_string("app_magazin/email_confirmare.txt", context)
    html = render_to_string("app_magazin/email_confirmare.html", context)

    mesaj = EmailMultiAlternatives(
        subject="Bun venit pe Magazin Mașini! Confirmă adresa de e-mail",
        body=text,
        to=[utilizator.email],
    )
    mesaj.attach_alternative(html, "text/html")

    ataseaza_logo(mesaj)

    mesaj.send(fail_silently=False)
    logger.info(
        f"E-mail de confirmare trimis utilizatorului {utilizator.username} "
        f"({utilizator.email})."
    )
