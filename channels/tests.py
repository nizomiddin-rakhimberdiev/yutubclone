from django.urls import reverse

from videos.testing import MediaTestCase, create_channel, create_user, create_video

from .models import Channel

PASSWORD = "Str0ng-pass-123"


class ChannelTests(MediaTestCase):
    def setUp(self):
        self.user = create_user("ali")
        self.create_url = reverse("channels:create")

    def test_create_requires_login(self):
        response = self.client.get(self.create_url)
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={self.create_url}")

    def test_create_channel(self):
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(self.create_url, {"name": "Ali TV", "description": "Kanal haqida"})
        channel = Channel.objects.get()
        self.assertRedirects(response, channel.get_absolute_url())
        self.assertEqual(channel.owner, self.user)
        self.assertEqual(channel.description, "Kanal haqida")

    def test_only_one_channel_per_user(self):
        channel = create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(self.create_url, {"name": "Ikkinchi kanal"})
        self.assertRedirects(response, channel.get_absolute_url())
        self.assertEqual(Channel.objects.count(), 1)

    def test_channel_name_must_be_unique(self):
        create_channel(create_user("vali"), name="Ali TV")
        self.client.login(username="ali", password=PASSWORD)
        response = self.client.post(self.create_url, {"name": "ali tv"})
        self.assertIn("name", response.context["form"].errors)

    def test_detail_shows_only_own_videos(self):
        my_channel = create_channel(self.user)
        other_channel = create_channel(create_user("vali"))
        create_video(my_channel, title="Mening videom")
        create_video(other_channel, title="Begona video")
        response = self.client.get(my_channel.get_absolute_url())
        self.assertContains(response, my_channel.name)
        self.assertContains(response, "Mening videom")
        self.assertNotContains(response, "Begona video")

    def test_owner_can_edit(self):
        channel = create_channel(self.user)
        self.client.login(username="ali", password=PASSWORD)
        self.client.post(reverse("channels:edit"), {"name": "Yangi nom", "description": "Yangi tavsif"})
        channel.refresh_from_db()
        self.assertEqual(channel.name, "Yangi nom")

    def test_edit_controls_only_for_owner(self):
        channel = create_channel(self.user)
        self.assertNotContains(self.client.get(channel.get_absolute_url()), reverse("channels:edit"))
        self.client.login(username="ali", password=PASSWORD)
        self.assertContains(self.client.get(channel.get_absolute_url()), reverse("channels:edit"))

    def test_my_channel_redirects(self):
        self.client.login(username="ali", password=PASSWORD)
        self.assertRedirects(self.client.get(reverse("channels:mine")), self.create_url)
        channel = create_channel(self.user)
        self.assertRedirects(self.client.get(reverse("channels:mine")), channel.get_absolute_url())
