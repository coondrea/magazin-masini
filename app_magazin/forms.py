from datetime import date

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    UserCreationForm,
)

from .models import Masina, Profil, Utilizator
from .validatori import valideaza_maxim_realist, valideaza_pozitiv

class MasinaForm(forms.ModelForm):
    pret_achizitie = forms.FloatField(
        label="Preț de achiziție (€)",
        validators=[valideaza_pozitiv, valideaza_maxim_realist],
        help_text="Cât am plătit mașina la importator, în euro.",
        error_messages={
            "required": "Prețul de achiziție este obligatoriu.",
            "invalid": "Introdu un număr valid pentru prețul de achiziție.",
        },
    )
    adaos_procent = forms.FloatField(
        label="Adaos comercial (%)",
        validators=[valideaza_pozitiv],
        help_text="Procentul adăugat la prețul de achiziție. Prețul final se calculează automat.",
        error_messages={
            "required": "Adaosul comercial este obligatoriu.",
            "invalid": "Introdu un număr valid pentru adaos.",
        },
    )

    class Meta:
        model = Masina
        fields = [
            "model",
            "categorie",
            "sediu",
            "an_fabricatie",
            "kilometraj",
            "combustibil",
            "cutie_viteze",
            "stare",
        ]
        labels = {
            "model": "Modelul mașinii",
            "categorie": "Categoria",
            "sediu": "Sediul unde se află mașina",
            "an_fabricatie": "Anul fabricației",
            "kilometraj": "Kilometri parcurși",
            "combustibil": "Tip combustibil",
            "cutie_viteze": "Cutia de viteze",
            "stare": "Starea mașinii",
        }
        help_texts = {
            "an_fabricatie": "Anul în care a fost produsă mașina, de exemplu 2019.",
            "stare": "Pentru mașinile second-hand și recondiționate, kilometrajul e obligatoriu.",
        }
        error_messages = {
            "model": {
                "required": "Alege modelul mașinii.",
                "invalid_choice": "Modelul ales nu există.",
            },
            "categorie": {
                "required": "Alege categoria mașinii.",
                "invalid_choice": "Categoria aleasă nu există.",
            },
            "sediu": {
                "required": "Alege sediul unde se află mașina.",
                "invalid_choice": "Sediul ales nu există.",
            },
            "an_fabricatie": {
                "required": "Anul fabricației este obligatoriu.",
                "invalid": "Anul fabricației trebuie să fie un număr întreg.",
                "min_value": "Anul fabricației nu poate fi negativ.",
                "max_value": "Anul fabricației este prea mare.",
            },
            "kilometraj": {
                "invalid": "Kilometrajul trebuie să fie un număr întreg.",
                "min_value": "Kilometrajul nu poate fi negativ.",
                "max_value": "Kilometrajul este prea mare.",
            },
            "combustibil": {
                "required": "Alege tipul de combustibil.",
                "invalid_choice": "Combustibilul ales nu este în listă.",
            },
            "cutie_viteze": {
                "required": "Alege tipul cutiei de viteze.",
                "invalid_choice": "Cutia de viteze aleasă nu este în listă.",
            },
            "stare": {
                "required": "Alege starea mașinii.",
                "invalid_choice": "Starea aleasă nu este în listă.",
            },
        }

    def clean_an_fabricatie(self):
        an = self.cleaned_data.get("an_fabricatie")
        an_maxim = date.today().year + 1
        if an is not None and an > an_maxim:
            raise forms.ValidationError(
                f"Anul fabricației nu poate fi mai mare decât {an_maxim}."
            )
        return an

    def clean_kilometraj(self):
        km = self.cleaned_data.get("kilometraj")
        if km is not None and km > 1000000:
            raise forms.ValidationError(
                "Kilometrajul pare nerealist (peste 1.000.000 km)."
            )
        return km

    def clean_adaos_procent(self):
        adaos = self.cleaned_data.get("adaos_procent")
        if adaos is not None and adaos > 100:
            raise forms.ValidationError("Adaosul comercial nu poate depăși 100%.")
        return adaos

    def clean(self):
        cleaned_data = super().clean()
        combustibil = cleaned_data.get("combustibil")
        cutie = cleaned_data.get("cutie_viteze")
        stare = cleaned_data.get("stare")
        km = cleaned_data.get("kilometraj")
        an = cleaned_data.get("an_fabricatie")

        erori = []

        if (
            combustibil == Masina.Combustibil.ELECTRIC
            and cutie == Masina.CutieViteze.MANUALA
        ):
            erori.append(forms.ValidationError(
                "O mașină electrică nu poate avea cutie de viteze manuală."
            ))

        if (
            stare in (Masina.Stare.SECOND_HAND, Masina.Stare.RECONDITIONATA)
            and km is None
            and "kilometraj" not in self.errors
        ):
            erori.append(forms.ValidationError(
                "Pentru mașinile second-hand sau recondiționate "
                "trebuie completat kilometrajul."
            ))

        if (
            stare == Masina.Stare.NOUA
            and an is not None
            and an < date.today().year - 1
        ):
            erori.append(forms.ValidationError(
                "O mașină nouă nu poate fi fabricată înainte de anul precedent."
            ))

        if erori:
            raise forms.ValidationError(erori)

        return cleaned_data
    
    
CAMPURI_PROFIL = (
    "telefon",
    "data_nasterii",
    "adresa_implicita",
    "poza_profil",
    "limba_preferata",
)


class CampuriProfil(forms.Form):
    """Cele 5 campuri optionale din Profil, cu validarile lor.

    Sunt folosite atat la inregistrare, cat si la editarea datelor.
    """

    telefon = forms.CharField(
        required=False,
        max_length=20,
        label="Telefon",
        help_text="Opțional. De exemplu 0721000001 sau +40721000001.",
    )
    data_nasterii = forms.DateField(
        required=False,
        label="Data nașterii",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        error_messages={"invalid": "Introdu o dată validă."},
    )
    adresa_implicita = forms.CharField(
        required=False,
        max_length=200,
        label="Adresa implicită",
        help_text="Opțional. Strada, numărul și orașul.",
    )
    poza_profil = forms.ImageField(
        required=False,
        label="Poză de profil",
        help_text="Opțional. JPG, PNG sau WEBP, maximum 2 MB.",
        error_messages={"invalid_image": "Fișierul ales nu este o imagine validă."},
    )
    limba_preferata = forms.ChoiceField(
        required=False,
        label="Limba preferată",
        choices=[("", "Nespecificată")] + Profil.Limba.choices,
        error_messages={"invalid_choice": "Limba aleasă nu este în listă."},
    )

    def clean_first_name(self):
        prenume = self.cleaned_data.get("first_name", "")
        if not prenume[:1].isupper():
            raise forms.ValidationError("Prenumele trebuie să înceapă cu literă mare.")
        if not all(c.isalpha() or c in " -" for c in prenume):
            raise forms.ValidationError(
                "Prenumele poate conține doar litere, spații și cratimă."
            )
        return prenume

    def clean_telefon(self):
        telefon = self.cleaned_data.get("telefon", "").replace(" ", "")
        if telefon:
            cifre = telefon[1:] if telefon.startswith("+") else telefon
            if not cifre.isdigit() or not 9 <= len(cifre) <= 15:
                raise forms.ValidationError(
                    "Telefonul trebuie să aibă între 9 și 15 cifre, "
                    "opțional cu + la început."
                )
        return telefon

    def clean_data_nasterii(self):
        data = self.cleaned_data.get("data_nasterii")
        if data:
            azi = date.today()
            if data > azi:
                raise forms.ValidationError("Data nașterii nu poate fi în viitor.")
            if data.year < 1900:
                raise forms.ValidationError("Data nașterii pare nerealistă.")
            varsta = azi.year - data.year - ((azi.month, azi.day) < (data.month, data.day))
            if varsta < 14:
                raise forms.ValidationError("Trebuie să ai cel puțin 14 ani.")
        return data

    def clean_adresa_implicita(self):
        adresa = self.cleaned_data.get("adresa_implicita", "").strip()
        if adresa and len(adresa) < 5:
            raise forms.ValidationError(
                "Adresa trebuie să aibă cel puțin 5 caractere."
            )
        return adresa

    def clean_poza_profil(self):
        poza = self.cleaned_data.get("poza_profil")
        if poza:
            if poza.size > 2 * 1024 * 1024:
                raise forms.ValidationError("Poza nu poate depăși 2 MB.")
            if poza.content_type not in ("image/jpeg", "image/png", "image/webp"):
                raise forms.ValidationError("Sunt acceptate doar JPG, PNG sau WEBP.")
        return poza

    def date_profil(self):
        return {
            nume: self.cleaned_data.get(nume) or None for nume in CAMPURI_PROFIL
        }


class InregistrareForm(CampuriProfil, UserCreationForm):
    error_messages = {
        "password_mismatch": "Cele două parole nu coincid.",
    }

    field_order = [
        "username",
        "first_name",
        "last_name",
        "email",
        "password1",
        "password2",
        "newsletter",
        *CAMPURI_PROFIL,
    ]

    class Meta(UserCreationForm.Meta):
        model = Utilizator
        fields = ("username", "first_name", "last_name", "email", "newsletter")
        labels = {
            "username": "Nume de utilizator",
            "first_name": "Prenume",
            "last_name": "Nume",
            "email": "Adresa de e-mail",
            "newsletter": "Vreau să primesc newsletter",
        }
        error_messages = {
            "username": {
                "required": "Numele de utilizator este obligatoriu.",
                "unique": "Acest nume de utilizator este deja folosit.",
            },
            "first_name": {"required": "Prenumele este obligatoriu."},
            "last_name": {"required": "Numele este obligatoriu."},
            "email": {
                "required": "Adresa de e-mail este obligatorie.",
                "invalid": "Introdu o adresă de e-mail validă.",
                "unique": "Există deja un cont cu această adresă de e-mail.",
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True
        self.fields["password1"].label = "Parola"
        self.fields["password2"].label = "Confirmă parola"
        self.fields["password1"].help_text = (
            "Minim 8 caractere, nu doar cifre și nu o parolă prea comună."
        )
        self.fields["password2"].help_text = "Scrie din nou aceeași parolă."

    def save(self, commit=True):
        utilizator = super().save(commit=commit)

        date_profil = self.date_profil()
        if commit and any(date_profil.values()):
            Profil.objects.create(utilizator=utilizator, **date_profil)

        return utilizator


class EditareProfilForm(CampuriProfil, forms.ModelForm):
    field_order = [
        "first_name",
        "last_name",
        "email",
        "newsletter",
        *CAMPURI_PROFIL,
    ]

    class Meta:
        model = Utilizator
        fields = ("first_name", "last_name", "email", "newsletter")
        labels = {
            "first_name": "Prenume",
            "last_name": "Nume",
            "email": "Adresa de e-mail",
            "newsletter": "Vreau să primesc newsletter",
        }
        error_messages = {
            "first_name": {"required": "Prenumele este obligatoriu."},
            "last_name": {"required": "Numele este obligatoriu."},
            "email": {
                "required": "Adresa de e-mail este obligatorie.",
                "invalid": "Introdu o adresă de e-mail validă.",
                "unique": "Există deja un cont cu această adresă de e-mail.",
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True
        self.fields["poza_profil"].help_text = (
            "Opțional. JPG, PNG sau WEBP, maximum 2 MB. "
            "Dacă nu alegi altă poză, rămâne cea actuală."
        )

        self.profil = None
        if self.instance.pk:
            self.profil = Profil.objects.filter(utilizator=self.instance).first()
        if self.profil:
            for nume in CAMPURI_PROFIL:
                if nume != "poza_profil":
                    self.initial.setdefault(nume, getattr(self.profil, nume))

    def save(self, commit=True):
        utilizator = super().save(commit=commit)
        if not commit:
            return utilizator

        date_profil = self.date_profil()
        if self.profil:
            for nume, valoare in date_profil.items():
                if nume == "poza_profil" and valoare is None:
                    continue
                setattr(self.profil, nume, valoare)
            self.profil.save()
        elif any(date_profil.values()):
            Profil.objects.create(utilizator=utilizator, **date_profil)

        return utilizator


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Numele de utilizator sau parola sunt greșite. Verifică și încearcă din nou.",
        "inactive": "Acest cont este dezactivat.",
    }

    ramane_logat = forms.BooleanField(
        required=False,
        initial=False,
        label="Ține-mă minte o zi",
        help_text="Dacă bifezi, rămâi autentificat 24 de ore. Altfel, "
                  "te deconectezi când închizi browserul.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Nume de utilizator"
        self.fields["password"].label = "Parola"

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.email_confirmat and not user.is_superuser:
            self.utilizator_neconfirmat = user
            raise forms.ValidationError(
                "Adresa ta de e-mail nu a fost confirmată încă. Verifică e-mailul "
                "primit (și folderul Spam) și apasă pe linkul de confirmare.",
                code="email_neconfirmat",
            )


class SchimbareParolaForm(PasswordChangeForm):
    error_messages = {
        "password_mismatch": "Cele două parole noi nu coincid.",
        "password_incorrect": "Parola curentă este greșită.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Parola curentă"
        self.fields["new_password1"].label = "Parola nouă"
        self.fields["new_password2"].label = "Confirmă parola nouă"
        self.fields["new_password1"].help_text = (
            "Minim 8 caractere, nu doar cifre și nu o parolă prea comună."
        )
        self.fields["new_password2"].help_text = "Scrie din nou aceeași parolă."

    def clean_new_password1(self):
        parola_noua = self.cleaned_data.get("new_password1")
        if parola_noua and self.user.check_password(parola_noua):
            raise forms.ValidationError(
                "Parola nouă trebuie să fie diferită de cea curentă."
            )
        return parola_noua
