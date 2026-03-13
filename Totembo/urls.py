from django.urls import path
from .views import *
from django.views.generic import TemplateView

urlpatterns = [
    path('', main_page, name='main'),
    path('category/<slug:slug>/', ProductByCategory.as_view(), name='category_detail'),
    path('product/<slug:slug>/', product_detail, name='product_detail'),
    path('authentication/', login_register_view, name='auth'),
    path('login/', login_user_view, name='login'),
    path('logout/', user_logout_view, name='logout'),
    path('register/', register_user_view, name='register'),
    path('action/favorite/<slug:slug>/', add_remove_favorite, name='action_fav'),
    path('favorites/', FavoriteListProduct.as_view(), name='favorite'),
    path('basket/<slug:slug>', add_basket, name='add_basket'),
    path('basket/', basket_view, name='basket'),
    path('clean_basket/', clean_basket, name='clean_basket'),
    path('order/create/', create_order, name='create_order'),
    path('payment/process/<int:order_id>/',  payment_process, name='payment_process'),
    path('payment/done/', payment_done, name='payment_done'),
    path('payment/canceled/', payment_canceled, name='payment_canceled'),
    path('profile/', profile_customer, name='profile_customer'),
    path('history/', history_order_view, name='history')
]
