#!/usr/bin/env python3
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kofeynya.settings')
django.setup()

from main.models import MenuCategory, MenuItem

# Clear existing data
MenuItem.objects.all().delete()
MenuCategory.objects.all().delete()

# Create categories
coffee = MenuCategory.objects.create(name='Кофе', description='Различные виды кофе', order=1)
tea = MenuCategory.objects.create(name='Чай', description='Различные виды чая', order=2)
desserts = MenuCategory.objects.create(name='Десерты', description='Сладкие десерты', order=3)

# Add coffee items
MenuItem.objects.create(
    name='Эспрессо',
    description='Классический эспрессо двойной крепости',
    category=coffee,
    price=150,
    is_popular=True,
    order=1,
    image_url='https://images.unsplash.com/photo-1510591509098-f4fdc6d0ff04?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

MenuItem.objects.create(
    name='Капучино',
    description='Эспрессо с молочной пеной',
    category=coffee,
    price=200,
    is_popular=True,
    order=2,
    image_url='https://images.unsplash.com/photo-1572442388796-11668a67e53d?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

MenuItem.objects.create(
    name='Латте',
    description='Эспрессо с большой порцией молока',
    category=coffee,
    price=220,
    order=3,
    image_url='https://images.unsplash.com/photo-1561047029-3000c68339ca?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

MenuItem.objects.create(
    name='Американский кофе',
    description='Эспрессо с добавлением горячей воды',
    category=coffee,
    price=180,
    order=4,
    image_url='https://images.unsplash.com/photo-1497935586351-b67a49e012bf?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

# Add tea items
MenuItem.objects.create(
    name='Черный чай',
    description='Классический черный чай',
    category=tea,
    price=100,
    order=1,
    image_url='https://images.unsplash.com/photo-1544787219-7f47ccb76574?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

MenuItem.objects.create(
    name='Зеленый чай',
    description='Освежающий зеленый чай',
    category=tea,
    price=100,
    is_popular=True,
    order=2,
    image_url='https://images.unsplash.com/photo-1627435601361-ec25f5b1d0e5?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

# Add desserts
MenuItem.objects.create(
    name='Круассан',
    description='Хрустящий масляный круассан',
    category=desserts,
    price=120,
    order=1,
    image_url='https://images.unsplash.com/photo-1555507036-ab1f4038808a?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

MenuItem.objects.create(
    name='Чизкейк',
    description='Нежный американский чизкейк',
    category=desserts,
    price=280,
    is_popular=True,
    order=2,
    image_url='https://images.unsplash.com/photo-1533134242443-d4fd215305ad?ixlib=rb-4.0.3&w=400&h=300&fit=crop'
)

print("✓ Меню создано успешно!")
print(f"Категорий: {MenuCategory.objects.count()}")
print(f"Товаров: {MenuItem.objects.count()}")
