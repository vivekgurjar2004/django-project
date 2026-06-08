from django.shortcuts import render
from django.shortcuts import redirect

from django.contrib import messages

from .forms import RegisterForm
from .decorators import (
    vendor_required,
    customer_required
)
from .decorators import approved_vendor_required

from django.contrib.auth.decorators import login_required
from .forms import CustomerProfileForm


def register_view(request):

    if request.method == "POST":

        form = RegisterForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Account created successfully."
            )

            return redirect("login")

    else:

        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {
            "form": form
        }
    )


@customer_required
def customer_dashboard(request):

    return render(
        request,
        "accounts/customer_dashboard.html"
    )


@vendor_required
def vendor_dashboard(request):

    return redirect(
        "/products/vendor/dashboard/"
    )


@login_required
def dashboard_redirect(request):

    if request.user.role == "vendor":

        return redirect(
            "vendor-dashboard"
        )

    return redirect(
        "customer-dashboard"
    )


@approved_vendor_required
def vendor_shop(request):

    return render(
        request,
        "accounts/vendor_shop.html"
    )

@customer_required
def edit_customer_profile(request):

    profile = request.user.customer_profile

    if request.method == "POST":

        form = CustomerProfileForm(
            request.POST,
            instance=profile
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Profile updated successfully."
            )
            return redirect("customer-dashboard")

    else:
        form = CustomerProfileForm(
            instance=profile
        )

    return render(
        request,
        "accounts/edit_customer_profile.html",
        {
            "form": form
        }
    )