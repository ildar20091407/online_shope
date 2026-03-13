from django.contrib.auth.models import User
from django.db import models
from django.dispatch import receiver
from django.db.models.signals import post_save

# Create your models here.
from django.urls import reverse


class Category(models.Model):
    title = models.CharField(max_length=150, verbose_name='Название')
    slug = models.SlugField(unique=True, verbose_name='Слаг категории')
    icon = models.ImageField(upload_to='icons/', verbose_name='Иконка', null=True, blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, verbose_name='Родитель',
                               related_name='subcategories', null=True, blank=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('category', kwargs={'slug': self.slug})

    class Meta:
        verbose_name = 'Категорию'
        verbose_name_plural = 'Категории'


class Product(models.Model):
    title = models.CharField(max_length=200, verbose_name='Название товара')
    slug = models.SlugField(unique=True, verbose_name='Слаг товара')
    desc = models.TextField(verbose_name='Описание товара')
    price = models.IntegerField(verbose_name='Цена товара', default=1000)
    quantity = models.IntegerField(verbose_name='Кол-во товара', default=15)
    color_name = models.CharField(max_length=50, verbose_name='Название цвета')
    discount = models.IntegerField(default=0, verbose_name='Скидка')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='Категория',
                                 related_name='products')
    first_photo = models.ImageField(verbose_name='Фото', blank=True, null=True)
    Size = models.IntegerField(default=0, verbose_name='Размер')

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('product_detail', kwargs={'slug': self.slug})

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'


class ModelProduct(models.Model):
    title = models.CharField(max_length=150, verbose_name='Название модели')
    slug = models.SlugField(unique=True, verbose_name='Слаг модели')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Модель'
        verbose_name_plural = 'Модели товаров'


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    def __str__(self):
        return f'Избранный товар {self.product.title} покупателя {self.user.username}'

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранные товары'



class Basket(models.Model):
    customer = models.OneToOneField(Profile, on_delete=models.CASCADE, verbose_name='Покупатель')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    def __str__(self):
        return f'Корзина №:{self.pk} покупателя {self.customer.user.username}'

    # Реализовать методы для подсчёта стоимости корзины и кол-ва товаров
    @property
    def basket_price(self):
        list_products = self.products.all()
        total_price = sum([i.get_total_price for i in list_products])  # [800, 1000]
        return total_price

    @property
    def count_products(self):
        list_products = self.products.all()
        count = sum([i.quantity for i in list_products])  # [2, 1]
        return count

    class Meta:
        verbose_name = 'Корзину'
        verbose_name_plural = 'Корзины покупателей'


class ProductBasket(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    quantity = models.IntegerField(default=0, verbose_name='В кол-ве')
    basket = models.ForeignKey(Basket, on_delete=models.CASCADE, verbose_name='Корзина',
                               related_name='products')
    added_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')

    @property
    def get_total_price(self):
        return self.product.price * self.quantity

    @property
    def get_old_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f'Товар {self.product.title} корзины №:{self.basket.pk}'


    class Meta:
        verbose_name = 'Товар в корзину'
        verbose_name_plural = 'Товары корзин'


class Region(models.Model):
    region = models.CharField(max_length=100, verbose_name='Название Региона доставки')

    def __str__(self):
        return self.region

    class Meta:
        verbose_name = "Регион"
        verbose_name_plural = "Регионы"


class City(models.Model):
    region = models.ForeignKey(Region, on_delete=models.CASCADE, verbose_name='Региона доставки', related_name='cities', null=True, blank=True)
    city = models.CharField(max_length=100, verbose_name='Название Города доставки')

    def __str__(self):
        return self.city

    class Meta:
        verbose_name = "Города доставки"
        verbose_name_plural = "Города доставки"


class Order(models.Model):
    user = models.ForeignKey(Profile, on_delete=models.CASCADE, verbose_name='Пользователь')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    city = models.ForeignKey(City, on_delete=models.CASCADE, verbose_name='Город', null=True, blank=True)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, verbose_name='Регион', null=True, blank=True)
    address = models.CharField(max_length=100, verbose_name='Адрес', null=True, blank=True)
    name = models.CharField(max_length=100, verbose_name="Имя", null=True, blank=True)
    last_name = models.CharField(max_length=100, verbose_name="Фамилия", null=True, blank=True)
    phone = models.CharField(max_length=20, verbose_name="Телефон", null=True, blank=True)

    is_paid = models.BooleanField(default=False, verbose_name="Оплачено")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Цена при заказе")


    def __str__(self):
        return f'Заказ №{self.id} - {self.user}'

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)

    # Это самое важное поле: цена на момент покупки
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена при заказе")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")


    def str(self):
        return f"{self.product.name} ({self.quantity} шт.)"


class Comment(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(Profile, on_delete=models.CASCADE)
    text = models.TextField(verbose_name="Комментарий")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.user} - {self.product.title}'