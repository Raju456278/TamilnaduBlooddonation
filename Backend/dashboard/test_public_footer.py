from django.test import Client, SimpleTestCase


class CustomerFeedbackFooterTests(SimpleTestCase):
    def test_feedback_page_link_is_in_footer_not_navigation(self):
        response = Client().get('/feedback/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/feedback/">Customer Feedback</a>')
        navbar = response.content.split(b'<nav', 1)[1].split(b'</nav>', 1)[0]
        footer = response.content.split(b'<footer', 1)[1]
        self.assertNotIn(b'Customer Feedback', navbar)
        self.assertIn(b'href="/feedback/">Customer Feedback</a>', footer)
