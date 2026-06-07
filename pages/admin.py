from django.contrib import admin
from .models import HeroImage

@admin.register(HeroImage)
class HeroImageAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'order', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'alt_text')
    ordering = ('order', 'created_at')
    fields = ('title', 'image', 'alt_text', 'is_active', 'order')
