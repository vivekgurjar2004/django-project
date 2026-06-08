from django.shortcuts import (
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required

from products.models import Product

from .models import Review
from .forms import ReviewForm


@login_required
def add_review(
    request,
    product_id
):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    if request.method == "POST":

        Review.objects.update_or_create(
            product=product,
            user=request.user,
            defaults={
                "rating": request.POST.get("rating"),
                "comment": request.POST.get("comment")
            }
        )

    return redirect(
        "product-detail",
        slug=product.slug
    )