from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from bank.models import (
    Bookmark,
    Category,
    Choice,
    Question,
    QuestionAttempt,
    QuestionGroup,
    WrittenCollection,
    WrittenResource,
)


class QuestionFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="Study-pass-123!")
        self.category = Category.objects.create(name="Computer Networks", name_bn="কম্পিউটার নেটওয়ার্ক", slug="networks")
        self.question = Question.objects.create(
            external_key="test-question-1",
            category=self.category,
            prompt="Which protocol is connectionless?",
            correct_index=2,
        )
        Choice.objects.create(question=self.question, position=1, text="TCP")
        Choice.objects.create(question=self.question, position=2, text="UDP")

    def test_home_and_question_list_are_available(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        response = self.client.get(reverse("questions"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.question.prompt)

    def test_wrong_answer_is_saved_and_remains_in_wrong_list(self):
        self.client.login(username="tester", password="Study-pass-123!")
        response = self.client.post(
            reverse("answer", args=(self.question.pk,)),
            {"choice_index": "1", "next": reverse("questions")},
        )
        self.assertEqual(response.status_code, 302)
        attempt = QuestionAttempt.objects.get(user=self.user, question=self.question)
        self.assertFalse(attempt.is_correct)

        response = self.client.get(reverse("questions"), {"state": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "আগে ভুল হয়েছিল")

        self.client.logout()
        other_user = User.objects.create_user(username="another", password="Study-pass-456!")
        self.client.login(username=other_user.username, password="Study-pass-456!")
        other_user_wrong_page = self.client.get(reverse("questions"), {"state": "wrong"})
        self.assertContains(other_user_wrong_page, "ভুলের তালিকা এখন খালি")
        self.assertNotContains(other_user_wrong_page, self.question.prompt)

    def test_answer_can_be_retried_and_attempts_are_kept(self):
        self.client.login(username="tester", password="Study-pass-123!")
        for selected in (1, 2):
            self.client.post(
                reverse("answer", args=(self.question.pk,)),
                {"choice_index": str(selected), "next": reverse("questions")},
            )
        attempts = QuestionAttempt.objects.filter(user=self.user, question=self.question)
        self.assertEqual(attempts.count(), 2)
        self.assertEqual(attempts.filter(is_correct=True).count(), 1)
        self.assertEqual(attempts.filter(is_correct=False).count(), 1)

    def test_bookmark_can_be_added_and_removed(self):
        self.client.login(username="tester", password="Study-pass-123!")
        path = reverse("bookmark", args=(self.question.pk,))
        self.client.post(path, {"next": reverse("questions")})
        self.assertTrue(Bookmark.objects.filter(user=self.user, question=self.question).exists())
        self.client.post(path, {"next": reverse("questions")})
        self.assertFalse(Bookmark.objects.filter(user=self.user, question=self.question).exists())

    def test_registration_creates_a_signed_in_user(self):
        response = self.client.post(
            reverse("register"),
            {"username": "newstudent", "password1": "Long-safe-password-2026!", "password2": "Long-safe-password-2026!"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newstudent").exists())

    def test_grouped_mcq_pages_show_only_group_questions(self):
        group = QuestionGroup.objects.create(
            title="Networks Exam",
            title_bn="নেটওয়ার্ক পরীক্ষা",
            slug="networks-exam",
            group_type=QuestionGroup.GroupType.EXAM,
        )
        group.questions.add(self.question)

        response = self.client.get(reverse("mcq_home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "নেটওয়ার্ক পরীক্ষা")

        response = self.client.get(reverse("mcq_group", args=(group.slug,)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.question.prompt)

    def test_written_collection_and_page_are_internal_and_copyable(self):
        collection = WrittenCollection.objects.create(
            name="Bank IT",
            name_bn="ব্যাংক আইটি",
            slug="bank-it",
        )
        resource = WrittenResource.objects.create(
            collection=collection,
            title="Written Paper",
            slug="written-paper",
            content_html="<p>লিখিত প্রশ্ন ও উত্তর</p>",
            source_page="local-paper/index.html",
        )

        response = self.client.get(reverse("written_collection", args=(collection.slug,)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, resource.title)

        response = self.client.get(reverse("written_resource", args=(collection.slug, resource.slug)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-copy-content=\"written-content\"")
        self.assertContains(response, "লিখিত প্রশ্ন ও উত্তর")

    def test_missing_pages_show_the_friendly_not_found_page(self):
        for path in ("/not-a-real-page/", "/written/unknown-collection/", "/mcq/group/unknown-group/"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 404)
            self.assertContains(response, "এই পেজটি পাওয়া যায়নি", status_code=404)
