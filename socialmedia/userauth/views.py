from itertools import chain
from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Followers, LikePost, Post, Profile
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import JobCircular
import requests
import logging
from django.conf import settings


def signup(request):
    if request.method == 'POST':
        fnm = request.POST.get('fnm')
        emailid = request.POST.get('emailid')
        pwd = request.POST.get('pwd')
        cpwd = request.POST.get('cpwd')

        # Check if passwords match
        if pwd != cpwd:
            invalid = "Passwords do not match"
            return render(request, 'signup.html', {'invalid': invalid})

        # Check if user or email already exists
        if User.objects.filter(username=fnm).exists():
            invalid = "Username already taken"
            return render(request, 'signup.html', {'invalid': invalid})
        if User.objects.filter(email=emailid).exists():
            invalid = "Email already registered"
            return render(request, 'signup.html', {'invalid': invalid})

        # Try creating the user
        try:
            my_user = User.objects.create_user(username=fnm, email=emailid, password=pwd)
            my_user.save()

            # Create corresponding profile
            new_profile = Profile.objects.create(user=my_user, id_user=my_user.id)
            new_profile.save()

            login(request, my_user)
            return redirect('/')
        except Exception as e:
            invalid = f"Signup failed: {str(e)}"
            return render(request, 'signup.html', {'invalid': invalid})

    return render(request, 'signup.html')




def loginn(request):
    if request.method == 'POST':
        fnm = request.POST.get('fnm')
        pwd = request.POST.get('pwd')
        userr = authenticate(request, username=fnm, password=pwd)

        if userr is not None:
            login(request, userr)
            return redirect('/')
        else:
            invalid = "Invalid Credentials"
            return render(request, 'loginn.html', {'invalid': invalid})

    return render(request, 'loginn.html')


@login_required(login_url='/loginn')
def logoutt(request):
    logout(request)
    return redirect('/loginn')


logger = logging.getLogger(__name__)


@login_required(login_url='/loginn')
def home(request):
    # Your existing post and profile fetch logic
    following_users = Followers.objects.filter(follower=request.user.username).values_list('user', flat=True)

    post = Post.objects.filter(
        Q(user=request.user.username) | Q(user__in=following_users)
    ).order_by('-created_at')

    profile, created = Profile.objects.get_or_create(
        user=request.user,
        defaults={'id_user': request.user.id}
    )
    
    # Jobs fetching logic from JSearch API
    jobs_data = []           
    job_fetch_error = None 
    data = None 

    try:
        api_key = settings.RAPIDAPI_KEY
        api_host = settings.RAPIDAPI_HOST
        
        print(f"DEBUG: Using API Key (first 5 chars): {api_key[:5]}...")
        print(f"DEBUG: Using API Host: {api_host}")

        search_query = "Web Developer remote"

        api_url = f"https://{api_host}/search"

        querystring = {
            "query": search_query,
            "page": "1",
            "num_pages": "1"
        }

        headers = {
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": api_host
        }

        response = requests.get(api_url, headers=headers, params=querystring)
        response.raise_for_status()

        data = response.json()

        if data and 'data' in data:
            for item in data['data']:
                jobs_data.append({
                    "title": item.get("job_title", ""),
                    "company_name": item.get("employer_name", ""),
                    "company_logo_url": item.get("employer_logo", ""),
                    "location": item.get("job_city", "") or item.get("job_country", ""),
                    "salary": item.get("job_min_salary", ""),
                    "posted_at": item.get("job_posted_at_friendly", ""),
                    "description": item.get("job_description", ""),
                    "apply_url": item.get("job_apply_link", ""),
                })
            if not jobs_data:
                job_fetch_error = f"No job listings found for '{search_query}'."
        elif data and data.get('message'):
            job_fetch_error = f"API Error: {data['message']}"
        else:
            job_fetch_error = "Unexpected job API response format. Could not retrieve jobs."

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to connect to job API: {e}")
        job_fetch_error = f"Failed to connect to job API. Please try again later. ({e})"
    except ValueError as e:
        logger.error(f"Failed to decode JSON from job API: {e}")
        job_fetch_error = f"Failed to understand job API response. ({e})"
    except Exception as e:
        logger.error(f"An unexpected error occurred while fetching jobs: {e}")
        job_fetch_error = f"An unexpected error occurred while fetching jobs. ({e})"

    context = {
        'post': post,
        'profile': profile,
        'jobs_data': jobs_data,
        'job_error': job_fetch_error,
    }

    print("API Response Data:", data)
    print("Jobs data after processing:", jobs_data)
    print("Job fetch error message:", job_fetch_error)

    return render(request, 'main.html', context)



@login_required(login_url='/loginn')
def upload(request):
    if request.method == 'POST':
        user = request.user.username
        image = request.FILES.get('image_upload')
        caption = request.POST['caption']

        new_post = Post.objects.create(user=user, image=image, caption=caption)
        new_post.save()

        return redirect('/')
    else:
        return redirect('/')


@login_required(login_url='/loginn')
def likes(request, id):
    if request.method == 'GET':
        username = request.user.username
        post = get_object_or_404(Post, id=id)

        like_filter = LikePost.objects.filter(post_id=id, username=username).first()

        if like_filter is None:
            LikePost.objects.create(post_id=id, username=username)
            post.no_of_likes += 1
        else:
            like_filter.delete()
            post.no_of_likes -= 1

        post.save()
        return redirect('/#' + str(id))


@login_required(login_url='/loginn')
def explore(request):
    post = Post.objects.all().order_by('-created_at')
    profile = Profile.objects.get(user=request.user)

    context = {
        'post': post,
        'profile': profile
    }
    return render(request, 'explore.html', context)


@login_required(login_url='/loginn')
def profile(request, id_user):
    user_object = User.objects.get(username=id_user)
    profile = Profile.objects.get(user=request.user)
    user_profile = Profile.objects.get(user=user_object)
    user_posts = Post.objects.filter(user=id_user).order_by('-created_at')
    user_post_length = len(user_posts)

    follower = request.user.username
    user = id_user

    if Followers.objects.filter(follower=follower, user=user).first():
        follow_unfollow = 'Unfollow'
    else:
        follow_unfollow = 'Follow'

    user_followers = Followers.objects.filter(user=id_user).count()
    user_following = Followers.objects.filter(follower=id_user).count()

    context = {
        'user_object': user_object,
        'user_profile': user_profile,
        'user_posts': user_posts,
        'user_post_length': user_post_length,
        'profile': profile,
        'follow_unfollow': follow_unfollow,
        'user_followers': user_followers,
        'user_following': user_following,
    }

    if request.user.username == id_user:
        if request.method == 'POST':
            image = request.FILES.get('image', user_profile.profileimg)
            bio = request.POST['bio']
            location = request.POST['location']

            user_profile.profileimg = image
            user_profile.bio = bio
            user_profile.location = location
            user_profile.save()

            return redirect('/profile/' + id_user)

        return render(request, 'profile.html', context)

    return render(request, 'profile.html', context)


@login_required(login_url='/loginn')
def delete(request, id):
    post = Post.objects.get(id=id)
    post.delete()
    return redirect('/profile/' + request.user.username)


@login_required(login_url='/loginn')
def search_results(request):
    query = request.GET.get('q')
    users = Profile.objects.filter(user__username__icontains=query)
    posts = Post.objects.filter(caption__icontains=query)

    context = {
        'query': query,
        'users': users,
        'posts': posts,
    }
    return render(request, 'search_user.html', context)


@login_required(login_url='/loginn')
def home_post(request, id):
    post = Post.objects.get(id=id)
    profile = Profile.objects.get(user=request.user)
    context = {
        'post': post,
        'profile': profile
    }
    return render(request, 'main.html', context)


def follow(request):
    if request.method == 'POST':
        follower = request.POST['follower']
        user = request.POST['user']

        existing = Followers.objects.filter(follower=follower, user=user).first()

        if existing:
            existing.delete()
        else:
            Followers.objects.create(follower=follower, user=user)

        return redirect('/profile/' + user)
    else:
        return redirect('/')
    
@login_required(login_url='/loginn')
def post_job(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        company = request.POST.get('company')
        location = request.POST.get('location')

        print(f"Received: {title}, {company}, {location}")  # Debug print

        job = JobCircular.objects.create(
            user=request.user,
            title=title,
            description=description,
            company=company,
            location=location
        )

        print(f"Created job circular with ID: {job.id}")  # Debug print

        return redirect('/jobs')

    return render(request, 'post_job.html')


@login_required(login_url='/loginn')
def view_jobs(request):
    jobs = JobCircular.objects.all().order_by('-posted_at')
    return render(request, 'jobs.html', {'jobs': jobs})


@login_required
def profile_view(request):
    return render(request, 'profile.html')


@login_required
def settings_view(request):
    return render(request, 'settings.html')

@login_required
def edit_profile(request):
    if request.method == "POST":
        profile = Profile.objects.get(user=request.user)

        bio = request.POST.get('bio')
        location = request.POST.get('location')
        profileimg = request.FILES.get('profileimg')

        if bio is not None:
            profile.bio = bio
        if location is not None:
            profile.location = location
        if profileimg:
            profile.profileimg = profileimg

        profile.save()
        return redirect(f'/profile/{request.user.username}')
    return redirect('/')