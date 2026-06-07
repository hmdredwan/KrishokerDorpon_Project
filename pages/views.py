import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.db.models import Case, IntegerField, When
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from videos.models import Category, Shorts, Video
from .models import Blog, HeroImage
from .forms import BlogForm, CategoryForm, HeroImageForm, ShortsForm, VideoForm, ContactForm


logger = logging.getLogger(__name__)


def home(request):
    hero_images = HeroImage.objects.filter(is_active=True).order_by('order')
    published_videos = Video.objects.filter(is_published=True)
    published_shorts = Shorts.objects.filter(is_published=True)

    total_video_views = sum(video.views for video in published_videos) + sum(short.views for short in published_shorts)
    category_count = Category.objects.filter(is_active=True).count()

    featured_category_names = ['Crop Advice', 'Farming Techniques', 'Livestocks', 'Others']
    for name in featured_category_names:
        Category.objects.get_or_create(name=name, defaults={'kind': 'both'})

    featured_categories = Category.objects.filter(name__in=featured_category_names, is_active=True).order_by(
        Case(*[When(name=name, then=pos) for pos, name in enumerate(featured_category_names)], output_field=IntegerField())
    )

    return render(request, 'pages/home.html', {
        'hero_images': hero_images,
        'featured_categories': featured_categories,
        'total_video_views': total_video_views,
        'category_count': category_count,
    })


def about(request):
    return render(request, 'pages/about.html')


def blogs(request):
    posts = Blog.objects.filter(is_published=True, published_at__lte=timezone.now()).order_by('-published_at', '-created_at')
    featured = list(posts[:3])
    return render(request, 'pages/blogs.html', {'posts': posts, 'featured': featured})


def blog_detail(request, slug):
    post = get_object_or_404(Blog, slug=slug, is_published=True, published_at__lte=timezone.now())
    related = Blog.objects.filter(is_published=True, published_at__lte=timezone.now()).exclude(pk=post.pk)[:3]
    return render(request, 'pages/blog_detail.html', {'post': post, 'related': related})


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        name = form.cleaned_data['name']
        email = form.cleaned_data['email']
        subject = form.cleaned_data['subject']
        message = form.cleaned_data['message']
        full_message = (
            f'Message sent from Krishoker Dorpon contact form\n\n'
            f'Name: {name}\nEmail: {email}\nSubject: {subject}\n\nMessage:\n{message}'
        )

        try:
            email_message = EmailMessage(
                subject=f'[Krishoker Dorpon] {subject}',
                body=full_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=['mdredwanhossain9999@gmail.com'],
                reply_to=[email],
            )
            email_message.send(fail_silently=False)
            messages.success(request, 'Your message was sent successfully. We will respond soon.')
            return redirect('contact')
        except Exception as exc:
            logger.exception('Contact form email failed')
            if settings.DEBUG:
                messages.error(request, f'There was a problem sending your message: {exc}')
            else:
                messages.error(request, 'There was a problem sending your message. Please try again later.')

    return render(request, 'pages/contact.html', {'form': form})


def admin_login(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('admin_dashboard')

    form = AuthenticationForm(request, data=request.POST or None)
    form.fields['username'].widget.attrs.update({
        'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500',
        'placeholder': 'ইউজারনেম',
    })
    form.fields['password'].widget.attrs.update({
        'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500',
        'placeholder': 'পাসওয়ার্ড',
    })

    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            if user.is_superuser:
                login(request, user)
                return redirect('admin_dashboard')
            messages.error(request, 'কেবলমাত্র সুপার ইউজার প্রবেশ করতে পারবেন।')
        else:
            messages.error(request, 'ইমেইল বা পাসওয়ার্ড ভুল। আবার চেষ্টা করুন।')

    return render(request, 'pages/admin_login.html', {'form': form})


@login_required(login_url='admin_login')
def admin_logout(request):
    logout(request)
    messages.success(request, 'আপনি সফলভাবে লগ আউট হয়েছেন।')
    return redirect('admin_login')


@login_required(login_url='admin_login')
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    videos_count = Video.objects.count()
    published_count = Video.objects.filter(is_published=True).count()
    hero_images_count = HeroImage.objects.count()
    blog_count = Blog.objects.count()
    recent_videos = Video.objects.all().order_by('-published_date')[:5]
    preview_video = recent_videos[0] if recent_videos else None

    return render(request, 'pages/admin_dashboard.html', {
        'videos_count': videos_count,
        'published_count': published_count,
        'hero_images_count': hero_images_count,
        'blog_count': blog_count,
        'recent_videos': recent_videos,
        'preview_video': preview_video,
    })


@login_required(login_url='admin_login')
def admin_video_list(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    videos = Video.objects.all()
    return render(request, 'pages/admin_video_list.html', {'videos': videos})


@login_required(login_url='admin_login')
def admin_shorts_list(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    shorts = Shorts.objects.all().order_by('-published_date')
    return render(request, 'pages/admin_shorts_list.html', {'shorts': shorts})


@login_required(login_url='admin_login')
def admin_blog_list(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    blogs = Blog.objects.all().order_by('-published_at')
    return render(request, 'pages/admin_blog_list.html', {'blogs': blogs})


@login_required(login_url='admin_login')
def admin_blog_create(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    form = BlogForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Blog post created successfully.')
        return redirect('admin_blog_list')

    return render(request, 'pages/admin_blog_form.html', {'form': form, 'title': 'Add Blog'})


@login_required(login_url='admin_login')
def admin_blog_edit(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    blog = get_object_or_404(Blog, pk=pk)
    form = BlogForm(request.POST or None, request.FILES or None, instance=blog)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Blog post updated successfully.')
        return redirect('admin_blog_list')

    return render(request, 'pages/admin_blog_form.html', {'form': form, 'title': 'Edit Blog', 'blog': blog})


@login_required(login_url='admin_login')
def admin_blog_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    blog = get_object_or_404(Blog, pk=pk)
    if request.method == 'POST':
        blog.delete()
        messages.success(request, 'Blog post deleted successfully.')
        return redirect('admin_blog_list')

    return render(request, 'pages/admin_blog_delete.html', {'blog': blog})


@login_required(login_url='admin_login')
def admin_category_list(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    categories = Category.objects.all().order_by('name')
    return render(request, 'pages/admin_category_list.html', {'categories': categories})

@login_required(login_url='admin_login')
def admin_shorts_create(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    form = ShortsForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        shorts = form.save(commit=False)
        shorts.uploaded_by = request.user
        shorts.save()
        messages.success(request, 'Shorts successfully added.')
        return redirect('admin_shorts_list')

    return render(request, 'pages/admin_shorts_form.html', {'form': form, 'title': 'Add Shorts'})


@login_required(login_url='admin_login')
def admin_shorts_edit(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    shorts = get_object_or_404(Shorts, pk=pk)
    form = ShortsForm(request.POST or None, request.FILES or None, instance=shorts)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Shorts updated successfully.')
        return redirect('admin_shorts_list')

    return render(request, 'pages/admin_shorts_form.html', {'form': form, 'title': 'Edit Shorts'})


@login_required(login_url='admin_login')
def admin_shorts_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    shorts = get_object_or_404(Shorts, pk=pk)
    if request.method == 'POST':
        shorts.delete()
        messages.success(request, 'Shorts deleted successfully.')
        return redirect('admin_shorts_list')

    return render(request, 'pages/admin_shorts_delete.html', {'shorts': shorts})


@login_required(login_url='admin_login')
def admin_category_create(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    form = CategoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Category created successfully.')
        return redirect('admin_category_list')

    return render(request, 'pages/admin_category_form.html', {'form': form, 'title': 'Add Category'})


@login_required(login_url='admin_login')
def admin_category_edit(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Category updated successfully.')
        return redirect('admin_category_list')

    return render(request, 'pages/admin_category_form.html', {'form': form, 'title': 'Edit Category'})


@login_required(login_url='admin_login')
def admin_category_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully.')
        return redirect('admin_category_list')

    return render(request, 'pages/admin_category_delete.html', {'category': category})


@login_required(login_url='admin_login')
def admin_hero_list(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    hero_images = HeroImage.objects.all().order_by('order', '-created_at')
    return render(request, 'pages/admin_hero_list.html', {'hero_images': hero_images})


@login_required(login_url='admin_login')
def admin_hero_create(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    form = HeroImageForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Hero image successfully added.')
        return redirect('admin_hero_list')

    return render(request, 'pages/admin_hero_form.html', {'form': form, 'title': 'Add Hero Banner'})


@login_required(login_url='admin_login')
def admin_hero_edit(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    hero_image = get_object_or_404(HeroImage, pk=pk)
    form = HeroImageForm(request.POST or None, request.FILES or None, instance=hero_image)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Hero image successfully updated.')
        return redirect('admin_hero_list')

    return render(request, 'pages/admin_hero_form.html', {'form': form, 'title': 'Edit Hero Banner'})


@login_required(login_url='admin_login')
def admin_hero_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    hero_image = get_object_or_404(HeroImage, pk=pk)
    if request.method == 'POST':
        hero_image.delete()
        messages.success(request, 'Hero image deleted successfully.')
        return redirect('admin_hero_list')

    return render(request, 'pages/admin_hero_delete.html', {'hero_image': hero_image})

@login_required(login_url='admin_login')
def admin_video_create(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    form = VideoForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        video = form.save(commit=False)
        video.uploaded_by = request.user
        video.save()
        messages.success(request, 'ভিডিও সফলভাবে সংরক্ষণ হয়েছে।')
        return redirect('admin_video_list')

    return render(request, 'pages/admin_video_form.html', {'form': form, 'title': 'নতুন ভিডিও যোগ করুন'})


@login_required(login_url='admin_login')
def admin_video_edit(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    video = get_object_or_404(Video, pk=pk)
    form = VideoForm(request.POST or None, request.FILES or None, instance=video)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'ভিডিওটি সফলভাবে আপডেট হয়েছে।')
        return redirect('admin_video_list')

    return render(request, 'pages/admin_video_form.html', {'form': form, 'title': 'ভিডিও সম্পাদনা করুন'})


@login_required(login_url='admin_login')
def admin_video_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('admin_login')

    video = get_object_or_404(Video, pk=pk)
    if request.method == 'POST':
        video.delete()
        messages.success(request, 'ভিডিওটি মুছে ফেলা হয়েছে।')
        return redirect('admin_video_list')

    return render(request, 'pages/admin_video_delete.html', {'video': video})