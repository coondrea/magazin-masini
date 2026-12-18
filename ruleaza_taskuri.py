import os
import sys
import time

import django
import schedule

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "magazin_masini.settings")
django.setup()

from django.conf import settings

from app_magazin import tasks

ZILE = {
    "luni": "monday",
    "marti": "tuesday",
    "miercuri": "wednesday",
    "joi": "thursday",
    "vineri": "friday",
    "sambata": "saturday",
    "duminica": "sunday",
}


def programeaza_taskuri():
    # 1. la fiecare K minute: sterge utilizatorii cu e-mail neconfirmat
    schedule.every(settings.K_STERGERE_NECONFIRMATI).minutes.do(
        tasks.sterge_utilizatori_neconfirmati
    )

    # 2. in ziua Z, la ora O: newsletter
    getattr(schedule.every(), ZILE[settings.Z_NEWSLETTER]).at(
        settings.O_NEWSLETTER
    ).do(tasks.trimite_newsletter)

    # 3a. la fiecare M minute: curata sesiunile expirate
    schedule.every(settings.M_CURATARE_SESIUNI).minutes.do(
        tasks.curata_sesiuni_expirate
    )

    # 3b. in ziua Z2, la ora O2: backup al bazei de date
    getattr(schedule.every(), ZILE[settings.Z2_BACKUP]).at(
        settings.O2_BACKUP
    ).do(tasks.backup_baza_de_date)


def run_scheduler():
    programeaza_taskuri()

    for job in schedule.get_jobs():
        print(f"{job.job_func.__name__}: următoarea rulare {job.next_run:%Y-%m-%d %H:%M:%S}")

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    try:
        print("Scheduler pornit. Apasă Ctrl+C pentru oprire.")
        run_scheduler()
    except KeyboardInterrupt:
        print("Scheduler oprit manual.")
        sys.exit()
