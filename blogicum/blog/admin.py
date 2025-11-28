from django.contrib import admin
from .models import Post, Category, Location, Comment, Harvest


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Админка для типов культур"""
    list_display = ('title', 'slug', 'is_published', 'created_at')
    list_filter = ('is_published',)
    search_fields = ('title', 'description')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    """Админка для теплиц"""
    list_display = ('name', 'category', 'area', 'is_published', 'created_at')
    list_filter = ('is_published', 'category')
    search_fields = ('name',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Админка для графиков работ"""
    list_display = ('title', 'work_type', 'status', 'location', 'category', 
                    'author', 'pub_date', 'is_published')
    list_filter = ('work_type', 'status', 'is_published', 'category', 'location')
    search_fields = ('title', 'text')
    date_hierarchy = 'pub_date'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Админка для записей о работах"""
    list_display = ('post', 'author', 'actual_date', 'created_at')
    list_filter = ('actual_date', 'created_at')
    search_fields = ('text', 'resources_used')
    date_hierarchy = 'created_at'


@admin.register(Harvest)
class HarvestAdmin(admin.ModelAdmin):
    """Админка для урожаев"""
    list_display = ('category', 'location', 'volume', 'quality_grade', 
                    'harvest_date', 'author')
    list_filter = ('quality_grade', 'category', 'location', 'harvest_date')
    search_fields = ('notes',)
    date_hierarchy = 'harvest_date'
