"""Lab 07 Advanced Challenges."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase

from .models import InternshipRequest, StudentProfile
from .tests import LIST_URL, PAYLOAD

PROFILE = {'student_id': '6501', 'gpa': '3.50', 'major': 'Computer Science'}


class ChallengeTestCase(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.student = User.objects.create_user('student1', password='x')
        self.other = User.objects.create_user('student2', password='x')
        self.lecturer = User.objects.create_user('lecturer1', password='x')
        self.lecturer.groups.add(Group.objects.create(name='Lecturer'))
        self.login(self.student)

    def login(self, user):
        # Fetch a fresh user, as a real request would.
        self.client.force_authenticate(get_user_model().objects.get(pk=user.pk))

    def create(self, student=None, **extra):
        return InternshipRequest.objects.create(student=student or self.student, **{**PAYLOAD, **extra})

    def post(self, **extra):
        return self.client.post(LIST_URL, {**PAYLOAD, **extra}, format='json')

    def patch(self, item, data):
        return self.client.patch(f'{LIST_URL}{item.pk}/', data, format='json')


class ChallengeANestedWriteTests(ChallengeTestCase):
    def test_create_request_with_profile(self):
        response = self.post(student_detail=PROFILE)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['student_detail']['student_id'], '6501')
        self.assertEqual(StudentProfile.objects.get().user, self.student)

    def test_profile_is_optional(self):
        response = self.post()
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data['student_detail'])

    def test_existing_profile_is_updated(self):
        StudentProfile.objects.create(user=self.student, **PROFILE)
        self.login(self.student)
        response = self.post(student_detail={**PROFILE, 'gpa': '3.75'})
        self.assertEqual((response.status_code, response.data['student_detail']['gpa']), (201, '3.75'))

        item = InternshipRequest.objects.get()
        response = self.patch(item, {'student_detail': {'gpa': '3.90'}})
        self.assertEqual((response.status_code, response.data['student_detail']['gpa']), (200, '3.90'))

        response = self.client.put(
            f'{LIST_URL}{item.pk}/', {**PAYLOAD, 'student_detail': {**PROFILE, 'major': 'IT'}}, format='json')
        self.assertEqual((response.status_code, response.data['student_detail']['major']), (200, 'IT'))
        self.assertEqual(StudentProfile.objects.count(), 1)

    def test_invalid_profile_saves_nothing(self):
        StudentProfile.objects.create(user=self.other, **{**PROFILE, 'student_id': '9999'})
        for change, field in (({'gpa': '1.99'}, 'gpa'), ({'student_id': '9999'}, 'student_id')):
            response = self.post(student_detail={**PROFILE, **change})
            self.assertEqual(response.status_code, 400)
            self.assertIn(field, response.data['student_detail'])
        self.assertEqual(InternshipRequest.objects.count(), 0)

    def test_new_profile_needs_every_field(self):
        response = self.patch(self.create(), {'student_detail': {'gpa': '3.00'}})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.data['student_detail']), {'student_id', 'major'})


class ChallengeBFilterTests(ChallengeTestCase):
    def ids(self, **params):
        return {item['id'] for item in self.client.get(LIST_URL, params).data}

    def test_filter_and_search(self):
        tech = self.create(company_name='TechCorp')
        tech_approved = self.create(company_name='TechCorp', status='APPROVED')
        other_approved = self.create(company_name='Acme', status='APPROVED')
        self.assertEqual(self.ids(status='APPROVED'), {tech_approved.pk, other_approved.pk})
        self.assertEqual(self.ids(search='techcorp'), {tech.pk, tech_approved.pk})
        self.assertEqual(self.ids(search='TechCorp', status='APPROVED'), {tech_approved.pk})
        self.assertEqual(self.client.get(LIST_URL, {'status': 'WRONG'}).status_code, 400)


class ChallengeCPermissionTests(ChallengeTestCase):
    def test_owner_can_edit(self):
        self.assertEqual(self.patch(self.create(), {'position': 'API Intern'}).status_code, 200)

    def test_others_can_only_read(self):
        item = self.create()
        url = f'{LIST_URL}{item.pk}/'
        for user in (self.other, self.lecturer):
            self.login(user)
            self.assertEqual(self.client.get(url).status_code, 200)
            self.assertEqual(self.patch(item, {'position': 'X'}).status_code, 403)
            self.assertEqual(self.client.put(url, PAYLOAD, format='json').status_code, 403)
            self.assertEqual(self.client.delete(url).status_code, 403)

    def test_only_students_create(self):
        self.login(self.lecturer)
        self.assertEqual(self.post().status_code, 403)

    def test_only_reviewers_approve(self):
        url = f'{LIST_URL}{self.create().pk}/approve/'
        self.assertEqual(self.client.post(url).status_code, 403)
        self.login(self.lecturer)
        self.assertEqual(self.client.post(url).status_code, 200)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(LIST_URL).status_code, 403)
