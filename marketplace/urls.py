from django.urls import path
from . import views
#--
urlpatterns = [
    path(
        '',
        views.product_list,
        name='product_list'
    ),

    path(
        'create/',
        views.create_product,
        name='create_product'
    ),

    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),

    path(
        'seller/dashboard/',
        views.seller_dashboard,
        name='seller_dashboard'
    ),

    path(
        'seller/edit/<int:product_id>/',
        views.edit_product,
        name='edit_product'
    ),

    path(
        'seller/delete/<int:product_id>/',
        views.delete_product,
        name='delete_product'
    ),
    path(
        'seller/image/delete/<int:image_id>/',
        views.delete_product_image,
        name='delete_product_image'
    ),
    path(
        'seller/mark-sold/<int:product_id>/',
        views.mark_product_sold,
        name='mark_product_sold'
    ),
    path(
        'image/<int:image_id>/',
        views.product_image,
        name='product_image'
    ),
]