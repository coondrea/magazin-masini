from django.db import migrations


def confirma_utilizatorii_existenti(apps, schema_editor):
    # Conturile create inainte de aceasta functionalitate nu au primit niciodata
    # un e-mail de confirmare, asa ca le marcam ca fiind deja confirmate.
    Utilizator = apps.get_model("app_magazin", "Utilizator")
    Utilizator.objects.update(email_confirmat=True)


class Migration(migrations.Migration):

    dependencies = [
        ("app_magazin", "0002_confirmare_email"),
    ]

    operations = [
        migrations.RunPython(confirma_utilizatorii_existenti, migrations.RunPython.noop),
    ]
