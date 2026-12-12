from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

USERNAME_LABEL = "Foydalanuvchi nomi"


class SignUpForm(UserCreationForm):
    email = forms.EmailField(label="Email", required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = USERNAME_LABEL
        self.fields["username"].help_text = (
            "150 ta belgigacha. Faqat harflar, raqamlar va @/./+/-/_ belgilari."
        )
        self.fields["password1"].help_text = (
            "Kamida 8 ta belgi, faqat raqamlardan iborat bo'lmasin va "
            "juda oddiy parol bo'lmasin."
        )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Bu email bilan akkaunt allaqachon mavjud.")
        return email


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = USERNAME_LABEL
