import os

from django.db import IntegrityError, transaction
from django.http import Http404
from django.test import Client, RequestFactory
from django.urls import reverse

from config.media import serve_media

from .models import Like, Video, VideoView
from .templatetags.video_tags import short_number
from .testing import (
    MediaTestCase,
    create_channel,
    create_user,
    create_video,
    make_video_file,
)

PASSWORD = "Str0ng-pass-123"


class VideoUploadTests(MediaTestCase):
    def setUp(self):
        self.user = create_user("ali")
        self.url = reverse("videos:upload")

    def _post(self, **overrides):
        data = {"title": "Mening videom", "description": "Zo'r video", "video_file": make_video_file()}
        data.update(overrides)
        return self.client.post(self.url, data)

    def test_anonymous_user_cannot_upload(self):
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={self.url}")
        response = self.client.post(self.url, {"title": "x", "description": "y", "video_file": make_video_file()})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Video.objects.count(), 0)

    def test_user_without_channel_is_sent_to_create_channel(self):
        self.client.login(username="ali", password=PASSWORD)
        response = self._post()
        self.assertRedirects(response, reverse("channels:create"))
        self.assertEqual(Video.objects.count(), 0)

    def test_channel_owner_can_upload(self):
        channel = create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        response = self._post()
        video = Video.objects.get()
        self.assertRedirects(response, video.get_absolute_url())
        self.assertEqual(video.channel, channel)
        self.assertTrue(video.video_file.name.startswith("videos/"))
        self.assertNotIn("clip", video.video_file.name)  # Fayl nomi tasodifiy
        self.assertTrue(os.path.exists(video.video_file.path))

    def test_cannot_upload_to_someone_elses_channel(self):
        other = create_user("vali")
        other_channel = create_channel(other)
        my_channel = create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        self._post(channel=other_channel.pk)  # Begona maydon e'tiborsiz qoldiriladi
        self.assertEqual(Video.objects.get().channel, my_channel)

    def test_required_fields(self):
        create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(self.url, {"title": "", "description": "   "})
        self.assertEqual(response.status_code, 200)
        form = response.context["form"]
        self.assertIn("title", form.errors)
        self.assertIn("description", form.errors)
        self.assertIn("video_file", form.errors)
        self.assertEqual(Video.objects.count(), 0)

    def test_rejects_wrong_extension(self):
        create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        response = self._post(video_file=make_video_file("hack.exe", b"MZ" + b"\x00" * 50, "application/octet-stream"))
        self.assertIn("video_file", response.context["form"].errors)
        self.assertEqual(Video.objects.count(), 0)

    def test_rejects_fake_video_with_video_extension(self):
        create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        fake = make_video_file("evil.mp4", b"<html><script>alert(1)</script></html>", "video/mp4")
        response = self._post(video_file=fake)
        self.assertIn("video_file", response.context["form"].errors)
        self.assertEqual(Video.objects.count(), 0)

    def test_accepts_webm_signature(self):
        create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        webm = make_video_file("a.webm", b"\x1a\x45\xdf\xa3" + b"\x00" * 40, "video/webm")
        self._post(video_file=webm)
        self.assertEqual(Video.objects.count(), 1)

    def test_rejects_too_large_file(self):
        create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        with self.settings(MAX_VIDEO_UPLOAD_SIZE=10):
            response = self._post()
        self.assertIn("video_file", response.context["form"].errors)


class VideoDeleteTests(MediaTestCase):
    def setUp(self):
        self.owner = create_user("ali")
        self.video = create_video(create_channel(self.owner))
        self.url = reverse("videos:delete", args=[self.video.pk])

    def test_owner_can_delete_and_file_is_removed(self):
        path = self.video.video_file.path
        self.assertTrue(os.path.exists(path))
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(self.url)
        self.assertRedirects(response, self.video.channel.get_absolute_url())
        self.assertFalse(Video.objects.exists())
        self.assertFalse(os.path.exists(path))

    def test_other_user_cannot_delete(self):
        create_user("vali")
        self.client.login(username="vali", password=PASSWORD)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Video.objects.exists())

    def test_anonymous_cannot_delete(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Video.objects.exists())

    def test_get_is_not_allowed(self):
        self.client.login(username="ali", password=PASSWORD)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertTrue(Video.objects.exists())

    def test_delete_button_only_for_owner(self):
        detail = reverse("videos:detail", args=[self.video.pk])
        self.assertNotContains(self.client.get(detail), self.url)
        self.client.login(username="ali", password=PASSWORD)
        self.assertContains(self.client.get(detail), self.url)


class ViewCountTests(MediaTestCase):
    def setUp(self):
        self.user = create_user("ali")
        self.video = create_video(create_channel(self.user))
        self.url = reverse("videos:detail", args=[self.video.pk])

    def views(self):
        self.video.refresh_from_db()
        return self.video.views_count

    def test_anonymous_session_counted_once(self):
        for _ in range(3):
            self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(self.views(), 1)
        self.assertEqual(VideoView.objects.filter(user=None).count(), 1)

    def test_different_anonymous_sessions_counted_separately(self):
        self.client.get(self.url)
        Client().get(self.url)
        self.assertEqual(self.views(), 2)

    def test_authenticated_user_counted_once_across_sessions(self):
        for _ in range(2):
            client = Client()
            client.login(username="ali", password=PASSWORD)
            client.get(self.url)
            client.get(self.url)
        self.assertEqual(self.views(), 1)
        self.assertEqual(VideoView.objects.filter(user=self.user).count(), 1)

    def test_views_shown_on_page(self):
        response = self.client.get(self.url)
        self.assertContains(response, "1 marta ko'rilgan")

    def test_db_constraint_prevents_duplicate_user_view(self):
        VideoView.objects.create(video=self.video, user=self.user)
        with self.assertRaises(IntegrityError), transaction.atomic():
            VideoView.objects.create(video=self.video, user=self.user)

    def test_db_constraint_prevents_duplicate_session_view(self):
        VideoView.objects.create(video=self.video, session_key="abc")
        with self.assertRaises(IntegrityError), transaction.atomic():
            VideoView.objects.create(video=self.video, session_key="abc")


class LikeTests(MediaTestCase):
    def setUp(self):
        self.user = create_user("ali")
        self.video = create_video(create_channel(self.user))
        self.url = reverse("videos:like", args=[self.video.pk])

    def test_anonymous_gets_401_json(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 401)
        self.assertIn("login_url", response.json())
        self.assertFalse(Like.objects.exists())

    def test_toggle_like(self):
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(self.url)
        self.assertEqual(response.json(), {"liked": True, "likes_count": 1})
        response = self.client.post(self.url)
        self.assertEqual(response.json(), {"liked": False, "likes_count": 0})
        response = self.client.post(self.url)
        self.assertEqual(response.json(), {"liked": True, "likes_count": 1})
        self.assertEqual(Like.objects.count(), 1)

    def test_likes_from_several_users(self):
        create_user("vali")
        self.client.login(username="ali", password=PASSWORD)
        self.client.post(self.url)
        other = Client()
        other.login(username="vali", password=PASSWORD)
        self.assertEqual(other.post(self.url).json()["likes_count"], 2)

    def test_get_not_allowed(self):
        self.client.login(username="ali", password=PASSWORD)
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_csrf_is_enforced(self):
        client = Client(enforce_csrf_checks=True)
        client.login(username="ali", password=PASSWORD)
        self.assertEqual(client.post(self.url).status_code, 403)

    def test_one_like_per_user_db_constraint(self):
        Like.objects.create(user=self.user, video=self.video)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Like.objects.create(user=self.user, video=self.video)

    def test_like_state_and_count_rendered(self):
        Like.objects.create(user=self.user, video=self.video)
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.get(reverse("videos:detail", args=[self.video.pk]))
        self.assertContains(response, 'aria-pressed="true"')
        self.assertContains(response, '<span class="like-count">1</span>', html=True)

    def test_liked_videos_page(self):
        other_video = create_video(self.video.channel, title="Yoqmagan video")
        Like.objects.create(user=self.user, video=self.video)
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.get(reverse("videos:liked"))
        self.assertContains(response, self.video.title)
        self.assertNotContains(response, other_video.title)


class HomeAndPagesTests(MediaTestCase):
    def setUp(self):
        channel = create_channel(create_user("ali"), name="Python darslari")
        self.v1 = create_video(channel, title="Django asoslari")
        self.v2 = create_video(channel, title="Oshxona sirlari")

    def test_home_lists_all_videos(self):
        response = self.client.get(reverse("videos:home"))
        self.assertContains(response, "Django asoslari")
        self.assertContains(response, "Oshxona sirlari")
        self.assertContains(response, "Python darslari")

    def test_search(self):
        response = self.client.get(reverse("videos:home"), {"q": "django"})
        self.assertContains(response, "Django asoslari")
        self.assertNotContains(response, "Oshxona sirlari")

    def test_trending(self):
        Video.objects.filter(pk=self.v2.pk).update(views_count=10)
        response = self.client.get(reverse("videos:trending"))
        videos = list(response.context["videos"])
        self.assertEqual(videos[0], self.v2)

    def test_missing_video_is_404(self):
        self.assertEqual(self.client.get(reverse("videos:detail", args=[999])).status_code, 404)

    def test_navigation_on_every_page(self):
        urls = [
            reverse("videos:home"),
            reverse("videos:trending"),
            reverse("videos:detail", args=[self.v1.pk]),
            reverse("channels:detail", args=[self.v1.channel.pk]),
            reverse("accounts:login"),
            reverse("accounts:signup"),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'class="navbar"')
                self.assertContains(response, 'id="sidebar"')

    # Media view faqat DEBUG'da URL'ga ulanadi (testlarda DEBUG=False), shuning uchun
    # view'ni to'g'ridan-to'g'ri chaqiramiz.
    def test_media_range_request(self):
        name = self.v1.video_file.name
        factory = RequestFactory()
        response = serve_media(factory.get("/", HTTP_RANGE="bytes=0-9"), name)
        self.assertEqual(response.status_code, 206)
        self.assertEqual(response["Content-Range"], f"bytes 0-9/{self.v1.video_file.size}")
        self.assertEqual(len(b"".join(response.streaming_content)), 10)

        full = serve_media(factory.get("/"), name)
        self.assertEqual(full.status_code, 200)
        self.assertEqual(full["Content-Type"], "video/mp4")
        full.close()

        bad = serve_media(factory.get("/", HTTP_RANGE="bytes=99999-"), name)
        self.assertEqual(bad.status_code, 416)

    def test_media_path_traversal_blocked(self):
        with self.assertRaises(Http404):
            serve_media(RequestFactory().get("/"), "../../manage.py")


class FilterTests(MediaTestCase):
    def test_short_number(self):
        self.assertEqual(short_number(999), "999")
        self.assertEqual(short_number(1500), "1,5 ming")
        self.assertEqual(short_number(2000), "2 ming")
        self.assertEqual(short_number(3_400_000), "3,4 mln")
