
from django.contrib import admin
from .models import Category, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'seller',
        'category',
        'price',
        'status',
        'created_at'
    )

    list_filter = ('status', 'category', 'created_at')

    search_fields = (
        'title',
        'seller__username'
    )

    inlines = [ProductImageInline]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = ('name',)
    search_fields = ('name',)


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):

    list_display = ('product', 'uploaded_at')
