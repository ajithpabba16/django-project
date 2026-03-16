import logging

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpRequest
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone

from .models import BlogPost, Category, MenuItem, Order, OrderItem, UserProfile
from .forms import (
    NewBlogPostForm, EditBlogPostForm,
    MenuItemForm, CategoryForm,
    OrderNotesForm, OrderStatusForm,
    RegistrationForm, LoginForm,
)

logger = logging.getLogger(__name__)


# ─── Home ────────────────────────────────────────────────────────────────────

def index(request: HttpRequest):
    """Coffee shop homepage. Shows a few available menu items as highlights."""
    featured_items = MenuItem.objects.filter(available=True)[:3]
    context = {'featured_items': featured_items}
    return render(request, 'myapp/index.html', context)


# ─── Menu ────────────────────────────────────────────────────────────────────

def menu_list(request: HttpRequest):
    """Display all menu categories and their items."""
    categories = Category.objects.prefetch_related('items').all()
    context = {'categories': categories}
    return render(request, 'myapp/menu_list.html', context)


@login_required
def menu_add(request: HttpRequest):
    """Staff-only view to add a new menu item (CREATE).
    Redirects non-staff users."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff can add menu items.')
        return redirect('myapp:menu_list')

    if request.method == 'POST':
        form = MenuItemForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Menu item added successfully.')
            return redirect('myapp:menu_list')
    else:
        form = MenuItemForm()
    return render(request, 'myapp/menu_add.html', {'form': form})


@login_required
def menu_edit(request: HttpRequest, item_id: int):
    """Staff-only view to edit an existing menu item (UPDATE)."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff can edit menu items.')
        return redirect('myapp:menu_list')

    item = get_object_or_404(MenuItem, id=item_id)
    if request.method == 'POST':
        form = MenuItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{item.name}" updated successfully.')
            return redirect('myapp:menu_list')
    else:
        form = MenuItemForm(instance=item)
    return render(request, 'myapp/menu_edit.html', {'form': form, 'item': item})


@login_required
def menu_delete(request: HttpRequest, item_id: int):
    """Staff-only view to delete a menu item (DELETE).
    Only accepts POST to prevent accidental deletion via GET."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff can delete menu items.')
        return redirect('myapp:menu_list')

    item = get_object_or_404(MenuItem, id=item_id)
    if request.method == 'POST':
        name = item.name
        item.delete()
        messages.success(request, f'"{name}" has been removed from the menu.')
        return redirect('myapp:menu_list')
    # Show a confirmation page on GET
    return render(request, 'myapp/menu_delete_confirm.html', {'item': item})


# ─── Orders ──────────────────────────────────────────────────────────────────

@login_required
def order_list(request: HttpRequest):
    """Show all orders for the current user.
    Staff see all orders; regular users see only their own."""
    if request.user.is_staff:
        orders = Order.objects.all().order_by('-created')
    else:
        orders = Order.objects.filter(user=request.user).order_by('-created')
    return render(request, 'myapp/order_list.html', {'orders': orders})


@login_required
def order_place(request: HttpRequest):
    """Allow logged-in users to place a new order (CREATE with transaction).
    This view uses a database transaction to create the Order record AND all
    OrderItem records at the same time — so either all succeed or none do."""
    available_items = MenuItem.objects.filter(available=True).select_related('category')

    if request.method == 'POST':
        notes_form = OrderNotesForm(request.POST)

        # Collect quantities submitted for each menu item
        # e.g. input name="qty_5" means 5 units of MenuItem with id=5
        selected_items = []
        for item in available_items:
            qty_key = f'qty_{item.id}'
            qty_val = request.POST.get(qty_key, '0').strip()
            try:
                qty = int(qty_val)
            except ValueError:
                qty = 0
            if qty > 0:
                selected_items.append((item, qty))

        # Server-side validation: at least one item must be selected
        if not selected_items:
            messages.error(request, 'Please select at least one item to order.')
        elif notes_form.is_valid():
            notes = notes_form.cleaned_data['notes']

            # Use a database transaction so Order + all OrderItems are saved atomically
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    notes=notes,
                    status='pending',
                )
                for menu_item, qty in selected_items:
                    OrderItem.objects.create(
                        order=order,
                        menu_item=menu_item,
                        quantity=qty,
                    )

            logger.info(f'New order #{order.id} placed by {request.user.username}')
            messages.success(request, f'Order #{order.id} placed! We will have it ready soon.')
            return redirect('myapp:order_list')
    else:
        notes_form = OrderNotesForm()

    context = {
        'available_items': available_items,
        'notes_form': notes_form,
    }
    return render(request, 'myapp/order_place.html', context)


@login_required
def order_cancel(request: HttpRequest, order_id: int):
    """Allow users to cancel (delete) their own pending order (DELETE).
    Staff can cancel any order."""
    order = get_object_or_404(Order, id=order_id)

    # Only the order owner or staff can cancel
    if order.user != request.user and not request.user.is_staff:
        messages.error(request, 'You can only cancel your own orders.')
        return redirect('myapp:order_list')

    if request.method == 'POST':
        order_id_display = order.id
        order.delete()
        messages.success(request, f'Order #{order_id_display} has been cancelled.')
        return redirect('myapp:order_list')

    return render(request, 'myapp/order_cancel_confirm.html', {'order': order})


@login_required
def order_update_status(request: HttpRequest, order_id: int):
    """Staff-only view to update order status (UPDATE operation).
    Regular users are redirected away."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff can update order status.')
        return redirect('myapp:order_list')

    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        form = OrderStatusForm(request.POST)
        if form.is_valid():
            order.status = form.cleaned_data['status']
            order.save()
            messages.success(request, f'Order #{order.id} status updated to "{order.get_status_display()}".')
            return redirect('myapp:order_list')
    else:
        form = OrderStatusForm(initial={'status': order.status})
    return render(request, 'myapp/order_update_status.html', {'order': order, 'form': form})


# ─── Blog Posts ──────────────────────────────────────────────────────────────

def blogpost_list(request: HttpRequest):
    """List all blog posts."""
    logger.info(f'Called blogpost_list() with {request.method}')
    all_posts = BlogPost.objects.all()
    return render(request, 'myapp/blogpost_list.html', {'blogpost_list': all_posts})


def blogpost_detail(request: HttpRequest, blogpost_id: int):
    """Show a single blog post."""
    blogpost = get_object_or_404(BlogPost, id=blogpost_id)
    return render(request, 'myapp/blogpost_detail.html', {'blogpost': blogpost})


@login_required
def blogpost_create(request: HttpRequest):
    """Create a new blog post. Staff only."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff can create blog posts.')
        return redirect('myapp:blogpost_list')

    if request.method == 'POST':
        logger.info(f'blogpost_create(): POST data: {request.POST}')
        form = NewBlogPostForm(request.POST, request.FILES)
        if form.is_valid():
            new_blogpost = BlogPost.objects.create(
                title=form.cleaned_data['title'],
                content=form.cleaned_data['content'],
                image=form.cleaned_data['image'],
                created=timezone.now(),
                last_edited=timezone.now(),
            )
            return redirect(f'/blogposts/{new_blogpost.id}/')
    else:
        form = NewBlogPostForm()
    return render(request, 'myapp/blogpost_create.html', {'new_blogpost_form': form})


@login_required
def blogpost_edit(request: HttpRequest, blogpost_id: int):
    """Edit an existing blog post. Staff only."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff can edit blog posts.')
        return redirect('myapp:blogpost_list')

    blogpost = get_object_or_404(BlogPost, id=blogpost_id)
    if request.method == 'POST':
        logger.info(f'blogpost_edit(): POST data: {request.POST}')
        form = EditBlogPostForm(request.POST, request.FILES)
        if form.is_valid():
            blogpost.content = form.cleaned_data['content']
            if blogpost.image and (form.cleaned_data['image'] == False or form.cleaned_data['image']):
                blogpost.image.delete()
                blogpost.image = None
            if form.cleaned_data['image']:
                blogpost.image = form.cleaned_data['image']
            blogpost.last_edited = timezone.now()
            blogpost.save()
            return redirect('myapp:blogpost_detail', blogpost.id)
    else:
        form = EditBlogPostForm(initial={'content': blogpost.content, 'image': blogpost.image})
    return render(request, 'myapp/blogpost_edit.html', {'blogpost': blogpost, 'edit_blogpost_form': form})


@login_required
def blogpost_delete(request: HttpRequest, blogpost_id: int):
    """Delete a blog post. Staff only."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff can delete blog posts.')
        return redirect('myapp:blogpost_list')

    blogpost = get_object_or_404(BlogPost, id=blogpost_id)
    blogpost.delete()
    return redirect('myapp:blogpost_list')


# ─── Authentication ───────────────────────────────────────────────────────────

def register_view(request: HttpRequest):
    """User registration view. Creates a new User and UserProfile.
    Any unauthenticated visitor can sign up."""
    if request.user.is_authenticated:
        return redirect('myapp:index')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            # Save the new User and also create their UserProfile
            user = form.save()
            UserProfile.objects.create(
                user=user,
                phone=form.cleaned_data.get('phone', ''),
                address=form.cleaned_data.get('address', ''),
            )
            # Log the user in immediately after registration
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('myapp:index')
    else:
        form = RegistrationForm()
    return render(request, 'myapp/register.html', {'form': form})


def login_view(request: HttpRequest):
    """User login view. Authenticates with username and password."""
    if request.user.is_authenticated:
        return redirect('myapp:index')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                # Redirect to the page the user was trying to visit, or home
                next_url = request.GET.get('next', 'myapp:index')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = LoginForm()
    return render(request, 'myapp/login.html', {'form': form})


def logout_view(request: HttpRequest):
    """Log the current user out and redirect to homepage."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('myapp:index')
