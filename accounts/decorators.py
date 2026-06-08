from django.shortcuts import redirect
from django.contrib import messages
from vendors.models import VendorProfile

def vendor_required(view_func):

    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:

            return redirect("login")

        if request.user.role != "vendor":

            messages.error(
                request,
                "Vendor access required."
            )

            return redirect("home")

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper


def customer_required(view_func):

    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:

            return redirect("login")

        if request.user.role != "customer":

            messages.error(
                request,
                "Customer access required."
            )

            return redirect("home")

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper





def approved_vendor_required(view_func):

    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect("login")

        if request.user.role != "vendor":
            messages.error(
                request,
                "Vendor account required."
            )
            return redirect("home")

        try:
            vendor_profile = request.user.vendor_profile

            if not vendor_profile.approved:

                messages.warning(
                    request,
                    "Your vendor account is pending approval."
                )

                return redirect("home")

        except VendorProfile.DoesNotExist:

            messages.error(
                request,
                "Vendor profile not found."
            )

            return redirect("home")

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper