from django.db import models
from django.core.validators import EmailValidator
from django.utils import timezone


class NewsletterSubscription(models.Model):
    """Модель для подписки на новости"""
    email = models.EmailField(unique=True, validators=[EmailValidator()])
    name = models.CharField(max_length=100, blank=True, null=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Подписка на новости"
        verbose_name_plural = "Подписки на новости"
        ordering = ['-subscribed_at']
    
    def __str__(self):
        return f"{self.email} - {self.subscribed_at.strftime('%d.%m.%Y')}"


class ContactForm(models.Model):
    """Модель для сохранения контактных форм"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Контактное сообщение"
        verbose_name_plural = "Контактные сообщения"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"


class Testimonial(models.Model):
    """Модель для отзывов клиентов"""
    RATING_CHOICES = [
        (5, '⭐⭐⭐⭐⭐ (5 звезд)'),
        (4, '⭐⭐⭐⭐ (4 звезды)'),
        (3, '⭐⭐⭐ (3 звезды)'),
        (2, '⭐⭐ (2 звезды)'),
        (1, '⭐ (1 звезда)'),
    ]
    
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100, blank=True, null=True)
    text = models.TextField()
    rating = models.IntegerField(choices=RATING_CHOICES, default=5)
    created_at = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.rating} звезд"


class Order(models.Model):
    """Модель для заказов кофе"""
    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('confirmed', 'Подтвержден'),
        ('preparing', 'Готовится'),
        ('delivery', 'В доставке'),
        ('completed', 'Завершён'),
        ('cancelled', 'Отменён'),
    ]
    
    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20, blank=True)
    
    coffee_type = models.CharField(max_length=100)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    delivery_address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    notes = models.TextField(blank=True, null=True)
    user_order = models.ForeignKey('UserOrder', on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    
    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.customer_name} ({self.status})"


class PricingPlan(models.Model):
    """Модель для тарифных планов"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2)
    yearly_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    features = models.TextField(help_text="Перечисли особенности через запятую")
    is_featured = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Тарифный план"
        verbose_name_plural = "Тарифные планы"
        ordering = ['monthly_price']
    
    def __str__(self):
        return f"{self.name} - {self.monthly_price}₽/месяц"


class Analytics(models.Model):
    """Модель для сбора аналитики"""
    page_view = models.CharField(max_length=100)
    user_agent = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    referrer = models.CharField(max_length=500, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Просмотр страницы"
        verbose_name_plural = "Просмотры страниц"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['page_view']),
        ]
    
    def __str__(self):
        return f"{self.page_view} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"


class MenuCategory(models.Model):
    """Категория меню"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Категория меню"
        verbose_name_plural = "Категории меню"
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """Товар в меню кофейни"""
    name = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name='items')
    price = models.DecimalField(max_digits=6, decimal_places=2)
    image_url = models.URLField(blank=True)
    is_available = models.BooleanField(default=True)
    is_popular = models.BooleanField(default=False, help_text="Показывать значок популярности")
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Товар меню"
        verbose_name_plural = "Товары меню"
        ordering = ['category', 'order', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.price}₽"

    @property
    def display_image_url(self):
        if self.image_url:
            return self.image_url

        name = self.name.lower()
        category = self.category.name.lower() if self.category else ''

        exact_images = {
            'bubble tea classic': '/static/images/items/bubble_tea_classic.svg',
            'bubble tea mango': 'https://images.unsplash.com/photo-1510626176961-4b32b9a63d01?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'bubble tea matcha': '/static/images/items/bubble_tea_matcha.svg',
            'bubble tea taro': '/static/images/items/bubble_tea_taro.svg',
            'айc-латте': 'https://images.unsplash.com/photo-1561020880-1409eb1c9f1e?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'айс-чай персик': 'https://images.unsplash.com/photo-1532635245-40d13d3b6a9d?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'американо': 'https://images.unsplash.com/photo-1497935586351-b67a49e012bf?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'американский кофе': 'https://images.unsplash.com/photo-1497935586351-b67a49e012bf?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'брауни': 'https://images.unsplash.com/photo-1548571923-81ca935f06ab?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'зеленый чай': 'https://images.unsplash.com/photo-1510626176961-4b32b9a63d01?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'капучино (большой)': 'https://images.unsplash.com/photo-1572442388796-11668a67e53d?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'капучино': 'https://images.unsplash.com/photo-1572442388796-11668a67e53d?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'круассан классический': 'https://images.unsplash.com/photo-1555507036-ab1f4038808a?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'круассан миндальный': 'https://images.unsplash.com/photo-1509520911802-7b8c0cf88c78?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'круассан': 'https://images.unsplash.com/photo-1555507036-ab1f4038808a?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'латте карамельный': 'https://images.unsplash.com/photo-1511920170033-f8396924c348?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'латте': 'https://images.unsplash.com/photo-1561047029-3000c68339ca?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'лимонад цитрус': 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'макарон ассорти (3 шт.)': 'https://images.unsplash.com/photo-1525351484163-7529414344d8?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'милкшейк ваниль': 'https://images.unsplash.com/photo-1494972308805-463bc619d34e?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'мокка': 'https://images.unsplash.com/photo-1509042239860-f550ce710b93?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'морковный торт': 'https://images.unsplash.com/photo-1542838132-92c53300491e?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'панна-котта': 'https://images.unsplash.com/photo-1599785209707-16cf8d4b028f?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'раф ванильный': 'https://images.unsplash.com/photo-1470337458703-46ad1756a187?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'тирамису': 'https://images.unsplash.com/photo-1599785209707-16cf8d4b028f?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'флет уайт': 'https://images.unsplash.com/photo-1509042239860-f550ce710b93?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'фраппе карамель': 'https://images.unsplash.com/photo-1510626176961-4b32b9a63d01?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'черный чай': 'https://images.unsplash.com/photo-1544787219-7f47ccb76574?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'чизкейк нью-йорк': 'https://images.unsplash.com/photo-1533134242443-d4fd215305ad?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'чизкейк': 'https://images.unsplash.com/photo-1533134242443-d4fd215305ad?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'эспрессо тоник': 'https://images.unsplash.com/photo-1498804103079-a6351b050096?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
            'эспрессо': 'https://images.unsplash.com/photo-1510591509098-f4fdc6d0ff04?ixlib=rb-4.0.3&w=520&h=360&fit=crop',
        }

        normalized_name = self.name.strip().lower()
        if normalized_name in exact_images:
            return exact_images[normalized_name]

        if 'кофе' in category or 'coffee' in category:
            return 'https://images.unsplash.com/photo-1511920170033-f8396924c348?ixlib=rb-4.0.3&w=520&h=360&fit=crop'
        if 'чай' in category:
            return 'https://images.unsplash.com/photo-1509042239860-f550ce710b93?ixlib=rb-4.0.3&w=520&h=360&fit=crop'
        if 'десерт' in category or 'dessert' in category:
            return 'https://images.unsplash.com/photo-1529059997568-6c582b9eb5d8?ixlib=rb-4.0.3&w=520&h=360&fit=crop'
        if 'напит' in category or 'drink' in category:
            return 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?ixlib=rb-4.0.3&w=520&h=360&fit=crop'

        return '/static/images/menu/default.svg'


class Cart(models.Model):
    """Корзина пользователя"""
    session_key = models.CharField(max_length=40, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Корзина {self.session_key}"
    
    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())


class CartItem(models.Model):
    """Элемент корзины"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Элемент корзины"
        verbose_name_plural = "Элементы корзины"
        unique_together = ['cart', 'menu_item']
    
    def __str__(self):
        return f"{self.menu_item.name} x{self.quantity}"
    
    def get_total_price(self):
        return self.menu_item.price * self.quantity


class ProductReview(models.Model):
    """Отзывы к товарам"""
    RATING_CHOICES = [
        (1, '⭐'),
        (2, '⭐⭐'),
        (3, '⭐⭐⭐'),
        (4, '⭐⭐⭐⭐'),
        (5, '⭐⭐⭐⭐⭐'),
    ]
    
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name='reviews')
    author_name = models.CharField(max_length=100)
    author_email = models.EmailField()
    rating = models.IntegerField(choices=RATING_CHOICES, default=5)
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Отзыв к товару"
        verbose_name_plural = "Отзывы к товарам"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Отзыв на {self.menu_item.name} от {self.author_name} ({self.rating}⭐)"


class UserOrder(models.Model):
    """Заказы пользователей (связанные с аккаунтами)"""
    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('confirmed', 'Подтвержден'),
        ('preparing', 'Готовится'),
        ('delivery', 'В доставке'),
        ('completed', 'Завершён'),
        ('cancelled', 'Отменён'),
    ]
    
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='orders')
    items = models.JSONField()  # Сохраняем данные товаров на момент заказа
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20, blank=True)
    delivery_address = models.TextField()
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Заказ пользователя"
        verbose_name_plural = "Заказы пользователей"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.user.username} ({self.status})"
