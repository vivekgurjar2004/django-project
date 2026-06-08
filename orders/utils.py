from django.core.mail import send_mail
from django.conf import settings


def send_order_confirmation(order):

    items = order.items.all()

    product_details = ""

    for item in items:
        product_details += (
            f"{item.product_name} "
            f"(Qty: {item.quantity}) "
            f"₹{item.price}\n"
        )

    subject = f"Order #{order.id} Confirmed"

    message = f"""
Hello {order.user.username},

Thank you for your order.

Order ID: {order.id}

Products:
{product_details}

Total Amount: ₹{order.total_price}

Your order has been placed successfully.

Regards,
Marketplace Team
"""

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [order.user.email],
        fail_silently=False,
    )