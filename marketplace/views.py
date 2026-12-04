from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from .models import Product, ProductImage
from .forms import ProductForm
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Product, ProductImage, Category
from django.views.decorators.http import require_POST
from django.http import FileResponse, Http404
from mimetypes import guess_type
#--
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_IMAGES_PER_PRODUCT = 5

def validate_product_images(uploaded_images, existing_count=0):
    if existing_count + len(uploaded_images) > MAX_IMAGES_PER_PRODUCT:
        return None, f'A product can have a maximum of {MAX_IMAGES_PER_PRODUCT} images.'

    image_field = forms.ImageField()
    validated_images = []

    try:
        for image in uploaded_images:
            if image.size > MAX_IMAGE_SIZE:
                return None, 'Each image must be 5 MB or smaller.'

            validated_images.append(image_field.clean(image))

    except forms.ValidationError as error:
        return None, error.messages[0]

    return validated_images, None

def product_image(request, image_id):
    image = get_object_or_404(
        ProductImage.objects.select_related(
            'product',
            'product__seller'
        ),
        id=image_id
    )

    product = image.product

    # Administrators and the listing owner can access all their images.
    is_owner = (
        request.user.is_authenticated
        and request.user == product.seller
    )

    is_admin = (
        request.user.is_authenticated
        and request.user.is_staff
    )

    if not is_owner and not is_admin:

        # Other users can only access approved listings.
        if product.status != 'APPROVED':
            raise Http404

        # Guests can access only the first two images.
        if not request.user.is_authenticated:
            allowed_images = list(
                product.images.order_by(
                    'uploaded_at', 'id'
                ).values_list('id', flat=True)[:2]
            )

            if image.id not in allowed_images:
                raise Http404

    content_type, _ = guess_type(image.image.name)

    response = FileResponse(
        image.image.open('rb'),
        content_type=content_type or 'application/octet-stream'
    )

    response['X-Content-Type-Options'] = 'nosniff'

    return response

@login_required
def create_product(request):
    if request.user.role != 'SELLER':
        messages.error(request, 'Only approved sellers can create product listings.')
        return redirect('home')

    if request.method == 'POST':
        form = ProductForm(request.POST)
        uploaded_images = request.FILES.getlist('images')

        validated_images, image_error = validate_product_images(
            uploaded_images
        )

        if image_error:
            messages.error(request, image_error)
            return render(
                request,
                'marketplace/create_product.html',
                {'form': form}
            )

        if not uploaded_images:
            messages.error(request, 'Please upload at least one image.')
            return render(
                request,
                'marketplace/create_product.html',
                {'form': form}
            )

        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.status = 'PENDING'
            product.save()

            for image in validated_images:
                ProductImage.objects.create(
                    product=product,
                    image=image
                )

            messages.success(
                request,
                'Your product has been submitted for administrator approval.'
            )
            return redirect('home')

    else:
        form = ProductForm()

    return render(
        request,
        'marketplace/create_product.html',
        {'form': form}
    )


def product_list(request):

    products = Product.objects.filter(
        status='APPROVED'
    ).select_related(
        'seller',
        'category'
    ).prefetch_related(
        'images'
    ).order_by('-created_at')

    # Get search query
    search_query = request.GET.get('q', '').strip()

    # Get selected category
    selected_category = request.GET.get('category', '').strip()

    # Search by product title or description
    if search_query:
        products = products.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Filter by category
    if selected_category:
        if selected_category.isdigit():
            products = products.filter(
                category_id=int(selected_category)
            )

    # Retrieve all available categories
    categories = Category.objects.all().order_by('name')

    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': selected_category,
    }

    return render(
        request,
        'marketplace/product_list.html',
        context
    )



def product_detail(request, product_id):

    product = get_object_or_404(
        Product.objects.prefetch_related('images'),
        id=product_id,
        status='APPROVED'
    )

    images = product.images.all()

    # Guests can only view the first two photographs
    if not request.user.is_authenticated:
        images = images[:2]

    return render(
        request,
        'marketplace/product_detail.html',
        {
            'product': product,
            'images': images
        }
    )


@login_required
def seller_dashboard(request):

    if request.user.role != 'SELLER':
        messages.error(request, 'You must be an approved seller.')
        return redirect('home')

    products = Product.objects.filter(
        seller=request.user
    ).prefetch_related(
        'images'
    ).order_by('-created_at')

    return render(
        request,
        'marketplace/seller_dashboard.html',
        {'products': products}
    )



@login_required
def edit_product(request, product_id):
    if request.user.role != 'SELLER':
        return redirect('home')

    product = get_object_or_404(
        Product,
        id=product_id,
        seller=request.user
    )

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        new_images = request.FILES.getlist('images')

        if form.is_valid():
            validated_images, image_error = validate_product_images(
                new_images,
                existing_count=product.images.count()
            )

            if image_error:
                form.add_error(None, image_error)

            else:
                form.save()

                for image in validated_images:
                    ProductImage.objects.create(
                        product=product,
                        image=image
                    )

                product.status = 'PENDING'
                product.save(update_fields=['status', 'updated_at'])

                messages.success(
                    request,
                    'Your product has been updated and submitted for approval.'
                )
                return redirect('seller_dashboard')

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        'marketplace/edit_product.html',
        {
            'form': form,
            'product': product
        }
    )

@login_required
@require_POST
def delete_product_image(request, image_id):
    if request.user.role != 'SELLER':
        return redirect('home')

    image = get_object_or_404(
        ProductImage,
        id=image_id,
        product__seller=request.user
    )

    product_id = image.product.id
    image.delete()

    return redirect('edit_product', product_id=product_id)



@login_required
@require_POST
def delete_product(request, product_id):

    if request.user.role != 'SELLER':
        return redirect('home')

    product = get_object_or_404(
        Product,
        id=product_id,
        seller=request.user
    )

    product.delete()

    messages.success(
        request,
        'Product listing deleted successfully.'
    )

    return redirect('seller_dashboard')

@login_required
@require_POST
def mark_product_sold(request, product_id):
    if request.user.role != 'SELLER':
        messages.error(request, "Only sellers can mark listings as sold.")
        return redirect('product_list')

    product = get_object_or_404(
        Product,
        id=product_id,
        seller=request.user,
        status='APPROVED'
    )

    product.status = 'SOLD'
    product.save(update_fields=['status'])

    messages.success(request, "Your listing has been marked as sold.")

    return redirect('seller_dashboard')