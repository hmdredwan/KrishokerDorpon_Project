from django.contrib import admin

from .models import Category, Shorts, Video


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'kind', 'is_active', 'created_at')
    list_filter = ('kind', 'is_active')
    search_fields = ('name', 'slug', 'description')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_published', 'published_date')
    list_filter = ('is_published', 'category', 'published_date')
    search_fields = ('title', 'description', 'youtube_url')
    ordering = ('-published_date',)


@admin.register(Shorts)
class ShortsAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_published', 'published_date')
    list_filter = ('is_published', 'category', 'published_date')
    search_fields = ('title', 'description', 'youtube_url')
    ordering = ('-published_date',)
