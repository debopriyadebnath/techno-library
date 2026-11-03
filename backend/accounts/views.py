
import json

from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Q

from .models import Profile


def student_list(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    students = Profile.objects.filter(
        role='student'
    ).select_related('user').annotate(
        issued_books=Count('transaction', filter=Q(transaction__status='issued'))
    )

    data = []

    for student in students:
        data.append({
            'id': student.id,
            'name': student.name,
            'email': student.user.email,
            'role': student.role,
            'issued_books': student.issued_books
        })

    return JsonResponse(data, safe=False)


@csrf_exempt
def user_login(request):

    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST.dict()

        if not isinstance(data, dict):
            return JsonResponse({'error': 'Invalid request data.'}, status=400)

        email = data.get('email', '').strip()
        password = data.get('password', '')
        requested_role = data.get('role', '').strip().lower()

        if not email or not password or requested_role not in ['student', 'teacher', 'admin']:
            return JsonResponse({'error': 'Please enter valid login details.'}, status=400)

        profile = Profile.objects.select_related('user').filter(
            user__email=email,
            role=requested_role
        ).first()

        if profile is None:
            return JsonResponse({'error': 'Invalid email, password or account type.'}, status=401)

        user = authenticate(
            request,
            username=profile.user.username,
            password=password
        )

        if user is None:
            return JsonResponse({'error': 'Invalid email or password.'}, status=401)

        login(request, user)

        return JsonResponse({
            'message': 'Login successful!',
            'user_id': profile.id,
            'name': profile.name,
            'email': user.email,
            'role': profile.role
        })

    except (ValueError, json.JSONDecodeError):
        return JsonResponse({'error': 'Invalid request data.'}, status=400)


@csrf_exempt
def user_logout(request):

    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    logout(request)

    return JsonResponse({'message': 'Logged out successfully!'})


def current_user(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required.'}, status=401)

    profile = Profile.objects.select_related('user').filter(
        user=request.user
    ).first()
    if profile is None:
        return JsonResponse({'error': 'Profile not found.'}, status=404)

    return JsonResponse({
        'id': profile.id,
        'name': profile.name,
        'email': profile.user.email,
        'role': profile.role,
    })
