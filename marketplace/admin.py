from django.contrib import admin, messages
from django.db import transaction
from .models import Category, Product, ProductImage
#--
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0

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

    list_filter = (
        'status', 
        'category', 
        'created_at'
    )

    search_fields = (
        'title',
        'seller__username'
    )

    readonly_fields = (
        'seller',
        'status',
        'created_at',
        'updated_at'
    )

    inlines = [ProductImageInline]

    actions = ['approve_products', 'reject_products']

    @admin.action(description="Approve selected product listings")
    def approve_products(self, request, queryset):

        with transaction.atomic():

            count = queryset.filter(
                status='PENDING'
            ).update(status='APPROVED')

        self.message_user(
            request,
            f'{count} product listing approved.',
            messages.SUCCESS
        )

    @admin.action(description="Reject selected product listings")
    def reject_products(self, request, queryset):

        with transaction.atomic():

            count = queryset.filter(
                status='PENDING'
            ).update(status='REJECTED')

        self.message_user(
            request,
            f'{count} product listing rejected.',
            messages.WARNING
        )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = ('name',)
    search_fields = ('name',)


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):

    list_display = ('product', 'uploaded_at')
