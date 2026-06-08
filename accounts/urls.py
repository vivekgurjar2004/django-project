from django.urls import path

from .views import (
    register_view,
    customer_dashboard,
    vendor_dashboard,
    dashboard_redirect,
    vendor_shop,
    edit_customer_profile,
)

urlpatterns = [

    path(
        "register/",
        register_view,
        name="register"
    ),

    path(
        "customer-dashboard/",
        customer_dashboard,
        name="customer-dashboard"
    ),

    path(
        "vendor-dashboard/",
        vendor_dashboard,
        name="vendor-dashboard"
    ),
    path(
    "dashboard/",
    dashboard_redirect,
    name="dashboard"
),

path(
    "vendor-shop/",
    vendor_shop,
    name="vendor-shop"
),
path(
    "customer-profile/edit/",
    edit_customer_profile,
    name="edit-customer-profile"
),
]