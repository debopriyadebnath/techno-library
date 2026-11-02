
from django.http import JsonResponse
from .models import Profile


def student_list(request):

    if request.method != 'GET':
        return JsonResponse(
            {'error': 'Method not allowed'},
            status=405
        )

    students = Profile.objects.filter(
        role='student'
    ).select_related('user')

    data = []

    for student in students:
        data.append({
            'id': student.id,
            'name': student.name,
            'email': student.user.email,
            'role': student.role
        })

    return JsonResponse(data, safe=False)
