from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
class main_page_test(TestCase):
    
    def test_main_page(self):
        user = User.objects.create_user(username='testuser', password='12345')
        self.client.login(username='testuser', password='12345')
        response=self.client.get(reverse('main_page'))
        self.assertEqual(response.status_code,200)

# Create your tests here.
