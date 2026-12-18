from django.core.exceptions import ValidationError


def valideaza_pozitiv(valoare):
    if valoare <= 0:
        raise ValidationError(
            "Valoarea trebuie să fie strict pozitivă (mai mare decât 0).",
            code="nu_este_pozitiv",
        )


def valideaza_maxim_realist(valoare):
    if valoare > 500000:
        raise ValidationError(
            "Valoarea este nerealistă: maximul acceptat este 500000.",
            code="prea_mare",
        )