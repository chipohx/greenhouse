from django.db import models
from django.contrib.auth import get_user_model


User = get_user_model()
DEFAULT_MAX_LENGTH = 256


class BaseModel(models.Model):
    """
    Абстрактная модель.
    Добавляет метку создания по времени и флаг is_published.
    """
    is_published = models.BooleanField(
        default=True,
        verbose_name='Активно',
        help_text='Снимите галочку, чтобы деактивировать.'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Добавлено'
    )

    class Meta:
        abstract = True


# Тип культуры (ex-Category)
class Category(BaseModel):
    title = models.CharField(
        max_length=DEFAULT_MAX_LENGTH,
        verbose_name='Название культуры'
    )
    description = models.TextField(verbose_name='Описание')
    slug = models.SlugField(
        unique=True,
        verbose_name='Идентификатор',
        help_text='Идентификатор страницы для URL;'
                  ' разрешены символы латиницы, цифры, дефис и подчёркивание.'
    )

    class Meta:
        verbose_name = 'тип культуры'
        verbose_name_plural = 'Типы культур'

    def __str__(self):
        return self.title


# Теплица (ex-Location)
class Location(BaseModel):
    name = models.CharField(
        max_length=DEFAULT_MAX_LENGTH,
        verbose_name='Название теплицы'
    )
    area = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Площадь (м²)',
        null=True,
        blank=True
    )
    category = models.ForeignKey(
        'Category',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Тип культуры',
        related_name='greenhouses'
    )

    class Meta:
        verbose_name = 'теплица'
        verbose_name_plural = 'Теплицы'

    def __str__(self):
        return self.name


# График работ (ex-Post)
class Post(BaseModel):
    WORK_TYPE_CHOICES = [
        ('sowing', 'Посев'),
        ('watering', 'Полив'),
        ('fertilizing', 'Удобрение'),
        ('harvesting', 'Сбор урожая'),
        ('other', 'Другое'),
    ]
    
    STATUS_CHOICES = [
        ('planned', 'Запланировано'),
        ('completed', 'Выполнено'),
        ('overdue', 'Просрочено'),
    ]
    
    title = models.CharField(
        max_length=DEFAULT_MAX_LENGTH,
        verbose_name='Название работы'
    )
    text = models.TextField(verbose_name="Описание работы")
    work_type = models.CharField(
        max_length=20,
        choices=WORK_TYPE_CHOICES,
        default='other',
        verbose_name='Тип работы'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='planned',
        verbose_name='Статус'
    )
    pub_date = models.DateTimeField(
        verbose_name='Плановая дата выполнения',
        help_text='Дата, когда работа должна быть выполнена'
    )
    image = models.ImageField(
        verbose_name='Фото',
        blank=True,
        upload_to='posts_images'
    )
    resources_planned = models.TextField(
        verbose_name='Плановые ресурсы',
        blank=True,
        help_text='Описание необходимых ресурсов'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Агроном'
    )
    location = models.ForeignKey(
        'Location',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Теплица'
    )
    category = models.ForeignKey(
        'Category',
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Культура'
    )

    class Meta:
        verbose_name = 'график работ'
        verbose_name_plural = 'Графики работ'
        ordering = ('-pub_date',)
        default_related_name = 'posts'

    def __str__(self):
        return self.title

    def comment_count(self):
        return Comment.objects.filter(post=self).count()


# Запись о выполненной работе (ex-Comment)
class Comment(models.Model):
    text = models.TextField(verbose_name="Примечания")
    resources_used = models.TextField(
        verbose_name='Затраченные ресурсы',
        blank=True,
        help_text='Описание использованных ресурсов'
    )
    actual_date = models.DateTimeField(
        verbose_name='Фактическая дата выполнения',
        null=True,
        blank=True
    )
    post = models.ForeignKey(
        'Post',
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='График работ'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время добавления записи'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Исполнитель'
    )

    class Meta:
        verbose_name = 'запись о работе'
        verbose_name_plural = 'Записи о работах'
        ordering = ('created_at',)

    def __str__(self):
        return f'Работа от {self.author} - {self.created_at.strftime("%d.%m.%Y")}'


# Новая модель - Урожай
class Harvest(models.Model):
    QUALITY_CHOICES = [
        ('A', 'Высшее качество (A)'),
        ('B', 'Среднее качество (B)'),
        ('C', 'Низкое качество (C)'),
    ]
    
    location = models.ForeignKey(
        'Location',
        on_delete=models.CASCADE,
        verbose_name='Теплица',
        related_name='harvests'
    )
    category = models.ForeignKey(
        'Category',
        on_delete=models.CASCADE,
        verbose_name='Культура',
        related_name='harvests'
    )
    harvest_date = models.DateField(
        verbose_name='Дата сбора урожая'
    )
    volume = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Объем (кг)'
    )
    quality_grade = models.CharField(
        max_length=1,
        choices=QUALITY_CHOICES,
        default='B',
        verbose_name='Класс качества'
    )
    notes = models.TextField(
        verbose_name='Примечания',
        blank=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время добавления записи'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Кто внес запись'
    )

    class Meta:
        verbose_name = 'урожай'
        verbose_name_plural = 'Урожаи'
        ordering = ('-harvest_date',)

    def __str__(self):
        return f'{self.category.title} - {self.volume}кг ({self.harvest_date.strftime("%d.%m.%Y")})'
