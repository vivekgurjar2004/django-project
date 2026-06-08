from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User
from .models import CustomerProfile

from vendors.models import VendorProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):

    if created:

        if instance.role == User.CUSTOMER:

            CustomerProfile.objects.create(
                user=instance
            )

        elif instance.role == User.VENDOR:

            VendorProfile.objects.create(
                user=instance
            )