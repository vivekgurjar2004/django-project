from django.shortcuts import (
    get_object_or_404,
    redirect,
    render
)

from django.contrib.auth.decorators import login_required

from products.models import Product
from .models import Wishlist


@login_required
def add_to_wishlist(
    request,
    product_id
):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    return redirect(
        "wishlist"
    )


@login_required
def remove_from_wishlist(
    request,
    product_id
):

    Wishlist.objects.filter(
        user=request.user,
        product_id=product_id
    ).delete()

    return redirect(
        "wishlist"
    )


@login_required
def wishlist_view(request):

    wishlist_items = Wishlist.objects.filter(
        user=request.user
    )

    return render(
        request,
        "wishlist/wishlist.html",
        {
            "wishlist_items": wishlist_items
        }
    )