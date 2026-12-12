from django import forms

from .models import Channel


class ChannelForm(forms.ModelForm):
    class Meta:
        model = Channel
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Masalan: Python darslari"}),
            "description": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Kanalingiz nima haqida?"}
            ),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if not name:
            raise forms.ValidationError("Kanal nomi bo'sh bo'lishi mumkin emas.")
        clash = Channel.objects.filter(name__iexact=name).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("Bu nomdagi kanal allaqachon mavjud.")
        return name
