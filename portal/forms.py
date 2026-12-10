from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.LEARNER
        if commit:
            user.save()
        return user


class PaymentEmailForm(forms.Form):
    email = forms.EmailField(label="Email for your Paystack receipt")
