from django.shortcuts import redirect
from django.contrib.auth import logout

class TeacherAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/alamdar_panel/'):
            if request.path in ['/alamdar_panel/login/', '/alamdar_panel/logout/']:
                return self.get_response(request)
            
            if not request.user.is_authenticated or not hasattr(request.user, 'teacher'):
                if request.user.is_authenticated:
                    logout(request)
                return redirect('/alamdar_panel/login/')
            
            if not request.session.get('teacher_authenticated', False):
                logout(request)
                return redirect('/alamdar_panel/login/')
        
        response = self.get_response(request)
        return response