from rest_framework.viewsets import ViewSet, ModelViewSet
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from products.models import Product
from .serializers import ProductSerializer
from accounts.models import User

from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from .serializers import RegisterSerializer
from rest_framework.permissions import IsAuthenticated
from accounts.models import CustomerProfile
from .serializers import CustomerProfileSerializer
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from orders.models import Cart, CartItem
from products.models import Product
from .serializers import CartSerializer
from orders.models import Coupon
from .serializers import ApplyCouponSerializer
from django.db import transaction
from orders.models import Order, OrderItem
from .serializers import OrderSerializer
from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet
from reviews.models import Review
from .serializers import ReviewSerializer
from wishlist.models import Wishlist
from .serializers import WishlistSerializer
from django.db.models import Sum, F

from .permissions import IsApprovedVendor, IsOwnerOrReadOnly
from .serializers import VendorDashboardSerializer
from .serializers import VendorOrderItemSerializer
from .serializers import OrderStatusSerializer


class ApiHomeViewSet(ViewSet):

    def list(self, request):

        return Response({
            "message": "DRF Marketplace API is working"
        })


class ProductViewSet(ModelViewSet):

    queryset = Product.objects.select_related(
        "category",
        "vendor").all().order_by("-created_at")

    serializer_class = ProductSerializer

    permission_classes = [
        IsAuthenticatedOrReadOnly
    ]

    filterset_fields = [
        "category",
        "is_available",
    ]

    search_fields = [
        "name",
        "description",
        "category__name",
    ]

    ordering_fields = [
        "price",
        "created_at",
        "name",
    ]

    def perform_create(self, serializer):

        serializer.save(
            vendor=self.request.user
        )


class RegisterViewSet(
    mixins.CreateModelMixin,
    GenericViewSet
):

    queryset = User.objects.all()

    serializer_class = RegisterSerializer

    permission_classes = []


class CustomerProfileViewSet(ViewSet):

    permission_classes = [
        IsAuthenticated
    ]

    def list(self, request):

        profile = request.user.customer_profile

        serializer = CustomerProfileSerializer(
            profile
        )

        return Response(
            serializer.data
        )

    def update(self, request, pk=None):

        profile = request.user.customer_profile

        serializer = CustomerProfileSerializer(
            profile,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data
            )

        return Response(
            serializer.errors,
            status=400
        )


class CartViewSet(ViewSet):

    permission_classes = [
        IsAuthenticated
    ]

    def list(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        serializer = CartSerializer(
            cart,
            context={"request": request}
        )

        return Response(serializer.data)

    @action(
        detail=False,
        methods=["post"],
        url_path="add"
    )
    def add_to_cart(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        product_id = request.data.get("product_id")
        quantity = int(request.data.get("quantity", 1))

        try:
            product = Product.objects.get(id=product_id)

        except Product.DoesNotExist:

            return Response(
                {
                    "error": "Product not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        if product.stock <= 0:

            return Response(
                {
                    "error": "Product is out of stock"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product
        )

        if created:
            cart_item.quantity = quantity
        else:
            cart_item.quantity += quantity

        cart_item.save()

        serializer = CartSerializer(
            cart,
            context={"request": request}
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(
        detail=False,
        methods=["patch"],
        url_path="update"
    )
    def update_cart_item(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        product_id = request.data.get("product_id")
        quantity = int(request.data.get("quantity", 1))

        try:
            cart_item = CartItem.objects.get(
                cart=cart,
                product_id=product_id
            )

        except CartItem.DoesNotExist:

            return Response(
                {
                    "error": "Cart item not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        if quantity <= 0:

            cart_item.delete()

        else:

            cart_item.quantity = quantity
            cart_item.save()

        serializer = CartSerializer(
            cart,
            context={"request": request}
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(
        detail=False,
        methods=["delete"],
        url_path="remove"
    )
    def remove_cart_item(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        product_id = request.data.get("product_id")

        try:
            cart_item = CartItem.objects.get(
                cart=cart,
                product_id=product_id
            )

        except CartItem.DoesNotExist:

            return Response(
                {
                    "error": "Cart item not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        cart_item.delete()

        serializer = CartSerializer(
            cart,
            context={"request": request}
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="apply-coupon"
    )
    def apply_coupon(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        serializer = ApplyCouponSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        coupon_code = serializer.validated_data[
            "coupon_code"
        ]

        try:

            coupon = Coupon.objects.get(
                code__iexact=coupon_code,
                active=True
            )

        except Coupon.DoesNotExist:

            return Response(
                {
                    "error": "Invalid or inactive coupon"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_total = 0

        for item in cart.items.all():

            cart_total += item.get_total_price()

        discount = (
            cart_total *
            coupon.discount_percent
        ) / 100

        final_total = cart_total - discount

        if final_total < 0:

            final_total = 0

        return Response(
            {
                "coupon_code": coupon.code,
                "discount_percent": coupon.discount_percent,
                "cart_total": cart_total,
                "discount": discount,
                "final_total": final_total,
            },
            status=status.HTTP_200_OK
        )


class CheckoutViewSet(ViewSet):

    permission_classes = [
        IsAuthenticated
    ]

    @action(
        detail=False,
        methods=["post"],
        url_path="place-order"
    )
    def place_order(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        cart_items = cart.items.all()

        if not cart_items.exists():

            return Response(
                {
                    "error": "Cart is empty"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            profile = request.user.customer_profile

        except Exception:

            return Response(
                {
                    "error": "Customer profile not found"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_total = 0

        for item in cart_items:
            cart_total += item.get_total_price()

        coupon_code = request.data.get(
            "coupon_code",
            ""
        ).strip()

        discount = 0

        if coupon_code:

            try:
                coupon = Coupon.objects.get(
                    code__iexact=coupon_code,
                    active=True
                )

                discount = (
                    cart_total *
                    coupon.discount_percent
                ) / 100

            except Coupon.DoesNotExist:

                return Response(
                    {
                        "error": "Invalid or inactive coupon"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        final_total = cart_total - discount

        if final_total < 0:
            final_total = 0

        with transaction.atomic():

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

            for item in cart_items:

                product = item.product

                if product.stock < item.quantity:

                    return Response(
                        {
                            "error": f"Not enough stock for {product.name}"
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    price=product.price,
                    quantity=item.quantity
                )

                product.stock -= item.quantity

                if product.stock <= 0:
                    product.stock = 0
                    product.is_available = False

                product.save()

            cart.items.all().delete()

        serializer = OrderSerializer(order)

        return Response(
            {
                "message": "Order placed successfully",
                "cart_total": cart_total,
                "discount": discount,
                "final_total": final_total,
                "order": serializer.data,
            },
            status=status.HTTP_201_CREATED
        )


class OrderViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):

    serializer_class = OrderSerializer

    permission_classes = [
        IsAuthenticated
    ]

    def get_queryset(self):

        return Order.objects.filter(
            user=self.request.user
        ).order_by("-created_at")


class ReviewViewSet(ModelViewSet):

    serializer_class = ReviewSerializer

    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsOwnerOrReadOnly
    ]

    def get_queryset(self):

        queryset = Review.objects.select_related(
            "user",
            "product").all().order_by("-created_at")

        product_id = self.request.query_params.get(
            "product_id"
        )

        if product_id:

            queryset = queryset.filter(
                product_id=product_id
            )

        return queryset

    def perform_create(self, serializer):

        serializer.save(
            user=self.request.user
        )


class WishlistViewSet(ViewSet):

    permission_classes = [
        IsAuthenticated
    ]

    def list(self, request):

        wishlist_items = Wishlist.objects.filter(
            user=request.user
        ).order_by("-created_at")

        serializer = WishlistSerializer(
            wishlist_items,
            many=True
        )

        return Response(serializer.data)

    @action(
        detail=False,
        methods=["post"],
        url_path="add"
    )
    def add_to_wishlist(self, request):

        product_id = request.data.get("product_id")

        try:
            product = Product.objects.get(
                id=product_id
            )

        except Product.DoesNotExist:

            return Response(
                {
                    "error": "Product not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )

        serializer = WishlistSerializer(
            wishlist_item
        )

        return Response(
            {
                "message": "Product added to wishlist",
                "item": serializer.data
            },
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=False,
        methods=["delete"],
        url_path="remove"
    )
    def remove_from_wishlist(self, request):

        product_id = request.data.get("product_id")

        try:
            wishlist_item = Wishlist.objects.get(
                user=request.user,
                product_id=product_id
            )

        except Wishlist.DoesNotExist:

            return Response(
                {
                    "error": "Wishlist item not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        wishlist_item.delete()

        return Response(
            {
                "message": "Product removed from wishlist"
            },
            status=status.HTTP_200_OK
        )


class VendorDashboardViewSet(ViewSet):

    permission_classes = [
        IsApprovedVendor
    ]

    def list(self, request):

        products = Product.objects.filter(
            vendor=request.user
        )

        total_products = products.count()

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
                item.price *
                item.quantity
            )

        serializer = VendorDashboardSerializer(
            {
                "total_products": total_products,
                "total_orders": total_orders,
                "total_revenue": total_revenue,
                "low_stock_count": low_stock_count,
            }
        )

        return Response(
            serializer.data
        )


class VendorProductViewSet(ModelViewSet):

    serializer_class = ProductSerializer

    permission_classes = [
        IsApprovedVendor
    ]

    def get_queryset(self):

        return Product.objects.filter(
            vendor=self.request.user
        ).order_by("-created_at")

    def perform_create(self, serializer):

        serializer.save(
            vendor=self.request.user
        )


class VendorOrderViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):

    serializer_class = VendorOrderItemSerializer

    permission_classes = [
        IsApprovedVendor
    ]

    def get_queryset(self):

        return Order.objects.filter(
            user=self.request.user).prefetch_related(
            "items",
            "items__product").order_by("-created_at")

    @action(
        detail=True,
        methods=["patch"],
        url_path="status"
    )
    def update_status(self, request, pk=None):

        order_item = self.get_object()

        serializer = OrderStatusSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        order_item.order.status = serializer.validated_data[
            "status"
        ]

        order_item.order.save()

        return Response(
            {
                "message": "Order status updated",
                "status": order_item.order.status,
            }
        )
