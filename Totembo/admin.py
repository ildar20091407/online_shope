from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import Category, Product, ModelProduct, Favorite, Profile, Basket, ProductBasket, Region, City, Order, \
    OrderItem, Comment
from .forms import CategoryForm

admin.site.register(Favorite)
admin.site.register(Profile)
admin.site.register(Basket)
admin.site.register(ProductBasket)
admin.site.register(Region)
admin.site.register(City)
admin.site.register(Comment)


# 1. Создаем класс для отображения товаров внутри заказа
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0  # Чтобы не создавались пустые строки для новых товаров
    readonly_fields = ['product', 'price', 'quantity']  # Запрещаем менять данные уже созданного заказа
    fields = ['product', 'quantity', 'price']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'total_price', 'is_paid', 'created_at']
    list_filter = ['is_paid', 'created_at']

    # Добавляем товары в заказ
    inlines = [OrderItemInline]


# Если вы уже регистрировали OrderItem отдельно, можете оставить или убрать:
# admin.site.register(OrderItem)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'parent', 'category_icon')
    list_display_links = ('title', )
    prepopulated_fields = {'slug': ('title', )}
    list_filter = ('parent',)
    form = CategoryForm

    def category_icon(self, obj):
        if obj.icon:
            try:
                return mark_safe(f'<img src="{obj.icon.url}" width="30" >')
            except:
                return 'no icon'
        return 'no icon'
    category_icon.short_description = 'Иконка'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'parent_category', 'quantity', 'discount', 'price', 'product_image')
    list_display_links = ('title', )
    prepopulated_fields = {'slug': ('title',)}
    list_filter = ('category', 'discount')
    list_editable = ('quantity', 'discount', 'price')

    def product_image(self, obj):
        if obj.first_photo:
            return mark_safe(f'<img src="{obj.first_photo.url}" width="60" >')
        return 'no image'
    product_image.short_description = 'Фото товара'

    def parent_category(self, obj):
        if obj.category and obj.category.parent:
            return obj.category.parent.title
        return '—'
    parent_category.short_description = 'Родительская категория'



@admin.register(ModelProduct)
class ModelProductAdmin(admin.ModelAdmin):
    list_display = ('title', )
    list_display_links = ('title', )
    prepopulated_fields = {'slug': ('title', )}
