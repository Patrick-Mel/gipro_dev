from django import forms
from .models import Idea, IdeaAttachment, IdeaComment


class IdeaForm(forms.ModelForm):
    class Meta:
        model = Idea
        fields = ["title", "description", "objectives", "domain"]


class IdeaAttachmentForm(forms.ModelForm):
    class Meta:
        model = IdeaAttachment
        fields = ["file"]


class IdeaCommentForm(forms.ModelForm):
    class Meta:
        model = IdeaComment
        fields = ["content"]
        widgets = {"content": forms.Textarea(attrs={"rows": 3})}

