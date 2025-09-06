from decimal import Decimal
import random
from datetime import datetime

import requests
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import MainMenu, CartItem, Book, Review, FavoriteBook

# Create your views here.
from .forms import BookForm, ReviewForm
from django.http import HttpResponseRedirect


from django.views.generic.edit import CreateView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy


def index(request):
    books = Book.objects.all()

    for b in books:
        if b.picture and hasattr(b.picture, 'url'):
            b.pic_path = b.picture.url[14:]

    cart_count = get_cart_count(request)

    return render(request, 'bookMng/index.html', {
        'item_list': MainMenu.objects.all(),
        'books': books,
        'cart_count': cart_count
    })


def search(request):
    query = request.GET.get('name', '')
    books = Book.objects.filter(name__icontains=query) if query else []

    for b in books:
        if b.picture and hasattr(b.picture, 'url'):
            b.pic_path = b.picture.url[14:]

    return render(request, 'bookMng/search.html', {
        'item_list': MainMenu.objects.all(),
        'books': books,
        'query': query
    })



def aboutus(request):
    cart_count = get_cart_count(request)
    return render(request,
                  'bookMng/aboutus.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'cart_count': cart_count
                  }
                  )

def postbook(request):
    if not request.user.is_authenticated:
        return render(request, 'bookMng/postbook.html', {
            'message': 'You must be logged in to add a book to the database.',
            'item_list': MainMenu.objects.all(),
        })
    submitted = False
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            try:
                book.username = request.user
            except Exception:
                pass
            book.save()
            return HttpResponseRedirect('postbook?submitted=true')
    else:
        form = BookForm()
        if 'submitted' in request.GET:
            submitted = True

    cart_count = get_cart_count(request)
    return render(request,
                  'bookMng/postbook.html',
                  {
                      'form': form,
                      'item_list': MainMenu.objects.all(),
                      'submitted': submitted,
                      'cart_count': cart_count
                  }
                  )


def displaybooks(request):
    books = Book.objects.all()

    for b in books:
        if b.picture and hasattr(b.picture, 'url'):
                b.pic_path = b.picture.url[14:]

    user = request.user if request.user.is_authenticated else None
    cart_items = CartItem.objects.filter(user=user)

    cart_book_ids = [item.book.id for item in cart_items]
    cart_count = get_cart_count(request)

    if request.user.is_authenticated:
        favorite_ids = FavoriteBook.objects.filter(user=request.user).values_list('book_id', flat=True)
    else:
        favorite_ids = []

    return render(request, 'bookMng/displaybooks.html', {
        'item_list': MainMenu.objects.all(),
        'books': books,
        'cart_book_ids': cart_book_ids,
        'cart_count': cart_count,
        'favorite_ids': favorite_ids,
    })

def mybooks(request):
    books = []
    cart_count = get_cart_count(request)
    if request.user.is_authenticated:
        if request.user.is_superuser: #this is so that if the admin is logged in, they can delete any book
            books = Book.objects.all()
        else:
            books = Book.objects.filter(username=request.user)

        for b in books:
            if b.picture and hasattr(b.picture, 'url'):
                b.pic_path = b.picture.url[14:]

    return render(request, 'bookMng/mybooks.html', {
        'item_list': MainMenu.objects.all(),
        'books': books,
        'is_logged_in': request.user.is_authenticated,
        'cart_count': cart_count
    })


def book_detail(request, book_id):

    book = Book.objects.get(id=book_id)

    if book.picture and hasattr(book.picture, 'url'):
            book.pic_path = book.picture.url[14:]

    user = request.user if request.user.is_authenticated else None
    cart_items = CartItem.objects.filter(user=user)
    cart_book_ids = [item.book.id for item in cart_items]
    cart_count = get_cart_count(request)

    reviews = book.reviews.all().order_by('-created_at')

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            time_curr = timezone.now()
            new_review = form.save(commit=False)
            new_review.book = book
            new_review.author = request.user.username  # Auto-fill author with logged-in username
            new_review.review_id = user.id+int(time_curr.timestamp())
            new_review.save()
            print(f"Review id: {new_review.review_id}")
            return redirect('book_detail', book_id=book_id)
    else:
        form = ReviewForm()

    return render(request,
                  'bookMng/book_detail.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'book': book,
                      'cart_count': cart_count,
                      'cart_book_ids': cart_book_ids,
                      'reviews': reviews,
                      'form': form
                  }
                  )

def book_delete(request, book_id):

    book = Book.objects.get(id=book_id)
    book.delete()

    return render(request,
                  'bookMng/book_delete.html',
                  {
                      'item_list': MainMenu.objects.all(),
                  }
                  )

class Register(CreateView):
    template_name = 'registration/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('register-success')

    def form_valid(self, form):
        form.save()
        return HttpResponseRedirect(self.success_url)

#shopping cart function
def add_to_cart(request, book_id):
    book = Book.objects.get(id=book_id)

    user = request.user if request.user.is_authenticated else None
    cart_item, created = CartItem.objects.get_or_create(user=user, book=book)

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('displaybooks')

def remove_from_cart(request, item_id):
    cart_item = CartItem.objects.get(id=item_id)

    if request.method == 'POST':
        cart_item.delete()

    return redirect('view_cart')


def update_cart_item(request, item_id):
    cart_item = CartItem.objects.get(id=item_id)
    action = request.POST.get('action')

    if action == 'increase':
        cart_item.quantity += 1
        cart_item.save()
    elif action == 'decrease':
        cart_item.quantity -= 1
        if cart_item.quantity <= 0:
            cart_item.delete()
        else:
            cart_item.save()

    return redirect('view_cart')


def view_cart(request):
    user = request.user if request.user.is_authenticated else None

    cart_items = CartItem.objects.filter(user=user)

    total_cost = 0
    for item in cart_items:
        if item.book.picture and hasattr(item.book.picture, 'url'):
            item.book.pic_path = item.book.picture.url[14:]
        total_cost += item.book.price * item.quantity

    cart_count = get_cart_count(request)

    return render(request, 'bookMng/cart.html', {
        'item_list': MainMenu.objects.all(),
        'cart_items': cart_items,
        'total_cost': total_cost,
        'cart_count': cart_count
    })

def get_cart_count(request):
    cart_count = 0
    user = request.user if request.user.is_authenticated else None

    cart_items = CartItem.objects.filter(user=user)
    for item in cart_items:
        cart_count += item.quantity

    return cart_count

#add to cart function for book detail
def book_detail_add_to_cart(request, book_id):
    book = Book.objects.get(id=book_id)

    user = request.user if request.user.is_authenticated else None
    cart_item, created = CartItem.objects.get_or_create(user=user, book=book)

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('book_detail', book_id=book_id)

# List user's favorite books
def favorite_list(request):
    cart_count = get_cart_count(request)
    if not request.user.is_authenticated:
        return render(request, 'bookMng/favorite_list.html', {
            'message': 'You must be logged in to view your favorite books.',
            'item_list': MainMenu.objects.all(),
        })

    favorites = FavoriteBook.objects.filter(user=request.user).select_related('book')

    for fav in favorites:
        book = fav.book
        if book.picture and hasattr(book.picture, 'url'):
            book.pic_path = book.picture.url[14:]


    return render(request, 'bookMng/favorite_list.html',{
        'favorites': favorites,
        'item_list': MainMenu.objects.all(),
        'cart_count': cart_count
   })

# Add a book to favorites
def add_favorite(request, book_id):
    if not request.user.is_authenticated:
        return render(request, 'bookMng/favorite_list.html', {
            'message': 'You must be logged in to add a book to your favorite books.',
            'item_list': MainMenu.objects.all(),
        })

    book = get_object_or_404(Book, id=book_id)
    FavoriteBook.objects.get_or_create(user=request.user, book=book)
    return redirect('displaybooks')

# Remove a book from favorites
def remove_favorite(request, book_id):
    if not request.user.is_authenticated:
        return render(request, 'bookMng/favorite_list.html', {
            'message': 'You must be logged in to view your favorite books.',
            'item_list': MainMenu.objects.all(),
        })

    book = get_object_or_404(Book, id=book_id)
    FavoriteBook.objects.filter(user=request.user, book=book).delete()

    next_url = request.POST.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('displaybooks')


def display_books(request):
    query = request.GET.get('q', 'fiction')  # default search term
    url = f"https://www.googleapis.com/books/v1/volumes?q={query}"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        for item in data.get('items', []):
            volume_info = item.get('volumeInfo', {})
            title = volume_info.get('title', '')
            description = volume_info.get('description', '')
            thumbnail = volume_info.get('imageLinks', {}).get('thumbnail', '')
            isbn = ''
            for identifier in volume_info.get('industryIdentifiers', []):
                if identifier.get('type') == 'ISBN_13':
                    isbn = identifier.get('identifier')

            if isbn and not Book.objects.filter(isbn=isbn).exists():
                Book.objects.create(
                    name=title,
                    web=volume_info.get('previewLink', ''),
                    price=Decimal(random.uniform(10, 100)).quantize(Decimal('0.01')),
                    publishdate='2000-01-01',
                    picture=None,  # Don't save to FileField (because it's a URL)
                    pic_path=thumbnail,
                    book_purchased=False,# Store the image URL here
                    description=description,
                    genre='Fiction',
                    isbn=isbn,
                    username=request.user if request.user.is_authenticated else None
                )

    books = Book.objects.filter(name__icontains=query)

    # Example favorites/cart logic
    cart_book_ids = request.session.get('cart', [])
    favorite_ids = request.session.get('favorites', [])

    return render(request, 'bookMng/displaybooks.html', {
        'books': books,
        'cart_book_ids': cart_book_ids,
        'favorite_ids': favorite_ids,
        'item_list': MainMenu.objects.all(),
    })

def purchase(request,item_id):
    user = request.user if request.user.is_authenticated else None

    books = Book.objects.filter(username=user, id=item_id, book_purchased=True)

    Book.objects.filter(username=user, id=item_id).update(book_purchased=True)

    cart_item = CartItem.objects.filter(book_id=item_id, user=request.user).first()

    if cart_item:
        cart_item.delete()
    else:
        return HttpResponse("Item not found in your cart", status=404)

    return render(request, 'bookMng/mybooks.html', {
        'item_list': MainMenu.objects.all(),
        'is_logged_in': request.user.is_authenticated,
        'books': books,

    })


def contactus(request):
    cart_count = get_cart_count(request)
    return render(request,
                  'bookMng/contactus.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'cart_count': cart_count
                  }
                  )

def purchased_books(request):
    books = []
    cart_count = get_cart_count(request)
    if request.user.is_authenticated:
        if request.user.is_superuser:  # this is so that if the admin is logged in, they can delete any book
            books = Book.objects.all()
        else:
            books = Book.objects.filter(username=request.user)
        for b in books:
            if b.picture and hasattr(b.picture, 'url'):
                b.pic_path = b.picture.url[14:]

    return render(request, 'bookMng/purchased_books.html', {
        'item_list': MainMenu.objects.all(),
        'books': books,
        'is_logged_in': request.user.is_authenticated,
        'cart_count': cart_count
    })

def delete_review(request, review_id, book_id):

    for review in Review.objects.all():
        print(review.review_id)
        if review.review_id == review_id:
            print("found review")
            review.delete()
            return redirect('book_detail', book_id=book_id)

    return redirect('book_detail', book_id=book_id)