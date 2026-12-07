from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from .models import ContentReport, ModSuggestion


class RegistroForm(UserCreationForm):
    email = forms.EmailField(label=_("Email address"), required=True)

    class Meta:
        model = User
        fields = ("username", "email")
        labels = {"username": _("Username")}
        help_texts = {"username": _("Up to 150 characters. Letters, digits and @/./+/-/_")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = _("Password")
        self.fields["password2"].label = _("Confirm password")
        self.fields["password1"].help_text = _("Choose a password that is hard to guess.")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("An account already uses this email address."))
        return email


class AccesoForm(AuthenticationForm):
    username = forms.CharField(label=_("Username"), max_length=150)
    password = forms.CharField(label=_("Password"), strip=False, widget=forms.PasswordInput)


class UserEmailForm(forms.ModelForm):
    email = forms.EmailField(label=_("Email address"), required=True)

    class Meta:
        model = User
        fields = ("email",)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(_("An account already uses this email address."))
        return email


class ModSuggestionForm(forms.ModelForm):
    fax_number = forms.CharField(
        required=False,
        label="",
        widget=forms.TextInput(attrs={
            "tabindex": "-1", "autocomplete": "off", "aria-hidden": "true",
        }),
    )

    class Meta:
        model = ModSuggestion
        fields = ("title", "game", "source_url", "reason", "contact_email")
        labels = {
            "title": _("Mod name"),
            "game": _("Game"),
            "source_url": _("Link to the mod"),
            "reason": _("Why do you recommend it? (optional)"),
            "contact_email": _("Email for questions (optional)"),
        }
        widgets = {
            "reason": forms.Textarea(attrs={"rows": 4, "maxlength": 1200}),
        }

    def clean_contact_email(self):
        return self.cleaned_data["contact_email"].strip().lower()


class ContentReportForm(forms.ModelForm):
    fax_number = forms.CharField(
        required=False,
        label="",
        widget=forms.TextInput(attrs={
            "tabindex": "-1", "autocomplete": "off", "aria-hidden": "true",
        }),
    )

    class Meta:
        model = ContentReport
        fields = ("category", "details", "contact_email")
        labels = {
            "category": _("What is wrong?"),
            "details": _("What should we correct?"),
            "contact_email": _("Email for follow-up (optional)"),
        }
        help_texts = {
            "contact_email": _("Optional. We will only use it if we need to ask you something."),
        }
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "details": forms.Textarea(attrs={
                "class": "form-control", "rows": 4, "maxlength": 1200,
            }),
            "contact_email": forms.EmailInput(attrs={
                "class": "form-control", "autocomplete": "email",
            }),
        }

    def clean_contact_email(self):
        return self.cleaned_data["contact_email"].strip().lower()
