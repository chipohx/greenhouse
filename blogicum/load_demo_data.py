#!/usr/bin/env python
"""скрипт для загрузки демо данных в систему управления теплицами"""

import os
import django
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blogicum.settings')
django.setup()

from django.contrib.auth import get_user_model
from blog.models import Category, Location, Post, Comment, Harvest

User = get_user_model()


def load_demo_data():
    """загружаем демо данные"""
    
    # создаем агронома если его нет
    agronomist, _ = User.objects.get_or_create(
        username='agronomist',
        defaults={
            'email': 'agronomist@greenhouse.com',
            'first_name': 'Иван',
            'last_name': 'Петров'
        }
    )
    agronomist.set_password('password123')
    agronomist.save()
    
    # создаем работника
    worker, _ = User.objects.get_or_create(
        username='worker',
        defaults={
            'email': 'worker@greenhouse.com',
            'first_name': 'Мария',
            'last_name': 'Сидорова'
        }
    )
    worker.set_password('password123')
    worker.save()
    
    # создаем типы культур
    tomatoes = Category.objects.create(
        title='Томаты',
        description='Различные сорта томатов для закрытого грунта',
        slug='tomatoes',
        is_published=True
    )
    
    cucumbers = Category.objects.create(
        title='Огурцы',
        description='Тепличные огурцы',
        slug='cucumbers',
        is_published=True
    )
    
    peppers = Category.objects.create(
        title='Перец',
        description='Сладкий болгарский перец',
        slug='peppers',
        is_published=True
    )
    
    # создаем теплицы
    greenhouse1 = Location.objects.create(
        name='Теплица №1',
        area=500.00,
        category=tomatoes,
        is_published=True
    )
    
    greenhouse2 = Location.objects.create(
        name='Теплица №2',
        area=300.00,
        category=cucumbers,
        is_published=True
    )
    
    greenhouse3 = Location.objects.create(
        name='Теплица №3',
        area=400.00,
        category=peppers,
        is_published=True
    )
    
    # создаем графики работ
    now = datetime.now()
    
    # посев томатов
    post1 = Post.objects.create(
        title='Посев томатов черри',
        text='Посадка рассады томатов черри сорта "Сладкий миллион". Подготовить грунт, внести удобрения.',
        work_type='sowing',
        status='completed',
        pub_date=now - timedelta(days=30),
        author=agronomist,
        location=greenhouse1,
        category=tomatoes,
        resources_planned='Рассада - 200 шт, грунт - 50 кг, удобрения - 10 кг',
        is_published=True
    )
    
    # запись о выполнении посева
    Comment.objects.create(
        post=post1,
        author=worker,
        text='Посев выполнен согласно плану. Рассада здоровая, приживаемость хорошая.',
        resources_used='Использовано: рассада - 195 шт, грунт - 48 кг, удобрения - 9.5 кг',
        actual_date=now - timedelta(days=29)
    )
    
    # полив томатов
    post2 = Post.objects.create(
        title='Полив томатов',
        text='Капельный полив томатов. Проверить систему капельного орошения.',
        work_type='watering',
        status='planned',
        pub_date=now + timedelta(days=2),
        author=agronomist,
        location=greenhouse1,
        category=tomatoes,
        resources_planned='Вода - 500 л, проверка системы полива',
        is_published=True
    )
    
    # удобрение огурцов
    post3 = Post.objects.create(
        title='Подкормка огурцов',
        text='Внесение комплексных удобрений для огурцов. Использовать раствор NPK.',
        work_type='fertilizing',
        status='completed',
        pub_date=now - timedelta(days=5),
        author=agronomist,
        location=greenhouse2,
        category=cucumbers,
        resources_planned='Удобрения NPK - 15 кг, вода - 300 л',
        is_published=True
    )
    
    Comment.objects.create(
        post=post3,
        author=worker,
        text='Подкормка выполнена. Растения выглядят здоровыми.',
        resources_used='Использовано: NPK - 14 кг, вода - 280 л',
        actual_date=now - timedelta(days=4)
    )
    
    # сбор урожая огурцов
    post4 = Post.objects.create(
        title='Сбор урожая огурцов',
        text='Первый сбор урожая огурцов. Собирать плоды длиной 12-15 см.',
        work_type='harvesting',
        status='completed',
        pub_date=now - timedelta(days=1),
        author=agronomist,
        location=greenhouse2,
        category=cucumbers,
        resources_planned='Ящики для сбора - 20 шт, весы',
        is_published=True
    )
    
    Comment.objects.create(
        post=post4,
        author=worker,
        text='Урожай собран. Качество отличное, форма ровная.',
        resources_used='Использовано ящиков - 18 шт',
        actual_date=now - timedelta(hours=12)
    )
    
    # записи урожая
    Harvest.objects.create(
        location=greenhouse2,
        category=cucumbers,
        harvest_date=now.date(),
        volume=125.50,
        quality_grade='A',
        notes='Первый сбор урожая. Отличное качество.',
        author=agronomist
    )
    
    Harvest.objects.create(
        location=greenhouse1,
        category=tomatoes,
        harvest_date=(now - timedelta(days=3)).date(),
        volume=85.30,
        quality_grade='B',
        notes='Пробный сбор ранних томатов.',
        author=agronomist
    )
    
    # планируемая работа с перцем
    post5 = Post.objects.create(
        title='Посев перца',
        text='Высадка рассады сладкого перца. Подготовить лунки, внести органические удобрения.',
        work_type='sowing',
        status='planned',
        pub_date=now + timedelta(days=7),
        author=agronomist,
        location=greenhouse3,
        category=peppers,
        resources_planned='Рассада перца - 150 шт, компост - 40 кг, минеральные удобрения - 8 кг',
        is_published=True
    )
    
    print('✅ демо данные успешно загружены!')
    print(f'   - создано культур: {Category.objects.count()}')
    print(f'   - создано теплиц: {Location.objects.count()}')
    print(f'   - создано графиков работ: {Post.objects.count()}')
    print(f'   - создано записей о работах: {Comment.objects.count()}')
    print(f'   - создано записей урожая: {Harvest.objects.count()}')
    print(f'   - пользователи: agronomist/password123, worker/password123, admin/admin')


if __name__ == '__main__':
    load_demo_data()

