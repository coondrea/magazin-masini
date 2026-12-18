# Magazin Masini

Magazin online de vanzare a masinilor noi si second-hand, realizat cu Django (proiect pentru materia Django).

## Documentatie

[Documentatia proiectului (Google Docs)](https://docs.google.com/document/d/19TDaCG_4Ka9z9h9N74kIIuUX3kSSVCBdDWI3N5n0g7A/edit?tab=t.0)

## Diagrame

- `diagrame/diagrama_ER_lab2.drawio` - diagrama ER initiala
- `diagrame/diagrama_ER_lab6.drawio` - diagrama ER completata cu entitatile pentru utilizatori

## Rulare locala

1. Instaleaza dependintele: `pip install django psycopg pillow weasyprint schedule`
2. Creeaza baza de date PostgreSQL (vezi `creare_user.sql`).
3. Copiaza `.env.example` ca `.env` si completeaza parolele (fisierul `.env` nu se urca pe GitHub).
4. Aplica migrarile si porneste serverul:

```bash
python manage.py migrate
python manage.py runserver
```

Taskurile programate (stergerea conturilor neconfirmate, newsletter, curatarea sesiunilor, backup) se pornesc separat:

```bash
python ruleaza_taskuri.py
```
