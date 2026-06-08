from django.urls import path

from .views import (
    add_to_wishlist,
    remove_from_wishlist,
    wishlist_view
)

urlpatterns = [

    path(
        "",
        wishlist_view,
        name="wishlist"
    ),

    path(
        "add/<int:product_id>/",
        add_to_wishlist,
        name="add-to-wishlist"
    ),

    path(
        "remove/<int:product_id>/",
        remove_from_wishlist,
        name="remove-from-wishlist"
    ),
]