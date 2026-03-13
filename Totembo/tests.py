from django.test import TestCase

# Create your tests here.

def filter_products(request, products):
    cat = request.GET.get('cat')
    from_price = request.GET.get('from_price')
    to_price = request.GET.get('to_price')
    model = request.GET.get('model')
    if cat:
        products = products.filter(category__slug=cat)
    if from_price:
        products = products.filter(price__gte=from_price)
    if to_price:
        products = products.filter(price__lte=to_price)
    if model:
        products = products.filter(model__slug=model)

    return products
