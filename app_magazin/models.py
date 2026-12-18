from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Brand(models.Model):
    class Meta:
        ordering = ["nume"]
        verbose_name_plural = "Branduri"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(an_fondare__isnull=True)
                | models.Q(an_fondare__gte=1800),
                name="brand_an_fondare_valid",
                violation_error_message="Anul fondării trebuie să fie cel puțin 1800.",
            ),
        ]

    nume = models.CharField(
        max_length=50,
        unique=True,
        help_text="Numele mărcii, de exemplu Volkswagen.",
        error_messages={
            "unique": "Există deja un brand cu acest nume.",
            "blank": "Numele brandului este obligatoriu.",
            "max_length": "Numele brandului poate avea cel mult 50 de caractere.",
        },
    )
    tara_origine = models.CharField(max_length=50, default="Necunoscută")
    an_fondare = models.PositiveSmallIntegerField(null=True, blank=True)
    logo = models.URLField(null=True, blank=True)

    def __str__(self):
        return self.nume

    def get_absolute_url(self):
        return reverse("brand", kwargs={"id": self.id})


class Model(models.Model):
    class Meta:
        verbose_name_plural = "Modele"
        constraints = [
            models.UniqueConstraint(
                fields=["brand", "nume", "generatie"],
                name="model_unic_per_brand_si_generatie",
                violation_error_message="Acest model există deja pentru brandul și generația aleasă.",
            ),
            models.CheckConstraint(
                condition=models.Q(an_lansare__isnull=True)
                | models.Q(an_lansare__gte=1900),
                name="model_an_lansare_valid",
                violation_error_message="Anul lansării trebuie să fie cel puțin 1900.",
            ),
        ]

    brand = models.ForeignKey(
        Brand, on_delete=models.CASCADE, related_name="modele"
    )
    nume = models.CharField(max_length=50)
    generatie = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        help_text="Generația modelului, de exemplu Mk7 sau B8. Poate rămâne goală.",
    )
    an_lansare = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        error_messages={"invalid": "Anul lansării trebuie să fie un număr întreg."},
    )

    def __str__(self):
        return f"{self.brand.nume} {self.nume}"

    def get_absolute_url(self):
        return reverse("model", kwargs={"id": self.id})


class Categorie(models.Model):
    class Meta:
        ordering = ["ordine_afisare", "nume"]
        verbose_name_plural = "Categorii"

    nume = models.CharField(
        max_length=50,
        unique=True,
        error_messages={
            "unique": "Există deja o categorie cu acest nume.",
            "blank": "Numele categoriei este obligatoriu.",
        },
    )
    descriere = models.TextField(blank=True, default="")
    culoare = models.CharField(
        max_length=7,
        default="#888888",
        validators=[
            RegexValidator(
                regex=r"^#[0-9a-fA-F]{6}$",
                message="Culoarea trebuie să fie un cod hexazecimal, de exemplu #ff0000.",
            )
        ],
        help_text="Cod hexazecimal (#rrggbb) folosit la stilizarea cardului categoriei.",
    )
    sigla = models.CharField(
        max_length=50,
        help_text="Numele unui icon FontAwesome, de exemplu fa-car-side.",
    )
    ordine_afisare = models.PositiveSmallIntegerField(
        default=0,
        help_text="Categoriile se afișează în ordine crescătoare a acestui număr.",
    )

    def __str__(self):
        return self.nume

    def get_absolute_url(self):
        return reverse("categorie", kwargs={"id": self.id})
    
    
    
    
            
class Masina(models.Model):
    class Combustibil(models.TextChoices):
        BENZINA = "benzina", "Benzină"
        MOTORINA = "motorina", "Motorină"
        HIBRID = "hibrid", "Hibrid"
        ELECTRIC = "electric", "Electric"
        GPL = "gpl", "GPL"

    class CutieViteze(models.TextChoices):
        MANUALA = "manuala", "Manuală"
        AUTOMATA = "automata", "Automată"

    class Stare(models.TextChoices):
        NOUA = "noua", "Nouă"
        SECOND_HAND = "second_hand", "Second-hand"
        RECONDITIONATA = "reconditionata", "Recondiționată"

    class Meta:
        ordering = ["-data_adaugare"]
        verbose_name_plural = "Mașini"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),
                name="masina_pret_pozitiv",
                violation_error_message="Prețul trebuie să fie mai mare decât 0.",
            ),
            models.CheckConstraint(
                condition=models.Q(kilometraj__isnull=True)
                | models.Q(kilometraj__gte=0),
                name="masina_kilometraj_valid",
                violation_error_message="Kilometrajul nu poate fi negativ.",
            ),
            models.CheckConstraint(
                condition=models.Q(an_fabricatie__gte=1900)
                & models.Q(an_fabricatie__lte=2100),
                name="masina_an_fabricatie_valid",
                violation_error_message="Anul fabricației trebuie să fie între 1900 și 2100.",
            ),
            models.CheckConstraint(
                condition=~models.Q(stare="noua") | models.Q(kilometraj__lte=100),
                name="masina_noua_fara_km",
                violation_error_message="O mașină nouă nu poate avea peste 100 km.",
            ),
        ]
        indexes = [
            models.Index(fields=["pret"], name="masina_pret_idx"),
            models.Index(fields=["an_fabricatie"], name="masina_an_idx"),
            models.Index(fields=["combustibil"], name="masina_combustibil_idx"),
            models.Index(fields=["stare", "disponibila"], name="masina_stare_disp_idx"),
        ]

    model = models.ForeignKey(
        Model, on_delete=models.CASCADE, related_name="masini"
    )
    categorie = models.ForeignKey(
        Categorie, on_delete=models.PROTECT, related_name="masini"
    )
    sediu = models.ForeignKey(
        "Sediu", on_delete=models.PROTECT, related_name="masini"
    )
    servicii = models.ManyToManyField(
        "ServiciuAditional", blank=True, related_name="masini"
    )

    an_fabricatie = models.PositiveSmallIntegerField(
        error_messages={
            "invalid": "Anul fabricației trebuie să fie un număr întreg.",
            "null": "Anul fabricației este obligatoriu.",
        },
    )
    kilometraj = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Lasă gol dacă nu se cunoaște kilometrajul.",
    )
    pret = models.FloatField(
        error_messages={
            "invalid": "Prețul trebuie să fie un număr.",
            "null": "Prețul este obligatoriu.",
        },
        help_text="Prețul în euro.",
    )
    combustibil = models.CharField(
        max_length=20,
        choices=Combustibil.choices,
        default=Combustibil.BENZINA,
        error_messages={"invalid_choice": "Alege un combustibil din listă."},
    )
    cutie_viteze = models.CharField(
        max_length=20,
        choices=CutieViteze.choices,
        default=CutieViteze.MANUALA,
    )
    stare = models.CharField(
        max_length=20,
        choices=Stare.choices,
        default=Stare.SECOND_HAND,
    )
    disponibila = models.BooleanField(default=True)
    data_adaugare = models.DateTimeField(default=timezone.now)
    optionale = ArrayField(
        models.CharField(max_length=50),
        blank=True,
        default=list,
        help_text="Dotări separate prin virgulă, de exemplu: climatizare, navigație, senzori parcare.",
    )

    def __str__(self):
        return f"{self.model} ({self.an_fabricatie}) - {self.pret} €"

    def get_absolute_url(self):
        return reverse("masina", kwargs={"id": self.id})
    
    
    
class Sediu(models.Model):
    class Meta:
        ordering = ["oras", "denumire"]
        verbose_name_plural = "Sedii"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ora_inchidere__gt=models.F("ora_deschidere")),
                name="sediu_program_valid",
                violation_error_message="Ora de închidere trebuie să fie după ora de deschidere.",
            ),
        ]
        indexes = [
            models.Index(fields=["oras"], name="sediu_oras_idx"),
        ]

    denumire = models.CharField(
        max_length=100,
        unique=True,
        error_messages={
            "unique": "Există deja un sediu cu această denumire.",
            "blank": "Denumirea sediului este obligatorie.",
        },
    )
    oras = models.CharField(max_length=50)
    adresa = models.CharField(max_length=200)
    telefon = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r"^[0-9 +]{9,20}$",
                message="Telefonul poate conține doar cifre, spații și +, între 9 și 20 de caractere.",
            )
        ],
        help_text="De exemplu 0721 000 001.",
    )
    ora_deschidere = models.TimeField(default="09:00")
    ora_inchidere = models.TimeField(default="18:00")

    def __str__(self):
        return f"{self.denumire} ({self.oras})"

    def get_absolute_url(self):
        return reverse("sediu", kwargs={"id": self.id})


class ServiciuAditional(models.Model):
    class Meta:
        ordering = ["denumire"]
        verbose_name_plural = "Servicii adiționale"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gte=0),
                name="serviciu_pret_nenegativ",
                violation_error_message="Prețul serviciului nu poate fi negativ.",
            ),
        ]

    denumire = models.CharField(max_length=100)
    descriere = models.TextField(blank=True, default="")
    pret = models.FloatField(
        error_messages={"invalid": "Prețul trebuie să fie un număr."},
        help_text="Prețul în euro. 0 înseamnă serviciu gratuit.",
    )
    durata_zile = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Câte zile durează serviciul. Lasă gol dacă nu se aplică (ex. asigurare).",
    )

    def __str__(self):
        return self.denumire

    def get_absolute_url(self):
        return reverse("serviciu", kwargs={"id": self.id})


class Fotografie(models.Model):
    class TipVedere(models.TextChoices):
        FATA = "fata", "Față"
        SPATE = "spate", "Spate"
        LATERAL = "lateral", "Lateral"
        INTERIOR = "interior", "Interior"
        MOTOR = "motor", "Motor"

    class Meta:
        ordering = ["masina", "nr_ordine"]
        verbose_name_plural = "Fotografii"
        constraints = [
            models.UniqueConstraint(
                fields=["masina", "nr_ordine"],
                name="fotografie_ordine_unica_per_masina",
                violation_error_message="Mașina are deja o fotografie cu acest număr de ordine.",
            ),
            models.CheckConstraint(
                condition=models.Q(nr_ordine__gt=0),
                name="fotografie_nr_ordine_pozitiv",
                violation_error_message="Numărul de ordine trebuie să fie cel puțin 1.",
            ),
        ]

    masina = models.ForeignKey(
        Masina, on_delete=models.CASCADE, related_name="fotografii"
    )
    nr_ordine = models.PositiveSmallIntegerField(
        help_text="Poziția fotografiei în galeria mașinii (1 = prima).",
    )
    cale_fisier = models.ImageField(
        upload_to="fotografii/",
        error_messages={"blank": "Alege un fișier imagine."},
    )
    text_alternativ = models.CharField(
        max_length=150,
        null=True,
        blank=True,
        help_text="Descrierea imaginii, afișată dacă poza nu se încarcă.",
    )
    tip_vedere = models.CharField(
        max_length=20,
        choices=TipVedere.choices,
        default=TipVedere.FATA,
    )

    def __str__(self):
        return f"Foto {self.nr_ordine} - {self.masina}"
    
    
class Utilizator(AbstractUser):
    email = models.EmailField(
        unique=True,
        error_messages={
            "unique": "Există deja un cont cu această adresă de e-mail.",
        },
    )
    newsletter = models.BooleanField(
        default=False,
        help_text="Bifează dacă vrei să primești oferte pe e-mail.",
    )
    cod = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Codul din linkul de confirmare a e-mailului.",
    )
    email_confirmat = models.BooleanField(
        default=False,
        help_text="Adevărat după ce utilizatorul apasă pe linkul din e-mailul de confirmare.",
    )
    cod_generat_la = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Momentul generării codului. Linkul e valabil doar un interval de timp.",
    )

    class Meta:
        verbose_name = "Utilizator"
        verbose_name_plural = "Utilizatori"


class Profil(models.Model):
    class Limba(models.TextChoices):
        RO = "ro", "Română"
        EN = "en", "Engleză"
        FR = "fr", "Franceză"

    utilizator = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profil"
    )
    telefon = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        validators=[
            RegexValidator(
                regex=r"^\+?[0-9 ]{9,19}$",
                message="Telefonul poate conține doar cifre și spații, opțional cu + la început.",
            )
        ],
        help_text="De exemplu 0721 000 001 sau +40 721 000 001.",
    )
    data_nasterii = models.DateField(null=True, blank=True)
    adresa_implicita = models.CharField(max_length=200, null=True, blank=True)
    poza_profil = models.ImageField(upload_to="profiluri/", null=True, blank=True)
    limba_preferata = models.CharField(
        max_length=2, choices=Limba.choices, null=True, blank=True
    )

    class Meta:
        verbose_name_plural = "Profiluri"

    def __str__(self):
        return f"Profilul lui {self.utilizator}"


class Departament(models.Model):
    class Meta:
        ordering = ["nume"]
        verbose_name_plural = "Departamente"

    nume = models.CharField(max_length=100, unique=True)
    descriere = models.TextField(blank=True, default="")
    etaj = models.PositiveSmallIntegerField(default=0)
    sef = models.ForeignKey(
        "Angajat",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="departamente_conduse",
        help_text="Șeful departamentului. Poate rămâne gol.",
    )

    def __str__(self):
        return self.nume


class Angajat(models.Model):
    class Norma(models.TextChoices):
        INTREAGA = "intreaga", "Normă întreagă"
        PARTIALA = "partiala", "Normă parțială"

    class Meta:
        verbose_name_plural = "Angajați"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(salariu__gt=0),
                name="angajat_salariu_pozitiv",
                violation_error_message="Salariul trebuie să fie mai mare decât 0.",
            ),
        ]

    utilizator = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="angajat"
    )
    departament = models.ForeignKey(
        Departament, on_delete=models.PROTECT, related_name="angajati"
    )
    data_angajare = models.DateField(default=timezone.localdate)
    functie = models.CharField(max_length=100)
    salariu = models.FloatField(help_text="Salariul brut lunar, în lei.")
    norma = models.CharField(
        max_length=20, choices=Norma.choices, default=Norma.INTREAGA
    )

    def __str__(self):
        return f"{self.utilizator} - {self.functie}"


class Voucher(models.Model):
    class TipReducere(models.TextChoices):
        PROCENT = "procent", "Procent (%)"
        SUMA = "suma", "Sumă fixă (€)"

    class Meta:
        ordering = ["-data_expirare"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(valoare_reducere__gt=0),
                name="voucher_valoare_pozitiva",
                violation_error_message="Valoarea reducerii trebuie să fie mai mare decât 0.",
            ),
            models.CheckConstraint(
                condition=~models.Q(tip_reducere="procent")
                | models.Q(valoare_reducere__lte=100),
                name="voucher_procent_maxim_100",
                violation_error_message="O reducere procentuală nu poate depăși 100%.",
            ),
        ]

    cod = models.CharField(max_length=30, unique=True)
    tip_reducere = models.CharField(
        max_length=10, choices=TipReducere.choices, default=TipReducere.PROCENT
    )
    valoare_reducere = models.FloatField()
    data_expirare = models.DateField()
    utilizari_maxime = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.cod


class Comanda(models.Model):
    class Status(models.TextChoices):
        IN_ASTEPTARE = "in_asteptare", "În așteptare"
        IN_CURS = "in_curs", "În curs de livrare"
        EFECTUATA = "efectuata", "Efectuată"
        ANULATA = "anulata", "Anulată"

    class Meta:
        ordering = ["-data_plasare"]
        verbose_name_plural = "Comenzi"

    utilizator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comenzi"
    )
    masini = models.ManyToManyField(
        Masina, through="ComandaMasina", related_name="comenzi"
    )
    voucher = models.ForeignKey(
        Voucher,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="comenzi",
    )
    data_plasare = models.DateTimeField(default=timezone.now)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.IN_ASTEPTARE
    )
    livrare_domiciliu = models.BooleanField(default=False)
    observatii = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Comanda #{self.pk} - {self.utilizator}"


class ComandaMasina(models.Model):
    class Meta:
        verbose_name_plural = "Mașini din comenzi"
        constraints = [
            models.UniqueConstraint(
                fields=["comanda", "masina"],
                name="comandamasina_unica",
                violation_error_message="Mașina există deja în această comandă.",
            ),
            models.CheckConstraint(
                condition=models.Q(cantitate__gt=0),
                name="comandamasina_cantitate_pozitiva",
                violation_error_message="Cantitatea trebuie să fie cel puțin 1.",
            ),
        ]

    comanda = models.ForeignKey(
        Comanda, on_delete=models.CASCADE, related_name="elemente"
    )
    masina = models.ForeignKey(
        Masina, on_delete=models.PROTECT, related_name="elemente_comanda"
    )
    cantitate = models.PositiveSmallIntegerField(default=1)
    pret_la_comanda = models.FloatField(
        help_text="Prețul mașinii în momentul comenzii, în euro."
    )

    def __str__(self):
        return f"{self.masina} x {self.cantitate}"


class Review(models.Model):
    class Meta:
        ordering = ["-data_postare"]
        constraints = [
            models.UniqueConstraint(
                fields=["utilizator", "masina"],
                name="review_unic_per_utilizator_si_masina",
                violation_error_message="Ai scris deja o recenzie pentru această mașină.",
            ),
            models.CheckConstraint(
                condition=models.Q(nota__gte=1) & models.Q(nota__lte=5),
                name="review_nota_intre_1_si_5",
                violation_error_message="Nota trebuie să fie între 1 și 5.",
            ),
        ]

    utilizator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recenzii"
    )
    masina = models.ForeignKey(
        Masina, on_delete=models.CASCADE, related_name="recenzii"
    )
    nota = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Notă de la 1 la 5.",
    )
    comentariu = models.TextField(null=True, blank=True)
    data_postare = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Recenzie {self.nota}/5 - {self.masina}"


class Favorite(models.Model):
    class Meta:
        ordering = ["-data_adaugare"]
        verbose_name_plural = "Favorite"
        constraints = [
            models.UniqueConstraint(
                fields=["utilizator", "masina"],
                name="favorit_unic_per_utilizator_si_masina",
                violation_error_message="Mașina este deja în lista ta de favorite.",
            ),
        ]

    utilizator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorite"
    )
    masina = models.ForeignKey(
        Masina, on_delete=models.CASCADE, related_name="adaugata_la_favorite"
    )
    data_adaugare = models.DateTimeField(default=timezone.now)
    alerta_pret = models.BooleanField(
        default=False,
        help_text="Bifează dacă vrei să fii anunțat când scade prețul.",
    )

    def __str__(self):
        return f"{self.utilizator} - {self.masina}"