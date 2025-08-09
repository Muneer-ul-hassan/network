from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
import json
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.core.paginator import Paginator

from .models import User, Post, Follow, Like


def index(request):
    if request.method == "POST":
        content = request.POST["content"]
        if content:
            post = Post(user=request.user, content=content)
            post.save()
            return HttpResponseRedirect(reverse("index"))
    
    post_list = Post.objects.all().order_by("-timestamp")
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    
    liked_posts = []
    if request.user.is_authenticated:
        liked_posts = Like.objects.filter(user=request.user).values_list('post_id', flat=True)

    return render(request, "network/index.html", {
        "posts": posts,
        "liked_posts": liked_posts
    })


def profile(request, username):
    profile_user = User.objects.get(username=username)
    post_list = Post.objects.filter(user=profile_user).order_by("-timestamp")
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    
    if request.method == "POST":
        if request.POST.get("follow"):
            follow = Follow(follower=request.user, following=profile_user)
            follow.save()
        elif request.POST.get("unfollow"):
            Follow.objects.filter(follower=request.user, following=profile_user).delete()
        
        return HttpResponseRedirect(reverse("profile", args=[username]))

    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()

    liked_posts = []
    if request.user.is_authenticated:
        liked_posts = Like.objects.filter(user=request.user).values_list('post_id', flat=True)

    return render(request, "network/profile.html", {
        "profile_user": profile_user,
        "posts": posts,
        "is_following": is_following,
        "liked_posts": liked_posts,
        "followers_count": profile_user.follower_users.count(),
        "following_count": profile_user.following_users.count()
    })


def following(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))

    following_users = Follow.objects.filter(follower=request.user).values_list('following__id', flat=True)
    post_list = Post.objects.filter(user__in=following_users).order_by("-timestamp")
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    liked_posts = []
    if request.user.is_authenticated:
        liked_posts = Like.objects.filter(user=request.user).values_list('post_id', flat=True)

    return render(request, "network/following.html", {
        "posts": posts,
        "liked_posts": liked_posts
    })


def edit_post(request, post_id):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
        
    post = Post.objects.get(pk=post_id)
    if post.user != request.user:
        return HttpResponse("Unauthorized", status=401)

    if request.method == "PUT":
        data = json.loads(request.body)
        post.content = data["content"]
        post.save()
        return JsonResponse({"message": "Post updated successfully."})


def like_post(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Unauthenticated user."}, status=403)
    
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return JsonResponse({"error": "Post not found."}, status=404)

    like, created = Like.objects.get_or_create(user=request.user, post=post)

    if not created:
        like.delete()

    return JsonResponse({
        "likes": post.likes.count(),
        "liked": created
    })


def follow_view(request, username):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Unauthenticated user."}, status=403)

    try:
        target_user = User.objects.get(username=username)
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found."}, status=404)

    if request.user == target_user:
        return JsonResponse({"error": "You cannot follow yourself."}, status=400)

    follow, created = Follow.objects.get_or_create(follower=request.user, following=target_user)

    if not created:
        follow.delete()

    return JsonResponse({
        "is_following": created,
        "followers_count": target_user.follower_users.count()
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.profile_picture = f'https://api.dicebear.com/8.x/avataaars/svg?seed={username}'
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")
