from django.shortcuts import render, redirect
from django.db.models import Avg
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.middleware.csrf import get_token
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
import json

from .models import NewsletterSubscription, ContactForm, MenuCategory, MenuItem, Cart, CartItem, ProductReview, UserOrder, Order
from .forms import SignUpForm, ProfileForm, UserPasswordChangeForm


def index(request):
    """Главная страница"""
    csrf_token = get_token(request)
    context = {
        'csrf_token': csrf_token,
    }
    return render(request, 'index.html', context)


class CustomLoginView(LoginView):
    template_name = 'login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    template_name = 'logged_out.html'
    next_page = '/'


def register(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация успешна. Вы вошли в систему.')
            return redirect('profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = SignUpForm()
    return render(request, 'register.html', {'form': form})


@login_required
def profile(request):
    """Личный кабинет пользователя"""
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Информация обновлена.')
            return redirect('profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки.')
    else:
        form = ProfileForm(instance=request.user)
    
    # Get user subscription status
    is_subscribed = NewsletterSubscription.objects.filter(email=request.user.email).exists()
    
    context = {
        'form': form,
        'is_subscribed': is_subscribed,
    }
    return render(request, 'profile.html', context)


@login_required
def change_password(request):
    """Изменение пароля"""
    if request.method == 'POST':
        form = UserPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Update session after password change
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)
            messages.success(request, 'Пароль успешно изменен!')
            return redirect('profile')
        else:
            messages.error(request, 'Ошибка при изменении пароля.')
    else:
        form = UserPasswordChangeForm(request.user)
    
    return render(request, 'change_password.html', {'form': form})


@require_http_methods(["POST"])
def subscribe_newsletter(request):
    """Обработка подписки на newsletter"""
    try:
        data = json.loads(request.body)
        email = data.get('email', '').strip()
        name = data.get('name', '').strip()
        
        if not email:
            return JsonResponse({
                'status': 'error',
                'message': 'Email не может быть пустым'
            }, status=400)
        
        # Проверка если подписка уже существует
        if NewsletterSubscription.objects.filter(email=email).exists():
            return JsonResponse({
                'status': 'warning',
                'message': f'Email {email} уже подписан на новости'
            }, status=200)
        
        # Создание новой подписки
        subscription = NewsletterSubscription.objects.create(
            email=email,
            name=name if name else None
        )
        
        return JsonResponse({
            'status': 'success',
            'message': f'Спасибо за подписку! На {email} отправлено письмо с кодом скидки 20%',
            'subscriber_id': subscription.id
        }, status=201)
    
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'Ошибка при обработке данных'
        }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Ошибка сервера: {str(e)}'
        }, status=500)


@require_http_methods(["POST"])
def submit_contact_form(request):
    """Обработка контактной формы"""
    try:
        data = json.loads(request.body)
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        subject = data.get('subject', '').strip()
        message = data.get('message', '').strip()
        
        # Валидация
        if not all([name, email, subject, message]):
            return JsonResponse({
                'status': 'error',
                'message': 'Все поля должны быть заполнены'
            }, status=400)
        
        # Создание запроса
        contact = ContactForm.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Спасибо за сообщение! Мы ответим вам в течение 24 часов',
            'contact_id': contact.id
        }, status=201)
    
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'Ошибка при обработке данных'
        }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Ошибка сервера: {str(e)}'
        }, status=500)


def menu(request):
    """Страница меню с товарами"""
    categories = MenuCategory.objects.filter(is_active=True).prefetch_related('items')
    context = {
        'categories': categories,
    }
    return render(request, 'menu.html', context)


@require_http_methods(["GET"])
def api_menu(request):
    """API для получения меню в JSON"""
    category_id = request.GET.get('category')
    
    if category_id:
        items = MenuItem.objects.filter(category_id=category_id, is_available=True)
    else:
        items = MenuItem.objects.filter(is_available=True)
    
    data = {
        'items': [
            {
                'id': item.id,
                'name': item.name,
                'price': float(item.price),
                'description': item.description,
                'image_url': item.display_image_url,
                'is_popular': item.is_popular,
            }
            for item in items
        ]
    }
    
    return JsonResponse(data)


def get_or_create_cart(request):
    """Получить или создать корзину для сессии"""
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    cart, created = Cart.objects.get_or_create(session_key=session_key)
    return cart


@require_http_methods(["POST"])
def add_to_cart(request):
    """Добавить товар в корзину"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        quantity = data.get('quantity', 1)
        
        if not item_id:
            return JsonResponse({'status': 'error', 'message': 'Не указан ID товара'}, status=400)
        
        try:
            menu_item = MenuItem.objects.get(id=item_id, is_available=True)
        except MenuItem.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Товар не найден'}, status=404)
        
        cart = get_or_create_cart(request)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            menu_item=menu_item,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        cart_count = cart.items.count()
        
        return JsonResponse({
            'status': 'success',
            'message': f'{menu_item.name} добавлен в корзину',
            'cart_count': cart_count
        })
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Ошибка данных'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


def cart_view(request):
    """Просмотр корзины"""
    cart = get_or_create_cart(request)
    cart_items = cart.items.select_related('menu_item').all()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': cart.get_total_price(),
    }
    return render(request, 'cart.html', context)

@login_required
def user_orders(request):
    """История заказов пользователя"""
    orders = UserOrder.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'orders': orders,
    }
    return render(request, 'user_orders.html', context)

@require_http_methods(["POST"])
def update_cart_item(request):
    """Обновить количество товара в корзине"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        quantity = data.get('quantity', 1)
        
        if quantity < 1:
            return JsonResponse({'status': 'error', 'message': 'Количество должно быть больше 0'}, status=400)
        
        cart = get_or_create_cart(request)
        
        try:
            cart_item = CartItem.objects.get(cart=cart, id=item_id)
            cart_item.quantity = quantity
            cart_item.save()
            
            return JsonResponse({
                'status': 'success',
                'item_total': float(cart_item.get_total_price()),
                'cart_total': float(cart.get_total_price())
            })
        except CartItem.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Товар не найден в корзине'}, status=404)
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Ошибка данных'}, status=400)


@require_http_methods(["POST"])
def remove_from_cart(request):
    """Удалить товар из корзины"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        
        cart = get_or_create_cart(request)
        
        try:
            cart_item = CartItem.objects.get(cart=cart, id=item_id)
            cart_item.delete()
            
            return JsonResponse({
                'status': 'success',
                'cart_total': float(cart.get_total_price()),
                'cart_count': cart.items.count()
            })
        except CartItem.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Товар не найден в корзине'}, status=404)
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Ошибка данных'}, status=400)


def checkout(request):
    """Оформление заказа"""
    cart = get_or_create_cart(request)
    cart_items = cart.items.select_related('menu_item').all()
    total_price = cart.get_total_price()
    
    if not cart_items:
        messages.warning(request, 'Ваша корзина пуста')
        return redirect('cart')
    
    if request.method == 'POST':
        # Создание заказа
        customer_name = request.POST.get('customer_name')
        customer_email = request.POST.get('customer_email')
        customer_phone = request.POST.get('customer_phone', '')
        delivery_address = request.POST.get('delivery_address')
        notes = request.POST.get('notes', '')
        
        # Сохраняем данные товаров на момент заказа
        order_items = []
        for cart_item in cart_items:
            order_items.append({
                'id': cart_item.menu_item.id,
                'name': cart_item.menu_item.name,
                'price': float(cart_item.menu_item.price),
                'quantity': cart_item.quantity,
                'total': float(cart_item.get_total_price())
            })
        
        # Если пользователь авторизован, создаём агрегированный заказ пользователя
        user_order = None
        if request.user.is_authenticated:
            user_order = UserOrder.objects.create(
                user=request.user,
                items=order_items,
                total_price=total_price,
                customer_name=customer_name,
                customer_email=customer_email,
                customer_phone=customer_phone,
                delivery_address=delivery_address,
                notes=notes,
                status='pending'
            )
        
        # Создание заказа для каждого товара в корзине
        for cart_item in cart_items:
            Order.objects.create(
                customer_name=customer_name,
                customer_email=customer_email,
                customer_phone=customer_phone,
                coffee_type=cart_item.menu_item.name,
                quantity=cart_item.quantity,
                price=cart_item.get_total_price(),
                delivery_address=delivery_address,
                notes=notes,
                status='pending',
                user_order=user_order
            )
        
        # Очистка корзины
        cart.items.all().delete()
        
        messages.success(request, f'Заказ успешно оформлен! Мы отправили подтверждение на {customer_email}. Наш менеджер свяжется с вами в ближайшее время.')
        return redirect('index')
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': total_price,
    }
    return render(request, 'checkout.html', context)
@require_http_methods(["GET"])
def cart_count(request):
    """Получить количество товаров в корзине"""
    cart = get_or_create_cart(request)
    count = cart.items.count()
    return JsonResponse({'count': count})


@require_http_methods(["POST"])
def add_product_review(request):
    """Добавить отзыв к товару"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        author_name = data.get('author_name', '').strip()
        author_email = data.get('author_email', '').strip()
        rating = data.get('rating', 5)
        comment = data.get('comment', '').strip()
        
        if not all([item_id, author_name, author_email, comment]):
            return JsonResponse({'status': 'error', 'message': 'Все поля обязательны'}, status=400)
        
        try:
            menu_item = MenuItem.objects.get(id=item_id, is_available=True)
        except MenuItem.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Товар не найден'}, status=404)
        
        review = ProductReview.objects.create(
            menu_item=menu_item,
            author_name=author_name,
            author_email=author_email,
            rating=rating,
            comment=comment,
            is_approved=False  # Требует модерации
        )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Спасибо за отзыв! Он будет опубликован после проверки.',
            'review_id': review.id
        })
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Ошибка данных'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@require_http_methods(["GET"])
def get_product_reviews(request, item_id):
    """Получить отзывы товара"""
    try:
        reviews = ProductReview.objects.filter(
            menu_item_id=item_id, 
            is_approved=True
        ).order_by('-created_at')[:10]  # Последние 10 одобренных отзывов
        
        data = {
            'reviews': [
                {
                    'id': review.id,
                    'author_name': review.author_name,
                    'rating': review.rating,
                    'comment': review.comment,
                    'created_at': review.created_at.strftime('%d.%m.%Y'),
                }
                for review in reviews
            ],
            'average_rating': reviews.aggregate(Avg('rating'))['rating__avg'] or 0,
            'total_reviews': reviews.count()
        }
        
        return JsonResponse(data)
    
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
