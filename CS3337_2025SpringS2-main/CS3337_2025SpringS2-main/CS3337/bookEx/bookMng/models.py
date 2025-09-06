from django.contrib.auth.models import User
from django.db import models

# Create your models here.

class MainMenu(models.Model):
    item = models.CharField(max_length=300, unique=True)
    link = models.CharField(max_length=300, unique=True)
    def __str__(self):
        return self.item


class Book(models.Model):
    name = models.CharField(max_length=200)
    web = models.URLField(max_length=300)
    price = models.DecimalField(decimal_places=2, max_digits=8)
    publishdate = models.DateField(auto_now=True)
    picture = models.FileField(upload_to='bookEx/static/uploads')
    pic_path = models.CharField(max_length=300)
    username = models.ForeignKey(User, blank=True, null=True, on_delete=models.CASCADE)
    book_purchased = models.BooleanField(default=False)

    #added
    genres = [
        ('Fiction', 'Fiction'),
        ('Non-Fiction', 'Non-Fiction'),
    ]
    description = models.TextField(blank=True, null=True)
    genre = models.CharField(max_length=100, choices=genres, blank=True, null=True)
    isbn = models.CharField(max_length=13, unique=True, blank=True, null=True)

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    book = models.ForeignKey('Book', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.book.name} ({self.quantity})"


class Review(models.Model):
    book = models.ForeignKey('bookMng.Book', on_delete=models.CASCADE, related_name='reviews')
    author = models.CharField(max_length=100)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    review_id = models.PositiveIntegerField(default=0)

class FavoriteBook(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_books')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='favorited_by')
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'book')  # prevent duplicate favorites

    def __str__(self):
        return f"{self.user.username} likes {self.book.name}"
