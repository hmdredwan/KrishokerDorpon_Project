from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    KIND_CHOICES = [
        ('video', 'Video'),
        ('shorts', 'Shorts'),
        ('both', 'Both'),
    ]

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default='both')
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


def extract_youtube_video_id(url: str):
    from urllib.parse import parse_qs, urlparse

    parsed = urlparse(url.strip())
    hostname = (parsed.hostname or '').lower()
    path = parsed.path or ''
    query = parsed.query or ''

    if 'youtu.be' in hostname:
        return path.lstrip('/').split('/')[0]
    if 'youtube.com' in hostname or 'youtube-nocookie.com' in hostname:
        if path.startswith('/watch') or path == '/watch':
            return parse_qs(query).get('v', [None])[0]
        if '/embed/' in path:
            return path.split('/embed/')[-1].split('/')[0]
        if '/v/' in path:
            return path.split('/v/')[-1].split('/')[0]
        if '/shorts/' in path:
            return path.split('/shorts/')[-1].split('/')[0]
    return parse_qs(query).get('v', [None])[0]


class Video(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    youtube_url = models.URLField()
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='videos')
    uploaded_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    published_date = models.DateTimeField(default=timezone.now)
    views = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['-published_date']

    def __str__(self):
        return self.title

    @property
    def category_label(self):
        return self.category.name if self.category else 'General'

    @property
    def thumbnail_url(self):
        if self.thumbnail and getattr(self.thumbnail, 'name', None):
            return self.thumbnail.url

        video_id = extract_youtube_video_id(self.youtube_url)
        if video_id:
            return f'https://i.ytimg.com/vi/{video_id}/hqdefault.jpg'
        return 'https://source.unsplash.com/640x360/?farm,agriculture'

    def get_category_display(self):
        return self.category_label

    @property
    def youtube_embed_url(self):
        """Return a safe embed URL for common YouTube video links."""
        from urllib.parse import urlparse, parse_qs

        url = self.youtube_url.strip()
        parsed = urlparse(url)
        hostname = (parsed.hostname or '').lower()
        path = parsed.path or ''
        query = parsed.query or ''

        video_id = None
        if 'youtu.be' in hostname:
            video_id = path.lstrip('/').split('/')[0]
        elif 'youtube.com' in hostname or 'youtube-nocookie.com' in hostname:
            if path.startswith('/watch') or path == '/watch':
                params = parse_qs(query)
                video_id = params.get('v', [None])[0]
            elif '/embed/' in path:
                video_id = path.split('/embed/')[-1].split('/')[0]
            elif '/v/' in path:
                video_id = path.split('/v/')[-1].split('/')[0]
            elif '/shorts/' in path:
                video_id = path.split('/shorts/')[-1].split('/')[0]

        if not video_id:
            params = parse_qs(query)
            video_id = params.get('v', [None])[0]

        if video_id and len(video_id) == 11:
            return f'https://www.youtube.com/embed/{video_id}?rel=0&modestbranding=1&enablejsapi=1'

        if '/embed/' in url:
            if '?' not in url:
                return f"{url}?rel=0&modestbranding=1&showinfo=0"
            return url

        return url

    def short_description(self):
        return self.description[:120].rstrip() + '...' if len(self.description) > 120 else self.description

    def get_youtube_views(self):
        """Fetch live view count from YouTube Data API v3."""
        try:
            from googleapiclient.discovery import build
            from django.conf import settings
            import re

            match = re.search(r'/embed/([0-9A-Za-z_-]{11})', self.youtube_embed_url)
            if not match:
                return self.views

            video_id = match.group(1)
            youtube = build('youtube', 'v3', developerKey=settings.YOUTUBE_API_KEY)
            response = youtube.videos().list(part='statistics', id=video_id).execute()
            items = response.get('items', [])
            if items:
                count = items[0]['statistics'].get('viewCount', 0)
                Video.objects.filter(pk=self.pk).update(views=count)
                return int(count)
        except Exception as exc:
            print(f'YouTube API error: {exc}')

        return self.views


class Shorts(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    youtube_url = models.URLField()
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='shorts', limit_choices_to={'kind__in': ['shorts', 'both']})
    uploaded_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    published_date = models.DateTimeField(default=timezone.now)
    views = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['-published_date']
        verbose_name = 'Shorts'
        verbose_name_plural = 'Shorts'

    def __str__(self):
        return self.title

    @property
    def category_label(self):
        return self.category.name if self.category else 'General'

    @property
    def thumbnail_url(self):
        if self.thumbnail and hasattr(self.thumbnail, 'url'):
            return self.thumbnail.url

        video_id = extract_youtube_video_id(self.youtube_url)
        if video_id:
            return f'https://i.ytimg.com/vi/{video_id}/hqdefault.jpg'
        return 'https://source.unsplash.com/640x360/?farm,shorts'

    def get_category_display(self):
        return self.category_label

    @property
    def youtube_embed_url(self):
        from urllib.parse import urlparse, parse_qs

        url = self.youtube_url.strip()
        parsed = urlparse(url)
        hostname = (parsed.hostname or '').lower()
        path = parsed.path or ''
        query = parsed.query or ''

        video_id = None
        if 'youtu.be' in hostname:
            video_id = path.lstrip('/').split('/')[0]
        elif 'youtube.com' in hostname or 'youtube-nocookie.com' in hostname:
            if path.startswith('/shorts/'):
                video_id = path.split('/shorts/')[-1].split('/')[0]
            elif '/embed/' in path:
                video_id = path.split('/embed/')[-1].split('/')[0]
            else:
                params = parse_qs(query)
                video_id = params.get('v', [None])[0]

        if not video_id:
            params = parse_qs(query)
            video_id = params.get('v', [None])[0]

        if video_id and len(video_id) == 11:
            return f'https://www.youtube.com/embed/{video_id}?rel=0&modestbranding=1&enablejsapi=1'

        if '/embed/' in url:
            if '?' not in url:
                return f"{url}?rel=0&modestbranding=1&showinfo=0"
            return url

        return url

    def short_description(self):
        return self.description[:120].rstrip() + '...' if len(self.description) > 120 else self.description

    def get_youtube_views(self):
        try:
            from googleapiclient.discovery import build
            from django.conf import settings
            import re

            match = re.search(r'/embed/([0-9A-Za-z_-]{11})', self.youtube_embed_url)
            if not match:
                return self.views

            video_id = match.group(1)
            youtube = build('youtube', 'v3', developerKey=settings.YOUTUBE_API_KEY)
            response = youtube.videos().list(part='statistics', id=video_id).execute()
            items = response.get('items', [])
            if items:
                count = items[0]['statistics'].get('viewCount', 0)
                Shorts.objects.filter(pk=self.pk).update(views=count)
                return int(count)
        except Exception as exc:
            print(f'YouTube API error: {exc}')

        return self.views
