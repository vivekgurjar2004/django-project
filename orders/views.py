from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .models import Order, OrderItem
from products.models import Product
from .utils import send_order_confirmation
from django.shortcuts import get_object_or_404


@login_required
def checkout(request):

    cart = request.session.get("cart", {})

    if not cart:
        return redirect("product-list")

    total = 0

    for item in cart.values():
        total += float(item["price"]) * item["qty"]

    discount = request.session.get("discount", 0)

    final_total = total - discount

    if final_total < 0:
        final_total = 0

    profile = request.user.customer_profile

    order = Order.objects.create(
    user=request.user,
    full_name=profile.full_name,
    phone_number=profile.phone_number,
    address=profile.address,
    city=profile.city,
    state=profile.state,
    pincode=profile.pincode,
    country=profile.country,
    total_price=final_total
)

    for item in cart.values():

        product = Product.objects.get(
            id=item["product_id"]
        )

        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=item["name"],
            price=item["price"],
            quantity=item["qty"]
        )

        product.stock -= item["qty"]

        if product.stock < 0:
            product.stock = 0

        product.save()

    send_order_confirmation(order)

    request.session["cart"] = {}
    request.session["discount"] = 0
    request.session["final_total"] = 0
    request.session["coupon_code"] = ""

    return render(
        request,
        "orders/order_success.html",
        {
            "order": order
        }
    )
@login_required
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "orders/my_orders.html",
        {
            "orders": orders
        }
    )


@login_required
def order_detail(request, order_id):

    order = Order.objects.get(
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "orders/order_detail.html",
        {
            "order": order
        }
    )


@login_required
def invoice_view(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "orders/invoice.html",
        {
            "order": order
        }
    )