from django.contrib import admin
from .models import NewsletterSubscription, ContactForm, Testimonial, Order, UserOrder, PricingPlan, Analytics, MenuCategory, MenuItem


@admin.register(NewsletterSubscription)
class NewsletterSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['email', 'name', 'subscribed_at', 'is_active']
    list_filter = ['is_active', 'subscribed_at']
    search_fields = ['email', 'name']
    readonly_fields = ['subscribed_at']
    
    fieldsets = (
        ('Информация', {
            'fields': ('email', 'name')
        }),
        ('Статус', {
            'fields': ('is_active', 'subscribed_at')
        }),
    )


@admin.register(ContactForm)
class ContactFormAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'created_at', 'is_read']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('От кого', {
            'fields': ('name', 'email')
        }),
        ('Сообщение', {
            'fields': ('subject', 'message')
        }),
        ('Статус', {
            'fields': ('is_read', 'created_at')
        }),
    )
    
    def has_delete_permission(self, request):
        return request.user.is_superuser


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['name', 'rating', 'is_published', 'created_at']
    list_filter = ['rating', 'is_published', 'created_at']
    search_fields = ['name', 'text']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Клиент', {
            'fields': ('name', 'role')
        }),
        ('Отзыв', {
            'fields': ('text', 'rating')
        }),
        ('Публикация', {
            'fields': ('is_published', 'created_at')
        }),
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'coffee_type', 'status', 'price', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['customer_name', 'customer_email', 'coffee_type']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['mark_as_confirmed', 'mark_as_preparing', 'mark_as_delivery', 'mark_as_completed', 'mark_as_cancelled']

    def _update_status(self, request, queryset, status, action_name):
        updated = queryset.update(status=status)
        UserOrder.objects.filter(orders__in=queryset).distinct().update(status=status)
        self.message_user(request, f'{updated} заказ(ов) отмечено как "{action_name}".')

    def mark_as_confirmed(self, request, queryset):
        self._update_status(request, queryset, 'confirmed', 'Подтвержден')
    mark_as_confirmed.short_description = 'Подтвердить'

    def mark_as_preparing(self, request, queryset):
        self._update_status(request, queryset, 'preparing', 'Готовится')
    mark_as_preparing.short_description = 'Готовится'

    def mark_as_delivery(self, request, queryset):
        self._update_status(request, queryset, 'delivery', 'В доставке')
    mark_as_delivery.short_description = 'В доставке'

    def mark_as_completed(self, request, queryset):
        self._update_status(request, queryset, 'completed', 'Завершён')
    mark_as_completed.short_description = 'Завершён'

    def mark_as_cancelled(self, request, queryset):
        self._update_status(request, queryset, 'cancelled', 'Отменён')
    mark_as_cancelled.short_description = 'Отменён'

    fieldsets = (
        ('Клиент', {
            'fields': ('customer_name', 'customer_email', 'customer_phone')
        }),
        ('Заказ', {
            'fields': ('coffee_type', 'quantity', 'price')
        }),
        ('Доставка', {
            'fields': ('delivery_address', 'status')
        }),
        ('Дополнительно', {
            'fields': ('notes', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UserOrder)
class UserOrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'customer_email', 'status', 'total_price', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['customer_name', 'customer_email']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['mark_as_confirmed', 'mark_as_preparing', 'mark_as_delivery', 'mark_as_completed', 'mark_as_cancelled']

    def _update_status(self, request, queryset, status, action_name):
        updated = queryset.update(status=status)
        Order.objects.filter(user_order__in=queryset).update(status=status)
        self.message_user(request, f'{updated} заказ(ов) отмечено как "{action_name}".')

    def mark_as_confirmed(self, request, queryset):
        self._update_status(request, queryset, 'confirmed', 'Подтвержден')
    mark_as_confirmed.short_description = 'Подтвердить'

    def mark_as_preparing(self, request, queryset):
        self._update_status(request, queryset, 'preparing', 'Готовится')
    mark_as_preparing.short_description = 'Готовится'

    def mark_as_delivery(self, request, queryset):
        self._update_status(request, queryset, 'delivery', 'В доставке')
    mark_as_delivery.short_description = 'В доставке'

    def mark_as_completed(self, request, queryset):
        self._update_status(request, queryset, 'completed', 'Завершён')
    mark_as_completed.short_description = 'Завершён'

    def mark_as_cancelled(self, request, queryset):
        self._update_status(request, queryset, 'cancelled', 'Отменён')
    mark_as_cancelled.short_description = 'Отменён'

    fieldsets = (
        ('Пользователь', {
            'fields': ('user', 'customer_name', 'customer_email', 'customer_phone')
        }),
        ('Заказ', {
            'fields': ('items', 'total_price', 'status')
        }),
        ('Доставка', {
            'fields': ('delivery_address', 'notes')
        }),
        ('Система', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PricingPlan)
class PricingPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'monthly_price', 'yearly_price', 'is_featured']
    list_filter = ['is_featured', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Информация', {
            'fields': ('name', 'description')
        }),
        ('Цены', {
            'fields': ('monthly_price', 'yearly_price')
        }),
        ('Особенности', {
            'fields': ('features', 'is_featured')
        }),
        ('Система', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Analytics)
class AnalyticsAdmin(admin.ModelAdmin):
    list_display = ['page_view', 'ip_address', 'created_at']
    list_filter = ['page_view', 'created_at']
    search_fields = ['page_view', 'ip_address']
    readonly_fields = ['created_at', 'page_view', 'user_agent', 'ip_address', 'referrer']
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(MenuCategory)
class MenuCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'order', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Информация', {
            'fields': ('name', 'description')
        }),
        ('Параметры', {
            'fields': ('order', 'is_active')
        }),
        ('Система', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


class MenuItemInline(admin.TabularInline):
    model = MenuItem
    extra = 1
    fields = ['name', 'price', 'is_available', 'is_popular', 'order']


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_available', 'is_popular', 'order']
    list_filter = ['category', 'is_available', 'is_popular', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Информация', {
            'fields': ('name', 'description', 'category')
        }),
        ('Цена и доступность', {
            'fields': ('price', 'is_available', 'is_popular')
        }),
        ('Изображение', {
            'fields': ('image_url',)
        }),
        ('Настройки отображения', {
            'fields': ('order',)
        }),
        ('Система', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
