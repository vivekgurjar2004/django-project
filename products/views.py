from django.shortcuts import render, redirect
from django.core.paginator import Paginator

from .forms import ProductForm
from .models import Product, Category
from django.db.models import Sum
from orders.models import OrderItem
from reviews.models import Review
from reviews.forms import ReviewForm
from django.shortcuts import get_object_or_404
from orders.models import OrderItem, Coupon
from django.db.models import Q

from accounts.decorators import approved_vendor_required


@approved_vendor_required
def create_product(request):

    if request.method == "POST":

        form = ProductForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            product = form.save(commit=False)

            product.vendor = request.user

            product.save()

            return redirect("my-products")

    else:

        form = ProductForm()

    return render(
        request,
        "products/create_product.html",
        {
            "form": form
        }
    )


@approved_vendor_required
def my_products(request):

    products = Product.objects.filter(
        vendor=request.user
    )

    return render(
        request,
        "products/my_products.html",
        {
            "products": products
        }
    )


def product_list(request):

    products = Product.objects.all().order_by("-created_at")

    search_query = request.GET.get("search", "").strip()
    category = request.GET.get("category", "").strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    if category:
        products = products.filter(
            category__slug=category
        )

    paginator = Paginator(products, 6)

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "products/product_list.html",
        {
            "page_obj": page_obj,
            "search_query": search_query,
            "category": category,
            "categories": Category.objects.all(),
        }
    )

def product_detail(request, slug):

    product = Product.objects.get(
        slug=slug
    )

    reviews = Review.objects.filter(
        product=product
    ).order_by("-created_at")

    form = ReviewForm()

    average_rating = 0

    if reviews.exists():

        total = 0

        for review in reviews:
            total += review.rating

        average_rating = round(
            total / reviews.count(),
            1
        )

    return render(
        request,
        "products/product_detail.html",
        {
            "product": product,
            "reviews": reviews,
            "form": form,
            "average_rating": average_rating,
        }
    )


def add_to_cart(request, product_id):

    product = Product.objects.get(
        id=product_id
    )

    # Prevent adding out-of-stock products
    if product.stock <= 0:

        return redirect(
            "product-list"
        )

    cart = request.session.get(
        "cart",
        {}
    )

    if str(product_id) in cart:

        cart[str(product_id)][
            "qty"
        ] += 1

    else:

        cart[str(product_id)] = {

            "product_id": product.id,

            "name": product.name,

            "price": str(
                product.price
            ),

            "qty": 1,
        }

    request.session[
        "cart"
    ] = cart

    return redirect(
        "cart"
    )


def cart_view(request):

    cart = request.session.get("cart", {})

    total = 0

    for item in cart.values():
        total += float(item["price"]) * item["qty"]

    discount = 0
    final_total = total

    if request.method == "POST":

        coupon_code = request.POST.get("coupon_code", "").strip()

        try:
            coupon = Coupon.objects.get(
                code__iexact=coupon_code,
                active=True
            )

            discount = (total * coupon.discount_percent) / 100
            final_total = total - discount

            request.session["discount"] = discount
            request.session["final_total"] = final_total
            request.session["coupon_code"] = coupon.code

        except Coupon.DoesNotExist:
            discount = 0
            final_total = total

            request.session["discount"] = 0
            request.session["final_total"] = total
            request.session["coupon_code"] = ""

    return render(
        request,
        "products/cart.html",
        {
            "cart": cart,
            "total": total,
            "discount": discount,
            "final_total": final_total,
        }
    )
def remove_from_cart(
    request,
    product_id
):

    cart = request.session.get(
        "cart",
        {}
    )

    if str(product_id) in cart:

        del cart[
            str(product_id)
        ]

    request.session[
        "cart"
    ] = cart

    return redirect(
        "cart"
    )
@approved_vendor_required
def edit_product(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        vendor=request.user
    )

    if request.method == "POST":

        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():

            form.save()

            return redirect(
                "my-products"
            )

    else:

        form = ProductForm(
            instance=product
        )

    return render(
        request,
        "products/edit_product.html",
        {
            "form": form,
            "product": product
        }
    )
@approved_vendor_required
def delete_product(request, product_id):

    product = Product.objects.get(
        id=product_id,
        vendor=request.user
    )

    product.delete()

    return redirect(
        "my-products"
    )

@approved_vendor_required
def vendor_dashboard(request):

    products = Product.objects.filter(
        vendor=request.user
    )

    total_products = products.count()

    # Low stock products (stock <= 5)
    low_stock_count = products.filter(
        stock__lte=5
    ).count()

    order_items = OrderItem.objects.filter(
        product__vendor=request.user
    )

    total_orders = order_items.count()

    total_revenue = 0

    for item in order_items:

        total_revenue += (
            item.price * item.quantity
        )

    recent_orders = order_items.order_by(
        "-id"
    )[:10]

    return render(
        request,
        "products/vendor_dashboard.html",
        {
            "total_products": total_products,
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "low_stock_count": low_stock_count,
            "recent_orders": recent_orders,
        }
    )