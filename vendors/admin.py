from django.contrib import admin

from .models import VendorProfile


@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "shop_name",
        "approved",
        "created_at",
    )

    list_filter = (
        "approved",
    )

    search_fields = (
        "user__username",
        "shop_name",
    )

    list_editable = (
        "approved",
    )