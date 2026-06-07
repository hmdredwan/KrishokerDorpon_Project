from django import forms
from videos.models import Category, Shorts, Video
from .models import Blog, HeroImage

class ContactForm(forms.Form):
    name = forms.CharField(
        label='Name',
        widget=forms.TextInput(attrs={
            'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500',
            'placeholder': 'Your name',
        })
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500',
            'placeholder': 'you@example.com',
        })
    )
    subject = forms.CharField(
        label='Subject',
        widget=forms.TextInput(attrs={
            'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500',
            'placeholder': 'Subject',
        })
    )
    message = forms.CharField(
        label='Message',
        widget=forms.Textarea(attrs={
            'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 h-40 focus:outline-none focus:border-green-500',
            'placeholder': 'Write your message here',
        })
    )

class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'description', 'youtube_url', 'thumbnail', 'category', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'ভিডিও শিরোনাম'}),
            'description': forms.Textarea(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 h-36 focus:outline-none focus:border-green-500', 'placeholder': 'ভিডিওর বিস্তারিত বর্ণনা'}),
            'youtube_url': forms.URLInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'YouTube URL (যেমন: https://www.youtube.com/watch?v=dQw4w9WgXcQ)'}),
            'category': forms.Select(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-green-600'}),
        }
        labels = {
            'title': 'শিরোনাম',
            'description': 'বর্ণনা',
            'youtube_url': 'YouTube লিঙ্ক',
            'thumbnail': 'থাম্বনেইল',
            'category': 'ক্যাটেগরি',
            'is_published': 'প্রকাশিত',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['is_published'].initial = True


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'kind', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'Category name'}),
            'kind': forms.Select(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500'}),
            'description': forms.Textarea(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 h-32 focus:outline-none focus:border-green-500', 'placeholder': 'Optional description'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-green-600'}),
        }


class ShortsForm(forms.ModelForm):
    class Meta:
        model = Shorts
        fields = ['title', 'description', 'youtube_url', 'thumbnail', 'category', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'Shorts title'}),
            'description': forms.Textarea(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 h-36 focus:outline-none focus:border-green-500', 'placeholder': 'Shorts description'}),
            'youtube_url': forms.URLInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'YouTube Shorts URL'}),
            'category': forms.Select(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-green-600'}),
        }


class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ['title', 'slug', 'excerpt', 'content', 'image', 'author', 'published_at', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'Blog title'}),
            'slug': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'blog-slug'}),
            'excerpt': forms.Textarea(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 h-24 focus:outline-none focus:border-green-500', 'placeholder': 'Short summary. You can use <strong>bold</strong> and lists if needed.'}),
            'content': forms.Textarea(attrs={
                'id': 'id_content',
                'style': 'display:none;',
                'placeholder': 'Write full content here. Use bold, italic, and bullet lists from the toolbar above.'
            }),
            'image': forms.ClearableFileInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500'}),
            'author': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'Author name'}),
            'published_at': forms.DateTimeInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'type': 'datetime-local'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-green-600'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['is_published'].initial = True


class HeroImageForm(forms.ModelForm):
    class Meta:
        model = HeroImage
        fields = ['title', 'image', 'alt_text', 'order', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'Banner title'}),
            'image': forms.ClearableFileInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500'}),
            'alt_text': forms.TextInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'placeholder': 'Image alt text'}),
            'order': forms.NumberInput(attrs={'class': 'border border-gray-300 rounded-xl w-full px-4 py-3 focus:outline-none focus:border-green-500', 'min': 0}),
            'is_active': forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-green-600'}),
        }
        labels = {
            'title': 'Banner title',
            'image': 'Banner image',
            'alt_text': 'Alt text',
            'order': 'Order',
            'is_active': 'Active',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['is_active'].initial = True
