from django.urls import path
from .import views

urlpatterns = [
    path('', views.index, name='index'),
    path('postbook', views.postbook, name='postbook'),
    path('displaybooks', views.displaybooks, name='displaybooks'),
    path('mybooks', views.mybooks, name='mybooks'),
    path('book_detail/<int:book_id>', views.book_detail, name='book_detail'),
    path('book_delete/<int:book_id>', views.book_delete, name='book_delete'),
    path('aboutus', views.aboutus, name='aboutus'),
    #path('search', views.search, name='search'),
    path('cart', views.view_cart, name='view_cart'),
    path('remove_from_cart/<int:item_id>', views.remove_from_cart, name='remove_from_cart'),
    path('cart/<int:item_id>', views.update_cart_item, name='update_cart_item'),
    path('add_to_cart/<int:book_id>', views.add_to_cart, name='add_to_cart'),
    path('book_detail_add_to_cart/<int:book_id>', views.book_detail_add_to_cart, name='book_detail_add_to_cart'),
    path('favorites/', views.favorite_list, name='favorite_list'),
    path('favorites/add/<int:book_id>/', views.add_favorite, name='add_favorite'),
    path('favorites/remove/<int:book_id>/', views.remove_favorite, name='remove_favorite'),
    path('search_books/', views.display_books, name='search_books'),
    path('purchase/<int:item_id>', views.purchase, name='purchase'),
    path('purchased_books', views.purchased_books, name='purchased_books'),
    path('reviews/delete/<int:review_id>/<int:book_id>/', views.delete_review, name='delete_review'),
    path('contactus', views.contactus, name='contactus'),
]

