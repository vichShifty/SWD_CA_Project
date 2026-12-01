
from django import forms
from .models import Message


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Write your message...',
            })
        }

    def clean_content(self):
        content = self.cleaned_data['content'].strip()

        if not content:
            raise forms.ValidationError(
                'Message cannot be empty.'
            )

        if len(content) > 5000:
            raise forms.ValidationError(
                'Message cannot exceed 5000 characters.'
            )

        return content
