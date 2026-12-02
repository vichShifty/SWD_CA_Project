
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class TOTPCodeForm(forms.Form):

    code = forms.RegexField(
        regex=r'^\d{6}$',
        error_messages={
            'invalid': 'Enter a valid six-digit authentication code.'
        },
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter 6-digit code',
            'maxlength': '6',
            'inputmode': 'numeric',
            'autocomplete': 'one-time-code'
        })
    )
