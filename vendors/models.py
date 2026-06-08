from django.db import models
from django.conf import settings


class VendorProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vendor_profile"
    )

    shop_name = models.CharField(
        max_length=255,
        blank=True
    )

    shop_logo = models.ImageField(
        upload_to="vendors/",
        blank=True,
        null=True
    )

    shop_description = models.TextField(
        blank=True
    )

    approved = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.user.username