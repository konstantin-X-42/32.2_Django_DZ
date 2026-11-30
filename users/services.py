import stripe
from django.conf import settings

# 32.2 передаем секретный API-ключ Stripe из настроек проекта
stripe.api_key = settings.STRIPE_API_KEY


# 32.2 сервисная функция создания продукта в системе Stripe
def create_stripe_product(product_name):
    product = stripe.Product.create(name=product_name)
    return product.id


# 32.2 сервисная функция создания цены в системе Stripe (сумма переводится в копейки умножением на 100)
def create_stripe_price(amount, product_id):
    price = stripe.Price.create(
        currency='rub',
        unit_amount=int(amount * 100),
        product=product_id,
    )
    return price.id


# 32.2 сервисная функция создания сессии оплаты в Stripe и получения ID сессии и ссылки на оплату
def create_stripe_session(price_id):
    session = stripe.checkout.Session.create(
        success_url='http://127.0.0',
        line_items=[{'price': price_id, 'quantity': 1}],
        mode='payment',
    )
    return session.id, session.url



# ------ ранее не корректно---

# import stripe
# from django.conf import settings
#
# # 32.2 передаем секретный API-ключ Stripe из настроек проекта
# stripe.api_key = settings.STRIPE_API_KEY
#
#
# # 32.2 сервисная функция создания продукта в системе Stripe
# def create_stripe_product(product_name):
#     product = stripe.Product.create(name=product_name)
#     return product.get('id')
#
#
# # 32.2 сервисная функция создания цены в системе Stripe (сумма переводится в копейки умножением на 100)
# def create_stripe_price(amount, product_id):
#     price = stripe.Price.create(
#         currency='rub',
#         unit_amount=int(amount * 100),
#         product=product_id,
#     )
#     return price.get('id')
#
#
# # 32.2 сервисная функция создания сессии оплаты в Stripe и получения ID сессии и ссылки на оплату
# def create_stripe_session(price_id):
#     session = stripe.checkout.Session.create(
#         success_url='http://127.0.0',
#         line_items=[{'price': price_id, 'quantity': 1}],
#         mode='payment',
#     )
#     return session.get('id'), session.get('url')
