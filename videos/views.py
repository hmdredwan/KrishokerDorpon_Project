from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.core.cache import cache
from .models import Shorts, Video, Category


def video_list(request):
    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    videos = Video.objects.filter(is_published=True)
    shorts = Shorts.objects.filter(is_published=True)

    if category_slug:
        videos = videos.filter(category__slug=category_slug)
        shorts = shorts.filter(category__slug=category_slug)

    if query:
        videos = videos.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
        shorts = shorts.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )

    videos = videos.order_by('-published_date')
    shorts = shorts.order_by('-published_date')[:8]

    for item in list(videos) + list(shorts):
        cache_key = f'yt_views_{item.__class__.__name__.lower()}_{item.pk}'
        views = cache.get(cache_key)
        if views is None:
            views = item.get_youtube_views()
            cache.set(cache_key, views, timeout=600)
        item.youtube_views = views

    categories = Category.objects.filter(is_active=True).order_by('name')
    selected_category = categories.filter(slug=category_slug).first() if category_slug else None

    return render(request, 'videos/list.html', {
        'videos': videos,
        'shorts': shorts,
        'query': query,
        'category_slug': category_slug,
        'categories': categories,
        'selected_category': selected_category,
    })


def video_detail(request, pk):
    video = get_object_or_404(Video, pk=pk, is_published=True)

    cache_key = f'yt_views_{pk}'
    youtube_views = cache.get(cache_key)
    if youtube_views is None:
        youtube_views = video.get_youtube_views()
        cache.set(cache_key, youtube_views, timeout=600)

    related_videos = Video.objects.filter(
        is_published=True
    ).exclude(pk=video.pk)[:4]

    return render(request, 'videos/detail.html', {
        'video': video,
        'related_videos': related_videos,
        'youtube_views': youtube_views,
    })