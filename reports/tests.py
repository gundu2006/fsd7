from django.test import TestCase, Client
from django.urls import reverse
from reports.models import Student

class BasicExporterTests(TestCase):
    def setUp(self):
        # Setup basic client
        self.client = Client()
        # Seed 2 test students
        self.s1 = Student.objects.create(name="Test One", roll_number="T01", email="t1@test.com", course="Test Course 1", marks=95)
        self.s2 = Student.objects.create(name="Test Two", roll_number="T02", email="t2@test.com", course="Test Course 2", marks=80)

    def test_student_list_view(self):
        """Dashboard lists students and basic instructions."""
        response = self.client.get(reverse('student_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Student Records System")
        self.assertContains(response, "Test One")
        self.assertContains(response, "T01")

    def test_export_csv(self):
        """CSV view streams comma-separated student records."""
        response = self.client.get(reverse('export_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('attachment', response['Content-Disposition'])
        
        content = response.content.decode('utf-8')
        self.assertIn("Roll Number,Name,Email Address,Course,Marks", content)
        self.assertIn("T01,Test One,t1@test.com,Test Course 1,95", content)

    def test_export_pdf(self):
        """PDF view outputs valid raw PDF bytes."""
        response = self.client.get(reverse('export_pdf'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        
        # Verify it starts with standard PDF header marker
        self.assertTrue(response.content.startswith(b'%PDF'))
