from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

@receiver(post_save, sender=get_user_model(), dispatch_uid="semnal_salvare_user")
def notifica_salvare_user(sender, instance, created, **kwargs):
    if kwargs.get('raw'):
        return

    if created:
        print(f"[SEMNAL post_save] A fost creat un utilizator nou: '{instance.username}' (ID: {instance.id}).")
    else:
        print(f"[SEMNAL post_save] Datele utilizatorului '{instance.username}' au fost actualizate.")