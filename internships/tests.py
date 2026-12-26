from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate

from .models import InternshipRequest
from .views_apiview import InternshipRequestListAPIView

PAYLOAD = {
    'company_name': 'Example Tech',
    'position': 'Backend Intern',
    'start_date': '2027-01-11',
    'end_date': '2027-04-30',
}
LIST_URL = '/api/v1/requests/'


class InternshipAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.student = User.objects.create_user('student1', 'student1@example.com', 'x')
        self.other = User.objects.create_user('student2', password='x')
        self.lecturer = User.objects.create_user('lecturer1', password='x')
        self.lecturer.groups.add(Group.objects.create(name='Lecturer'))
        self.client.force_authenticate(self.student)

    def create(self, student=None, **extra):
        return InternshipRequest.objects.create(student=student or self.student, **{**PAYLOAD, **extra})

    def test_full_crud_cycle(self):
        response = self.client.get(LIST_URL)
        self.assertEqual((response.status_code, response.json()), (200, []))

        response = self.client.post(LIST_URL, PAYLOAD, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['status'], 'PENDING')
        url = f"{LIST_URL}{response.data['id']}/"

        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.put(url, {**PAYLOAD, 'position': 'API Intern'}, format='json')
        self.assertEqual((response.status_code, response.data['position']), (200, 'API Intern'))
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_nested_student(self):
        self.create()
        self.assertEqual(
            self.client.get(LIST_URL).json()[0]['student'],
            {'username': 'student1', 'email': 'student1@example.com', 'role': 'Student'},
        )

    def test_status_filter(self):
        self.create()
        approved = self.create(status='APPROVED')
        response = self.client.get(LIST_URL, {'status': 'APPROVED'})
        self.assertEqual([item['id'] for item in response.data], [approved.pk])

    def test_start_must_be_before_end(self):
        for end_date in ('2027-01-11', '2027-01-10'):
            response = self.client.post(LIST_URL, {**PAYLOAD, 'end_date': end_date}, format='json')
            self.assertEqual(response.status_code, 400)
            self.assertIn('end_date', response.data)
        # PATCH with one date is checked against the saved one.
        response = self.client.patch(f'{LIST_URL}{self.create().pk}/', {'end_date': '2027-01-01'}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_missing_field_is_400(self):
        self.assertEqual(self.client.post(LIST_URL, {}, format='json').status_code, 400)

    def test_client_cannot_set_status_or_student(self):
        response = self.client.post(
            LIST_URL, {**PAYLOAD, 'status': 'APPROVED', 'student': self.other.pk}, format='json')
        self.assertEqual((response.data['status'], response.data['student_username']), ('PENDING', 'student1'))

    def test_role_visibility(self):
        item = self.create(student=self.other)
        # Lab 07 Challenge C: other students can read a request but not change it.
        self.assertEqual(len(self.client.get(LIST_URL).data), 1)
        self.assertEqual(self.client.delete(f'{LIST_URL}{item.pk}/').status_code, 403)
        self.client.force_authenticate(self.lecturer)
        self.assertEqual(len(self.client.get(LIST_URL).data), 1)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(LIST_URL).status_code, 403)

    def test_apiview_version(self):
        factory, view = APIRequestFactory(), InternshipRequestListAPIView.as_view()
        for request, expected in (
            (factory.post(LIST_URL, PAYLOAD, format='json'), 201),
            (factory.post(LIST_URL, {}, format='json'), 400),
            (factory.get(LIST_URL), 200),
        ):
            force_authenticate(request, self.student)
            self.assertEqual(view(request).status_code, expected)


class WebPagesStillWorkTests(APITestCase):
    """The Lab 05 HTML pages use the same model."""

    def test_submit_and_approve(self):
        User = get_user_model()
        student = User.objects.create_user('student1', password='x')
        lecturer = User.objects.create_user('lecturer1', password='x')
        lecturer.groups.add(Group.objects.create(name='Lecturer'))

        self.client.force_login(student)
        self.client.post(reverse('internship_request_create'), {**PAYLOAD, 'description': 'API work'})
        item = InternshipRequest.objects.get()
        self.assertContains(self.client.get(reverse('dashboard')), 'Example Tech')

        self.client.force_login(lecturer)
        for page in ('dashboard', 'lecturer_dashboard'):
            self.assertContains(self.client.get(reverse(page)), 'value="APPROVED"')
        self.client.post(reverse('review_internship_request', args=[item.pk]), {'decision': 'APPROVED'})
        item.refresh_from_db()
        self.assertEqual(item.status, 'APPROVED')
