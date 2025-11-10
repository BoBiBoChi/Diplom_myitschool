from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['content', 'rating']
        labels = {
            'content': '',
            'rating': 'Добавить оценку',
        }
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control review-textarea',
                'placeholder': 'Оставьте отзыв...'
            }),
            'rating': forms.NumberInput(attrs={
                'class': 'form-control review-textarea',
                'placeholder': 'Оценка (1.0-10.0)',
                'min': 1,
                'max': 10,
                'step': 0.1
            })
        }