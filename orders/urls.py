from django.urls import path
from .views import checkout, my_orders, order_detail
from .views import checkout, my_orders, order_detail, invoice_view

urlpatterns = [
    path("checkout/", checkout, name="checkout"),
    path("my-orders/", my_orders, name="my-orders"),
    path("order/<int:order_id>/", order_detail, name="order-detail"),
    path("invoice/<int:order_id>/",invoice_view,name="invoice"),
]