from django import forms

from .models import Comment


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        labels = {"text": ""}
        widgets = {
            "text": forms.Textarea(
                attrs={"rows": 1, "placeholder": "Izoh qoldiring...", "maxlength": 1000}
            ),
        }

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if not text:
            raise forms.ValidationError("Izoh bo'sh bo'lishi mumkin emas.")
        return text
