from django.contrib import admin
from .models import Order, OrderItem
from .models import Coupon


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "total_price",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "user__username",
    )

    inlines = [
        OrderItemInline
    ]


admin.site.register(OrderItem)
admin.site.register(Coupon)