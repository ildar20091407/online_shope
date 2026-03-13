from django.db.models import Q

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from .forms import RegisterForm, LoginForm, DeliveryForm, EditUserForm, EditCustomerForm, CommentForm
from .models import *

from django.core.paginator import Paginator
from django.contrib.auth import login as auth_login, logout
import stripe
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse




# Create your views here.
from .tests import filter_products


def main_page(request):
    # Получаем только корневые категории (без родителя)
    categories = Category.objects.filter(parent__isnull=True)
    category_data = {}

    for category in categories:
        # Берём товары самой категории (по желанию)
        category_products = Product.objects.filter(category=category).order_by('-created_at')[:4]

        # Берём подкатегории и для каждой — по 4 товара
        subcategory_data = {}
        for subcat in category.subcategories.all():
            products = Product.objects.filter(category=subcat).order_by('-created_at')[:4]
            subcategory_data[subcat] = products

        # Сохраняем всё в словарь
        category_data[category] = {
            'products': category_products,  # товары корневой категории
            'subcategories': subcategory_data,  # словарь {подкатегория: товары}
        }
    categories_1 = Category.objects.filter(parent__isnull=True)


    context = {
        'title': 'Главная страница',
        'category_data': category_data,
        'categories_1': categories_1,

    }
    return render(request, 'Totembo/main.html', context)


class ProductByCategory(ListView):
    model = Product
    context_object_name = 'products'  # В шаблоне будем использовать {% for product in products %}
    template_name = 'Totembo/watches.html'  # Укажите ваш путь к шаблону
    paginate_by = 8  # Django сам порежет товары на страницы

    def get_queryset(self):
        self.category = Category.objects.get(slug=self.kwargs['slug'])

        # Берём текущую категорию и её дочерние
        categories = Category.objects.filter(Q(pk=self.category.pk) | Q(parent=self.category))

        queryset = Product.objects.filter(category__in=categories)

        # Фильтрация по цвету
        color = self.request.GET.get('color')
        if color:
            queryset = queryset.filter(color_name=color)

        # Сортировка
        sort_by = self.request.GET.get('sort_by')
        if sort_by == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort_by == 'price_desc':
            queryset = queryset.order_by('-price')
        else:
            queryset = queryset.order_by('-created_at')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.category.title if self.category else "Каталог"
        if self.category:
            categories = Category.objects.filter(
                Q(pk=self.category.pk) | Q(parent=self.category)
            )
            base_qs = Product.objects.filter(category__in=categories)
        else:
            base_qs = Product.objects.all()

        context['colors'] = base_qs.values_list('color_name', flat=True).distinct()
        context['categories'] = Category.objects.all()
        context['query'] = self.request.GET

        return context



def product_detail(request, slug):

    product = get_object_or_404(Product, slug=slug)

    if request.method == 'POST':
        if request.user.is_authenticated:
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.product = product
                # Важно: используем профиль текущего пользователя
                comment.user = request.user.profile
                comment.save()
                return redirect('product_detail', slug=product.slug)
        else:
            return redirect('login')  # Или другая логика для гостей
    else:
        form = CommentForm()

    # 3. Получаем похожие товары (как у вас было)
    category = product.category
    category_products = Product.objects.filter(category=category).exclude(id=product.id).order_by('-created_at')[:4]

    category_data = {
        category: {
            'products': category_products
        }
    }

    context = {
        "product_detail": product,
        "category_data": category_data,
        "form": form,
        "comments": product.comments.all().order_by('-created_at')  # Добавили сами комментарии
    }

    return render(request, "Totembo/detail_page.html", context)


def login_register_view(request):
    if request.user.is_authenticated:
        return redirect('main')
    else:
        context = {
            'title': 'Авторизация/Регистрация',
            'log_form': LoginForm(),
            'reg_form': RegisterForm()
        }

        return render(request, 'components/auth.html', context)


def login_user_view(request):
    if not request.user.is_authenticated and request.method == 'POST':
        log_form = LoginForm(data=request.POST)
        if log_form.is_valid():
            user = log_form.get_user()
            if user:
                auth_login(request, user)
                return redirect('main')
        return redirect('auth')
    else:
        return redirect('main')


def register_user_view(request):
    if request.user.is_authenticated:
        return redirect('main')

    if request.method == 'POST':
        reg_form = RegisterForm(data=request.POST)
        if reg_form.is_valid():
            user = reg_form.save()

            Profile.objects.get_or_create(user=user)

            auth_login(request, user)
            return redirect('main')

        return redirect('auth')

    return redirect('auth')


def user_logout_view(request):
    logout(request)  # Просто вызываем встроенный логаут
    return redirect('main')


def add_remove_favorite(request, slug):
    if not request.user.is_authenticated:
        return redirect('main')
    else:
        user = request.user
        product = Product.objects.get(slug=slug)
        favorites = Favorite.objects.filter(user=user)  # []

        if product not in [i.product for i in favorites]:
            Favorite.objects.create(user=user, product=product)
        else:
            fav = Favorite.objects.get(user=user, product=product)
            fav.delete()

        next_page = request.META.get('HTTP_REFERER', 'main')
        return redirect(next_page)


class FavoriteListProduct(LoginRequiredMixin, ListView):
    model = Favorite
    template_name = 'Totembo/favorites.html'
    context_object_name = 'products'
    login_url = 'favorites'
    extra_context = {'title': 'Избанные товары'}

    def get_queryset(self):
        products = Favorite.objects.filter(user=self.request.user).order_by('-created_at')
        products = [i.product for i in products]
        return products


@login_required(login_url='auth')
def add_basket(request, slug):
    basket, created = Basket.objects.get_or_create(customer=request.user.profile)

    # 2. Получаем товар, который хотим добавить
    product = Product.objects.get(slug=slug)


    basket_item, created_item = ProductBasket.objects.get_or_create(basket=basket, product=product)
    basket_item.quantity += 1
    basket_item.save()

    return redirect('basket')  # Перенаправляем на страницу корзины


@login_required(login_url='auth')
def basket_view(request):
    basket = Basket.objects.get(customer=request.user.profile)

    if request.method == "POST":
        item_id = request.POST.get("item_id")
        quantity = request.POST.get("quantity")
        if item_id and quantity:
            basket_item = ProductBasket.objects.get(id=item_id, basket=basket)
            new_quantity = int(quantity)

            # если 0 — удаляем товар из корзины
            if new_quantity <= 0:
                basket_item.delete()
            else:
                # ограничиваем максимум количеством товара на складе
                max_quantity = basket_item.product.quantity
                basket_item.quantity = min(new_quantity, max_quantity)
                basket_item.save()

            return redirect("basket")

    products = basket.products.all()
    context = {
        "basket": basket,
        "products": products
    }
    return render(request, "Totembo/basket.html", context)


def clean_basket(request):
    basket = Basket.objects.get(customer=request.user.profile)
    basket.products.all().delete()
    return redirect('basket')


@login_required(login_url='auth')
def create_order(request):
    # 1. Получаем корзину сразу
    basket_obj = Basket.objects.filter(customer=request.user.profile).first()

    if not basket_obj or not basket_obj.products.exists():
        return redirect('basket')

    basket_items = basket_obj.products.all()
    form = DeliveryForm(request.POST or None)  # Инициализируем форму

    if request.method == 'POST':
        if form.is_valid():
            # Если DeliveryForm связана с моделью Order, можно просто:
            order = form.save(commit=False)
            order.user = request.user.profile
            order.save()

            # Переносим товары
            for item in basket_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    price=item.product.price,
                    quantity=item.quantity
                )
            total = sum(item.product.price * item.product.quantity for item in basket_items)
            order.total_price = total
            order.save()

            # Очистка корзины
            basket_items.delete()
            return redirect('payment_process', order_id=order.id)

    # Для GET или невалидной формы
    context = {
        'form': form,
        'basket': basket_items,
        'regions': Region.objects.all(),
        'cities': City.objects.all(),
    }
    return render(request, 'Totembo/order_form.html', context)


stripe.api_key = settings.STRIPE_SECRET_KEY


def payment_process(request, order_id):
    # Получаем заказ, который только что создала ваша функция create_order
    order = get_object_or_404(Order, id=order_id)

    # Формируем список товаров для Stripe
    line_items = []
    # Важно: используйте related_name или orderitem_set для получения товаров заказа
    for item in order.items.all():
        line_items.append({
            'price_data': {
                'currency': 'usd',  # Валюта (usd, eur и т.д.)
                'product_data': {
                    'name': item.product.title,
                },
                'unit_amount': int(item.price * 100),  # Цена в центах
            },
            'quantity': item.quantity,
        })

    # Создаем сессию оплаты
    checkout_session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=line_items,
        mode='payment',
        success_url=request.build_absolute_uri(reverse('payment_done')) + f"?order_id={order.id}",
        cancel_url=request.build_absolute_uri(reverse('payment_canceled')),
        metadata={'order_id': order.id}
    )

    return redirect(checkout_session.url, code=303)


def payment_done(request):
    order_id = request.GET.get('order_id')
    if order_id:
        order = get_object_or_404(Order, id=order_id)
        order.is_paid = True
        order.save()
    return render(request, 'Totembo/success.html')


def payment_canceled(request):
    return render(request, 'Totembo/canceled.html')




@login_required(login_url='auth')
def profile_customer(request):
    if request.method == 'POST':
        user_form = EditUserForm(request.POST, instance=request.user)
        customer_form = EditCustomerForm(request.POST, instance=request.user.profile)
        if user_form.is_valid() and customer_form.is_valid():
            user_form.save()
            customer_form.save()
            return redirect('profile')
    else:
        user_form = EditUserForm(instance=request.user)
        customer_form = EditCustomerForm(instance=request.user.profile)

    context = {
        'title': 'Ппрофиль покупателя',
        'user_form': user_form,
        'customer_form': customer_form,
        'order': Order.objects.filter(user=request.user.profile).last()
    }

    return render(request, 'Totembo/profile.html', context)


@login_required(login_url='auth')
def history_order_view(request):
    orders = Order.objects.filter(user=request.user.profile).order_by('-created_at')
    context = {
        'title': 'История заказов',
        'orders': orders
    }
    return render(request, 'Totembo/history.html', context)




