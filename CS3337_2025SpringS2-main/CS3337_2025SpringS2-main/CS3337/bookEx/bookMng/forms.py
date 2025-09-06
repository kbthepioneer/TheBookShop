from django import forms
from django.forms import ModelForm
from .models import Book, Review


class BookForm(ModelForm):
    class Meta:
        model = Book
        fields = [
            'name',
            'web',
            'genre',
            'price',
            'picture',
            'description',
        ]

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['content']