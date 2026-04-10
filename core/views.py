from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Order, OrderItem
import decimal


# ─── INDEX ──────────────────────────────────────────────────────────────────
def index(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    products = Product.objects.all()
    return render(request, 'core/user_dashboard.html', {'products': products})


# ─── AUTH ────────────────────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        uname      = request.POST.get('uname', '').strip()
        passw      = request.POST.get('pass', '')
        login_type = request.POST.get('login_type', 'user')   # 'user' | 'admin'

        user = authenticate(request, username=uname, password=passw)
        if user is None:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'core/login.html')

        # Enforce panel: admin panel requires staff flag
        if login_type == 'admin' and not (user.is_staff or user.is_superuser):
            messages.error(request, 'This account does not have admin privileges.')
            return render(request, 'core/login.html')

        # Enforce panel: user panel blocks staff login
        if login_type == 'user' and (user.is_staff or user.is_superuser):
            messages.error(request, 'Admin accounts must use the Admin Login panel.')
            return render(request, 'core/login.html')

        login(request, user)
        if user.is_staff or user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('index')

    return render(request, 'core/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    # Determine type from GET param or POST hidden field
    reg_type = request.GET.get('type', request.POST.get('reg_type', 'user'))
    if reg_type not in ('user', 'admin'):
        reg_type = 'user'

    if request.method == 'POST':
        uname = request.POST.get('uname', '').strip()
        passw = request.POST.get('pass', '')

        if not uname or not passw:
            messages.error(request, 'Username and password are required.')
        elif User.objects.filter(username=uname).exists():
            messages.error(request, 'Username already taken. Please choose another.')
        else:
            user = User.objects.create_user(username=uname, password=passw)
            if reg_type == 'admin':
                user.is_staff = True
                user.is_superuser = True
                user.save()
            messages.success(request, f'Account created! You can now log in as {reg_type}.')
            return redirect('login')

    return render(request, 'core/register.html', {'reg_type': reg_type})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


# ─── CART ────────────────────────────────────────────────────────────────────
@login_required
def add_to_cart(request, product_id):
    if request.method == 'POST':
        try:
            qty = int(request.POST.get('qty', 1))
        except (ValueError, TypeError):
            qty = 0

        if qty <= 0:
            messages.error(request, 'Please enter a valid quantity.')
            return redirect('index')

        product = get_object_or_404(Product, id=product_id)
        cart    = request.session.get('cart', {})
        pid     = str(product_id)
        cart[pid] = cart.get(pid, 0) + qty
        request.session['cart'] = cart
        messages.success(request, f'✓ {product.name} × {qty} added to cart.')
    return redirect('index')


@login_required
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    pid  = str(product_id)
    if pid in cart:
        del cart[pid]
        request.session['cart'] = cart
    return redirect('cart')


@login_required
def view_cart(request):
    cart       = request.session.get('cart', {})
    cart_items = []
    total      = decimal.Decimal('0.00')

    for pid, qty in cart.items():
        try:
            product  = Product.objects.get(id=int(pid))
            subtotal = product.price * qty
            total   += subtotal
            cart_items.append({'product': product, 'qty': qty, 'subtotal': subtotal})
        except Product.DoesNotExist:
            pass

    return render(request, 'core/cart.html', {'cart_items': cart_items, 'total': total})


# ─── CHECKOUT / INVOICE ──────────────────────────────────────────────────────
@login_required
def checkout(request):
    if request.method == 'POST':
        address = request.POST.get('address', '').strip()
        if not address:
            messages.error(request, 'Please enter a delivery address.')
            return redirect('cart')

        cart = request.session.get('cart', {})
        if not cart:
            messages.error(request, 'Your cart is empty.')
            return redirect('index')

        total = decimal.Decimal('0.00')
        order = Order.objects.create(user=request.user, address=address, total_amount=0)

        for pid, qty in cart.items():
            try:
                product  = Product.objects.get(id=int(pid))
                subtotal = product.price * qty
                total   += subtotal
                OrderItem.objects.create(
                    order        = order,
                    product      = product,
                    product_name = product.name,
                    quantity     = qty,
                    price        = product.price,
                )
            except Product.DoesNotExist:
                pass

        order.total_amount = total
        order.save()
        request.session['cart'] = {}
        return redirect('invoice', order_id=order.id)

    return redirect('cart')


@login_required
def invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'core/invoice.html', {'order': order})


# ─── ADMIN ───────────────────────────────────────────────────────────────────
@login_required
def admin_dashboard(request):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'You do not have admin access.')
        return redirect('index')
    products = Product.objects.all().order_by('id')
    orders   = Order.objects.all().order_by('-created_at')[:10]
    return render(request, 'core/admin_dashboard.html', {'products': products, 'orders': orders})


@login_required
def add_product(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('index')
    if request.method == 'POST':
        name  = request.POST.get('name', '').strip()
        desc  = request.POST.get('description', '').strip()
        price = request.POST.get('price', '').strip()
        if name and desc and price:
            try:
                Product.objects.create(name=name, description=desc, price=decimal.Decimal(price))
                messages.success(request, f'Product "{name}" added successfully.')
                return redirect('admin_dashboard')
            except Exception:
                messages.error(request, 'Invalid price value.')
        else:
            messages.error(request, 'All fields are required.')
    return render(request, 'core/add_product.html')


@login_required
def edit_product(request, product_id):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('index')
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        name  = request.POST.get('name', '').strip()
        desc  = request.POST.get('description', '').strip()
        price = request.POST.get('price', '').strip()
        if name and desc and price:
            try:
                product.name        = name
                product.description = desc
                product.price       = decimal.Decimal(price)
                product.save()
                messages.success(request, f'Product "{name}" updated.')
                return redirect('admin_dashboard')
            except Exception:
                messages.error(request, 'Invalid price value.')
        else:
            messages.error(request, 'All fields are required.')
    return render(request, 'core/edit_product.html', {'product': product})


@login_required
def delete_product(request, product_id):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('index')
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        name = product.name
        product.delete()
        messages.success(request, f'Product "{name}" deleted.')
    return redirect('admin_dashboard')
