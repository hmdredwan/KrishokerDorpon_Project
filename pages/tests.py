from django.test import TestCase

from videos.models import Category, Video


class HomeCategoryLinkTests(TestCase):
    def test_home_page_shows_featured_category_links(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/videos/?category=crop-advice')
        self.assertContains(response, '/videos/?category=farming-techniques')
        self.assertContains(response, '/videos/?category=livestocks')
        self.assertContains(response, '/videos/?category=others')

    def test_home_page_uses_dynamic_stats_from_videos_data(self):
        category = Category.objects.create(name='Crop Advice', slug='crop-advice', kind='both')
        Video.objects.create(
            title='Dynamic stats video',
            description='For homepage stats check.',
            youtube_url='https://www.youtube.com/watch?v=abc12345678',
            category=category,
            views=1250,
            is_published=True,
        )

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-target="1250"')
        self.assertContains(response, 'data-target="1"')
