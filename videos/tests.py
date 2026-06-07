from unittest.mock import patch

from django.test import TestCase

from videos.models import Category, Shorts, Video


class VideoListTests(TestCase):
    def test_category_filter_shows_only_matching_videos_and_shorts(self):
        category = Category.objects.create(name='Farming Tips', slug='farming-tips', kind='both')
        other_category = Category.objects.create(name='Animal Care', slug='animal-care', kind='both')

        video = Video.objects.create(
            title='Irrigation guide',
            description='A farming guide.',
            youtube_url='https://www.youtube.com/watch?v=abc12345678',
            category=category,
            is_published=True,
        )
        other_video = Video.objects.create(
            title='Livestock guide',
            description='Animal care guide.',
            youtube_url='https://www.youtube.com/watch?v=xyz98765432',
            category=other_category,
            is_published=True,
        )
        shorts = Shorts.objects.create(
            title='Quick irrigation tip',
            description='A quick farming shorts demo.',
            youtube_url='https://www.youtube.com/shorts/abc12345678',
            category=category,
            is_published=True,
        )
        other_shorts = Shorts.objects.create(
            title='Animal feeding tip',
            description='A quick animal care shorts demo.',
            youtube_url='https://www.youtube.com/shorts/xyz98765432',
            category=other_category,
            is_published=True,
        )

        with patch('videos.models.Video.get_youtube_views', return_value=1), \
             patch('videos.models.Shorts.get_youtube_views', return_value=1):
            response = self.client.get('/videos/?category=farming-tips')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Irrigation guide')
        self.assertContains(response, 'Quick irrigation tip')
        self.assertNotContains(response, 'Livestock guide')
        self.assertNotContains(response, 'Animal feeding tip')
        self.assertTrue(video.pk)
        self.assertTrue(shorts.pk)
        self.assertTrue(other_video.pk)
        self.assertTrue(other_shorts.pk)

    def test_youtube_thumbnail_url_uses_stable_hq_thumbnail(self):
        video = Video.objects.create(
            title='Thumbnail test video',
            description='Check thumbnail URL.',
            youtube_url='https://www.youtube.com/watch?v=abc12345678',
            is_published=True,
        )

        self.assertEqual(
            video.thumbnail_url,
            'https://i.ytimg.com/vi/abc12345678/hqdefault.jpg'
        )

    def test_video_page_renders_shorts_and_search_results(self):
        category = Category.objects.create(name='Farming Tips', slug='farming-tips', kind='both')
        video = Video.objects.create(
            title='Organic irrigation guide',
            description='A practical farming guide.',
            youtube_url='https://www.youtube.com/watch?v=abc12345678',
            category=category,
            is_published=True,
        )
        shorts = Shorts.objects.create(
            title='Quick field tip',
            description='A quick shorts demo.',
            youtube_url='https://www.youtube.com/shorts/abc12345678',
            category=category,
            is_published=True,
        )

        with patch('videos.models.Video.get_youtube_views', return_value=12), \
             patch('videos.models.Shorts.get_youtube_views', return_value=7):
            response = self.client.get('/videos/?q=field')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Quick field tip')
        self.assertContains(response, 'Organic irrigation guide')
        self.assertContains(response, 'Shorts')
        self.assertTrue(video.pk)
        self.assertTrue(shorts.pk)
