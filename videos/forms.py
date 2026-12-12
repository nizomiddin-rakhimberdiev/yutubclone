from django import forms

from .models import Video


class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ["title", "description", "video_file", "thumbnail"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Video sarlavhasi"}),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Tomoshabinlarga video haqida aytib bering"}
            ),
            "video_file": forms.ClearableFileInput(
                attrs={"accept": "video/mp4,video/webm,video/ogg,video/quicktime,.mp4,.m4v,.mov,.webm,.ogv,.ogg"}
            ),
            "thumbnail": forms.ClearableFileInput(
                attrs={"accept": "image/jpeg,image/png,image/webp"}
            ),
        }
        help_texts = {
            "video_file": "MP4, WebM, OGG yoki MOV. Maksimal hajm — 200 MB.",
            "thumbnail": "JPG, PNG yoki WebP, 5 MB gacha. Berilmasa, videoning kadri ko'rsatiladi.",
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Sarlavha bo'sh bo'lishi mumkin emas.")
        return title

    def clean_description(self):
        description = self.cleaned_data["description"].strip()
        if not description:
            raise forms.ValidationError("Tavsif bo'sh bo'lishi mumkin emas.")
        return description
