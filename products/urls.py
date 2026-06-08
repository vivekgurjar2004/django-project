from django.urls import path

from .views import (
    product_list,
    product_detail,
    create_product,
    my_products,
    edit_product,
    add_to_cart,
    cart_view,
    remove_from_cart,
    vendor_dashboard,
    delete_product,
)

urlpatterns = [

    path(
        "cart/",
        cart_view,
        name="cart"
    ),

    path(
        "add-to-cart/<int:product_id>/",
        add_to_cart,
        name="add-to-cart"
    ),

    path(
        "remove-from-cart/<int:product_id>/",
        remove_from_cart,
        name="remove-from-cart"
    ),

    path(
        "vendor/dashboard/",
        vendor_dashboard,
        name="vendor-dashboard"
    ),

    path(
        "create/",
        create_product,
        name="create-product"
    ),

    path(
        "my-products/",
        my_products,
        name="my-products"
    ),

    path(
        "edit/<int:product_id>/",
        edit_product,
        name="edit-product"
    ),
    path(
    "delete/<int:product_id>/",
    delete_product,
    name="delete-product"
),

    path(
        "",
        product_list,
        name="product-list"
    ),

    path(
        "<slug:slug>/",
        product_detail,
        name="product-detail"
    ),
]