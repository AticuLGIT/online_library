from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib import messages

from .models import Book, Review, Category
from .forms import ReviewForm, BookForm, RegisterForm, LoginForm
from django.contrib.auth.models import User

# Admin check
def is_admin(user):
    return user.is_staff

# Book list with search, filter, and pagination
def book_list(request):
    query = request.GET.get('q')
    category = request.GET.get('category')
    page_number = request.GET.get('page')

    books = Book.objects.all()
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))
    if category:
        books = books.filter(category__name__icontains=category)

    paginator = Paginator(books, 6)  # 6 books per page
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()
    return render(request, 'books/book_list.html', {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'category': category
    })

# Book detail with reviews
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    reviews = book.review_set.all()

    # Check if current user has already reviewed
    has_reviewed = False
    if request.user.is_authenticated:
        has_reviewed = reviews.filter(user=request.user).exists()

    return render(request, 'books/book_detail.html', {
        'book': book,
        'reviews': reviews,
        'has_reviewed': has_reviewed
    })


# Admin-only book creation
@user_passes_test(is_admin)
def add_book(request):
    form = BookForm()
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully.')
            return redirect('book_list')
    return render(request, 'books/add_book.html', {'form': form})
@login_required
def edit_book(request, pk):
    if not request.user.is_staff:
        messages.error(request, "You don't have permission to edit books.")
        return redirect('book_detail', pk=pk)

    book = get_object_or_404(Book, pk=pk)
    form = BookForm(instance=book)

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully.')
            return redirect('book_detail', pk=pk)

    return render(request, 'books/book_form.html', {'form': form, 'book': book})
@login_required
def delete_book(request, pk):
    if not request.user.is_staff:
        messages.error(request, "You don't have permission to delete books.")
        return redirect('book_detail', pk=pk)

    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        book.delete()
        messages.success(request, 'Book deleted successfully.')
        return redirect('book_list')

    return render(request, 'books/confirm_delete_book.html', {'book': book})

# Authenticated review submission
@login_required
def add_review(request, book_id):
    book = get_object_or_404(Book, pk=book_id)

    # Check if user already reviewed this book
    existing_review = Review.objects.filter(book=book, user=request.user).first()
    if existing_review:
        messages.warning(request, 'You have already reviewed this book. You can edit your review instead.')
        return redirect('book_detail', pk=book_id)

    form = ReviewForm()
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.book = book
            review.user = request.user
            review.save()
            messages.success(request, 'Review submitted.')
            return redirect('book_detail', pk=book_id)

    return render(request, 'books/review_form.html', {
        'form': form,
        'book': book
    })


# User registration
def register(request):
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('login')
    return render(request, 'books/register.html', {'form': form})

# User login
def login_view(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user)
                return redirect('book_list')
            messages.error(request, 'Invalid credentials.')
    return render(request, 'books/login.html', {'form': form})

# User logout
def logout_view(request):
    logout(request)
    return redirect('book_list')
@login_required
def edit_review(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    form = ReviewForm(instance=review)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Review updated.')
            return redirect('book_detail', pk=review.book.pk)
    return render(request, 'books/review_form.html', {
        'form': form,
        'book': review.book
    })
@login_required
def delete_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    
    # Ensure only the review's author can delete
    if review.user != request.user:
        messages.error(request, "You don't have permission to delete this review.")
        return redirect('book_detail', pk=review.book.pk)

    if request.method == 'POST':
        book_id = review.book.pk
        review.delete()
        messages.success(request, 'Review deleted.')
        return redirect('book_detail', pk=book_id)

    return render(request, 'books/confirm_delete.html', {'review': review})
