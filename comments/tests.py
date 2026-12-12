from django.urls import reverse

from videos.testing import MediaTestCase, create_channel, create_user, create_video

from .models import Comment

PASSWORD = "Str0ng-pass-123"


class CommentTests(MediaTestCase):
    def setUp(self):
        self.user = create_user("ali")
        self.video = create_video(create_channel(self.user))
        self.add_url = reverse("comments:add", args=[self.video.pk])
        self.detail_url = reverse("videos:detail", args=[self.video.pk])

    def test_anonymous_cannot_comment(self):
        response = self.client.post(self.add_url, {"text": "Salom"})
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])
        self.assertFalse(Comment.objects.exists())
        self.assertContains(self.client.get(self.detail_url), "tizimga kiring")

    def test_logged_in_user_can_comment(self):
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(self.add_url, {"text": "Ajoyib video!"})
        self.assertRedirects(response, f"{self.detail_url}#comments", fetch_redirect_response=False)
        comment = Comment.objects.get()
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.video, self.video)

        page = self.client.get(self.detail_url)
        self.assertContains(page, "Ajoyib video!")
        self.assertContains(page, "@ali")
        self.assertContains(page, "hozirgina")  # Yozilgan vaqt
        self.assertContains(page, "<time datetime=")

    def test_empty_comment_rejected(self):
        self.client.login(username="ali", password=PASSWORD)
        self.client.post(self.add_url, {"text": "   "})
        self.assertFalse(Comment.objects.exists())

    def test_comment_is_escaped(self):
        self.client.login(username="ali", password=PASSWORD)
        self.client.post(self.add_url, {"text": "<script>alert(1)</script>"})
        page = self.client.get(self.detail_url)
        self.assertNotContains(page, "<script>alert(1)</script>")
        self.assertContains(page, "&lt;script&gt;")

    def test_author_can_delete_own_comment(self):
        comment = Comment.objects.create(video=self.video, author=self.user, text="O'chiriladi")
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(reverse("comments:delete", args=[comment.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Comment.objects.exists())

    def test_cannot_delete_others_comment(self):
        comment = Comment.objects.create(video=self.video, author=self.user, text="Meniki")
        create_user("vali")
        self.client.login(username="vali", password=PASSWORD)
        response = self.client.post(reverse("comments:delete", args=[comment.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Comment.objects.exists())

    def test_delete_button_only_for_author(self):
        comment = Comment.objects.create(video=self.video, author=self.user, text="Meniki")
        delete_url = reverse("comments:delete", args=[comment.pk])
        create_user("vali")
        self.client.login(username="vali", password=PASSWORD)
        self.assertNotContains(self.client.get(self.detail_url), delete_url)
        self.client.login(username="ali", password=PASSWORD)
        self.assertContains(self.client.get(self.detail_url), delete_url)

    def test_delete_requires_post(self):
        comment = Comment.objects.create(video=self.video, author=self.user, text="x")
        self.client.login(username="ali", password=PASSWORD)
        self.assertEqual(self.client.get(reverse("comments:delete", args=[comment.pk])).status_code, 405)
