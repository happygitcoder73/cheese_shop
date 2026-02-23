from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Product, Category, Cart, CartItem, Order, OrderItem
from .forms import RegisterForm, LoginForm, OrderForm, ProductForm
from home_cheese.settings import email_client
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def home(request):
    products = Product.objects.filter(available=True)[:6]
    return render(request, 'shop/home.html', {'products': products})

def product_list(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    return render(request, 'shop/product_list.html', {
        'products': products,
        'categories': categories
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    return render(request, 'shop/product_detail.html', {'product': product})

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'shop/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('home')
    else:
        form = LoginForm()
    return render(request, 'shop/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('home')

@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'shop/cart.html', {'cart': cart})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, available=True)
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(request, f'Количество товара "{product.name}" увеличено')
        else:
            messages.warning(request, f'Товара "{product.name}" нет в наличии в таком количестве')
    else:
        messages.success(request, f'Товар "{product.name}" добавлен в корзину')
    
    return redirect('cart')

@login_required
def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0 and quantity <= cart_item.product.stock:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Корзина обновлена')
        else:
            messages.error(request, 'Некорректное количество')
    
    return redirect('cart')

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'Товар "{product_name}" удален из корзины')
    return redirect('cart')

@login_required
@transaction.atomic
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    
    if cart.items.count() == 0:
        messages.warning(request, 'Ваша корзина пуста')
        return redirect('cart')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        print(request.POST)
        if form.is_valid():
            print("Validation successfull")
            order = form.save(commit=False)
            order.user = request.user
            order.total_price = cart.get_total_price()
            order.save()
            print("orders saved")

            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    price=item.product.price,
                    quantity=item.quantity
                )
                product = item.product
                product.stock -= item.quantity
                product.save()
            cart.items.all().delete()

            send_orders(order)

            messages.success(request, 'Заказ успешно оформлен!')
            return redirect('order_list')
    else:
        form = OrderForm(initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })
    
    return render(request, 'shop/checkout.html', {
        'form': form,
        'cart': cart
    })

@login_required
def order_list(request):
    orders = request.user.orders.all()
    return render(request, 'shop/order_list.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_detail.html', {'order': order})

@login_required
def add_product(request):
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для добавления товаров')
        return redirect('home')
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Товар "{product.name}" успешно добавлен')
            return redirect('product_detail', slug=product.slug)
    else:
        form = ProductForm()
    
    return render(request, 'shop/add_product.html', {'form': form})

def send_orders(orderInfo: Order):
    name = orderInfo.first_name
    email = orderInfo.email

    # Get order items
    items = OrderItem.objects.filter(order=orderInfo)
    for item in items:
        item.total = item.price * item.quantity

    # Prepare context for template
    context = {
        'order': orderInfo,
        'items': items,
    }

    # Render HTML template
    html_message = render_to_string('shop/order_notification.html', context)

    # Create plain text version
    plain_message = strip_tags(html_message)

    subject = f'Новый заказ #{orderInfo.id} от {name}'

    try:
        email_client.send(email, subject, plain_message, html_message)
        print("Email sent successfully")
    except Exception as e:
        print(f"Error sending email: {e}")        

def order_list(request):
    orders = Order.objects.all()  # or your specific query
    return render(request, 'shop/order_list.html', {'orders': orders})


