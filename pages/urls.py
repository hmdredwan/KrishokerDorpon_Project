from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('blogs/', views.blogs, name='blogs'),
    path('blogs/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('contact/', views.contact, name='contact'),

    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('admin/videos/', views.admin_video_list, name='admin_video_list'),
    path('admin/videos/add/', views.admin_video_create, name='admin_video_create'),
    path('admin/videos/<int:pk>/edit/', views.admin_video_edit, name='admin_video_edit'),
    path('admin/videos/<int:pk>/delete/', views.admin_video_delete, name='admin_video_delete'),

    path('admin/shorts/', views.admin_shorts_list, name='admin_shorts_list'),
    path('admin/shorts/add/', views.admin_shorts_create, name='admin_shorts_create'),
    path('admin/shorts/<int:pk>/edit/', views.admin_shorts_edit, name='admin_shorts_edit'),
    path('admin/shorts/<int:pk>/delete/', views.admin_shorts_delete, name='admin_shorts_delete'),

    path('admin/blogs/', views.admin_blog_list, name='admin_blog_list'),
    path('admin/blogs/add/', views.admin_blog_create, name='admin_blog_create'),
    path('admin/blogs/<int:pk>/edit/', views.admin_blog_edit, name='admin_blog_edit'),
    path('admin/blogs/<int:pk>/delete/', views.admin_blog_delete, name='admin_blog_delete'),

    path('admin/categories/', views.admin_category_list, name='admin_category_list'),
    path('admin/categories/add/', views.admin_category_create, name='admin_category_create'),
    path('admin/categories/<int:pk>/edit/', views.admin_category_edit, name='admin_category_edit'),
    path('admin/categories/<int:pk>/delete/', views.admin_category_delete, name='admin_category_delete'),

    path('admin/hero-images/', views.admin_hero_list, name='admin_hero_list'),
    path('admin/hero-images/add/', views.admin_hero_create, name='admin_hero_create'),
    path('admin/hero-images/<int:pk>/edit/', views.admin_hero_edit, name='admin_hero_edit'),
    path('admin/hero-images/<int:pk>/delete/', views.admin_hero_delete, name='admin_hero_delete'),
]