from django import forms
from django.contrib.auth.models import User

from .models import Category, Order, Region, City, Profile, Comment
from django_svg_image_form_field import SvgAndImageFormField
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        exclude = []
        field_classes = {
            'icon': SvgAndImageFormField,
        }


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))


class RegisterForm(UserCreationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    password1 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    password2 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    first_name = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    last_name = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    class Meta:
        model = User
        fields = ('username', 'password1', 'password2', 'first_name', 'last_name')


class DeliveryForm(forms.ModelForm):
    name = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    last_name = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    phone = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    address = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'contact__section-input',
        'style': 'width: 250px;'
    }))

    region = forms.ModelChoiceField(queryset=Region.objects.all(), empty_label='Выберите регион')

    city = forms.ModelChoiceField(queryset=City.objects.all(), empty_label='Выберите город')

    class Meta:
        model = Order
        fields = ('name', 'last_name', 'phone', 'address', 'region', 'city')

class EditUserForm(forms.ModelForm):
    user = forms.CharField(required=True, widget=forms.EmailInput(attrs={
        'class': 'contact__section-input'
    }))

    name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    last_name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    class Meta:
        model = User
        fields = ('user', 'name', 'last_name')



class EditCustomerForm(forms.ModelForm):
    phone = forms.CharField(required=True, widget=forms.TelInput(attrs={
        'class': 'contact__section-input'
    }))

    region = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    city = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    address = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))


    class Meta:
        model = Profile
        fields = ('phone', 'region', 'city', 'address')


class CommentForm(forms.ModelForm):
    # Если хотите стилизовать поле через виджет:
    text = forms.CharField(
        label="Ваш комментарий",
        widget=forms.TextInput(attrs={
            'class': 'contact__section-input',
            'placeholder': 'Введите текст...',
            'style': 'width: 600px; padding: 15px; border: 1pxsolid  # e0e0e0; border-radius: 0; outline: none; '
                     'font-style: italic;'
        })
    )

    class Meta:
        model = Comment
        fields = ('text',)

