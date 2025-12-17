from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required  # این خط باید بالاتر باشد
from django.contrib import messages
from django.db.models import Q
from .models import Student, Teacher, Homework, StudentUser
from django.utils import timezone
import jdatetime
from datetime import datetime
from django.http import FileResponse

# حالا decoratorها کار می‌کنند
def teacher_login(request):
    # اگر کاربر قبلاً لاگین کرده، به دشبورد بره
    if request.user.is_authenticated:
        try:
            # چک کن که کاربر واقعاً علمدار هست
            teacher = request.user.teacher
            return redirect('teacher_dashboard')
        except Teacher.DoesNotExist:
            # اگر کاربر علمدار نیست، ازش logout کن
            logout(request)
            messages.error(request, 'شما دسترسی علمداران ندارید!')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # چک کردن اینکه کاربر علمدار است
            try:
                teacher = user.teacher
                login(request, user)
                messages.success(request, f'خوش آمدید علمدار گرامی {user.first_name} {user.last_name}!')
                return redirect('teacher_dashboard')
            except Teacher.DoesNotExist:
                messages.error(request, 'شما دسترسی علمداران ندارید!')
        else:
            messages.error(request, 'نام کاربری یا رمز عبور اشتباه است!')
    
    return render(request, 'students/teacher_login.html')

def teacher_logout(request):
    logout(request)
    messages.success(request, 'با موفقیت خارج شدید!')
    return redirect('teacher_login')

@login_required(login_url='/alamdar_panel/login/')
def teacher_dashboard(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        # اگر کاربر علمدار نیست، logout کن و به لاگین برگرد
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    # آمار دانش‌آموزان
    total_students = Student.objects.count()
    boys_count = Student.objects.filter(gender='M').count()
    girls_count = Student.objects.filter(gender='F').count()
    
    # دانش‌آموزان اخیر
    recent_students = Student.objects.order_by('-registration_date')[:5]
    
    # تاریخ شمسی
    current_persian_date = jdatetime.datetime.fromgregorian(datetime=timezone.now())
    current_date = current_persian_date.strftime('%Y/%m/%d - %H:%M')
    
    context = {
        'total_students': total_students,
        'boys_count': boys_count,
        'girls_count': girls_count,
        'recent_students': recent_students,
        'experience_years': teacher.experience_years,
        'current_date': current_date,
        'teacher': teacher,
    }
    
    return render(request, 'students/teacher_dashboard.html', context)

@login_required(login_url='/alamdar_panel/login/')
def teacher_student_list(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    # دریافت پارامترهای فیلتر
    city_filter = request.GET.get('city', '')
    gender_filter = request.GET.get('gender', '')
    search_query = request.GET.get('search', '')
    
    # فیلتر کردن دانش‌آموزان
    students = Student.objects.all()
    
    if city_filter:
        students = students.filter(city=city_filter)
    
    if gender_filter:
        students = students.filter(gender=gender_filter)
    
    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(national_code__icontains=search_query)
        )
    
    # آمار
    total_students = students.count()
    boys_count = students.filter(gender='M').count()
    girls_count = students.filter(gender='F').count()
    
    context = {
        'students': students,
        'total_students': total_students,
        'boys_count': boys_count,
        'girls_count': girls_count,
        'current_filters': {
            'city': city_filter,
            'gender': gender_filter,
            'search': search_query,
        }
    }
    
    return render(request, 'students/teacher_student_list.html', context)

@login_required(login_url='/alamdar_panel/login/')
def add_student(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    if request.method == 'POST':
        try:
            # ایجاد دانش‌آموز جدید
            student = Student(
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
                national_code=request.POST.get('national_code'),
                age=request.POST.get('age'),
                city=request.POST.get('city'),
                grade=request.POST.get('grade'),
                gender=request.POST.get('gender'),
                phone_number=request.POST.get('phone_number', ''),
                address=request.POST.get('address', '')
            )
            student.save()
            
            messages.success(request, 'حکمت‌جوی جدید با موفقیت ثبت شد!')
            return redirect('teacher_student_list')
            
        except Exception as e:
            messages.error(request, f'خطا در ثبت حکمت‌جو: {str(e)}')
    
    return render(request, 'students/add_student.html')

@login_required(login_url='/alamdar_panel/login/')
def teacher_profile(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    if request.method == 'POST':
        # بروزرسانی اطلاعات کاربر
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        # بروزرسانی اطلاعات علمدار
        teacher.phone_number = request.POST.get('phone_number', '')
        teacher.subject = request.POST.get('subject', '')
        teacher.experience_years = request.POST.get('experience_years', 0)
        teacher.bio = request.POST.get('bio', '')
        teacher.save()
        
        messages.success(request, 'اطلاعات پروفایل با موفقیت به روزرسانی شد!')
        return redirect('teacher_profile')
    
    # آمار برای نمایش در پروفایل
    total_students = Student.objects.count()
    
    context = {
        'teacher': teacher,
        'total_students': total_students,
    }
    
    return render(request, 'students/teacher_profile.html', context)

@login_required(login_url='/alamdar_panel/login/')
def edit_student(request, student_id):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    try:
        student = Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        messages.error(request, 'حکمت‌جوی مورد نظر یافت نشد!')
        return redirect('teacher_student_list')
    
    if request.method == 'POST':
        try:
            student.first_name = request.POST.get('first_name')
            student.last_name = request.POST.get('last_name')
            student.national_code = request.POST.get('national_code')
            student.age = request.POST.get('age')
            student.city = request.POST.get('city', '')
            student.gender = request.POST.get('gender')
            student.phone_number = request.POST.get('phone_number', '')
            student.address = request.POST.get('address', '')
            student.save()
            
            messages.success(request, 'اطلاعات حکمت‌جو با موفقیت به‌روزرسانی شد!')
            return redirect('teacher_student_list')
            
        except Exception as e:
            messages.error(request, f'خطا در به‌روزرسانی: {str(e)}')
    
    context = {
        'teacher': teacher,
        'student': student,
    }
    
    return render(request, 'students/edit_student.html', context)

@login_required(login_url='/alamdar_panel/login/')
def delete_student(request, student_id):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    try:
        student = Student.objects.get(id=student_id)
        student.delete()
        messages.success(request, 'حکمت‌جو با موفقیت حذف شد!')
    except Student.DoesNotExist:
        messages.error(request, 'حکمت‌جوی مورد نظر یافت نشد!')
    except Exception as e:
        messages.error(request, f'خطا در حذف حکمت‌جو: {str(e)}')
    
    return redirect('teacher_student_list')

@login_required(login_url='/alamdar_panel/login/')
def teacher_statistics(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    from django.db.models import Count, Avg
    
    # آمار کلی دانش‌آموزان
    total_students = Student.objects.count()
    boys_count = Student.objects.filter(gender='M').count()
    girls_count = Student.objects.filter(gender='F').count()
    
    # آمار بر اساس کلاس
    city_stats = Student.objects.values('city').annotate(
        count=Count('id'),
        boys=Count('id', filter=Q(gender='M')),
        girls=Count('id', filter=Q(gender='F'))
    ).order_by('city')
    
    # میانگین سن
    avg_age = Student.objects.aggregate(avg_age=Avg('age'))['avg_age']
    
    # آمار بر اساس جنسیت
    gender_stats = Student.objects.values('gender').annotate(
        count=Count('id')
    )
    
    context = {
        'total_students': total_students,
        'boys_count': boys_count,
        'girls_count': girls_count,
        'city_stats': city_stats,
        'gender_stats': gender_stats,
        'avg_age': round(avg_age, 1) if avg_age else 0,
        'teacher': teacher,
    }
    
    return render(request, 'students/teacher_statistics.html', context)

# توابع ساده برای صفحاتی که هنوز کامل نشدن
@login_required(login_url='/alamdar_panel/login/')
def teacher_boys(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    boys = Student.objects.filter(gender='M')
    context = {
        'students': boys,
        'teacher': teacher,
        'title': 'حکمت‌جویان پسر'
    }
    return render(request, 'students/teacher_student_list.html', context)

@login_required(login_url='/alamdar_panel/login/')
def teacher_girls(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    girls = Student.objects.filter(gender='F')
    context = {
        'students': girls,
        'teacher': teacher,
        'title': 'حکمت‌جویان دختر'
    }
    return render(request, 'students/teacher_student_list.html', context)

@login_required(login_url='/alamdar_panel/login/')
def teacher_homework(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    # دریافت تکالیف این علمدار
    homeworks = Homework.objects.filter(teacher=teacher).order_by('-created_at')
    
    # آمار
    total_homeworks = homeworks.count()
    active_homeworks = homeworks.filter(is_active=True).count()
    
    context = {
        'teacher': teacher,
        'homeworks': homeworks,
        'total_homeworks': total_homeworks,
        'active_homeworks': active_homeworks,
    }
    
    return render(request, 'students/teacher_homework.html', context)

@login_required(login_url='/alamdar_panel/login/')
def add_homework(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    if request.method == 'POST':
        try:
            # ایجاد تکلیف جدید
            homework = Homework(
                title=request.POST.get('title'),
                description=request.POST.get('description', ''),
                teacher=teacher,
                file=request.FILES.get('file'),
                file_type=request.POST.get('file_type'),
                city=request.POST.get('city'),
                grade=request.POST.get('grade'),
                deadline=request.POST.get('deadline') or None,
                is_active=True
            )
            homework.save()
            
            messages.success(request, 'تکلیف جدید با موفقیت اضافه شد!')
            return redirect('teacher_homework')
            
        except Exception as e:
            messages.error(request, f'خطا در ایجاد تکلیف: {str(e)}')
    
    context = {
        'teacher': teacher,
        'file_types': Homework.FILE_TYPES,
        'grades': Homework.GRADE_CHOICES,
    }
    
    return render(request, 'students/add_homework.html', context)

@login_required(login_url='/alamdar_panel/login/')
def delete_homework(request, homework_id):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    try:
        homework = Homework.objects.get(id=homework_id, teacher=teacher)
        homework.delete()
        messages.success(request, 'تکلیف با موفقیت حذف شد!')
    except Homework.DoesNotExist:
        messages.error(request, 'تکلیف مورد نظر یافت نشد!')
    except Exception as e:
        messages.error(request, f'خطا در حذف تکلیف: {str(e)}')
    
    return redirect('teacher_homework')

@login_required(login_url='/alamdar_panel/login/')
def toggle_homework(request, homework_id):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'شما دسترسی علمداران ندارید!')
        return redirect('teacher_login')
    
    try:
        homework = Homework.objects.get(id=homework_id, teacher=teacher)
        homework.is_active = not homework.is_active
        homework.save()
        
        status = "فعال" if homework.is_active else "غیرفعال"
        messages.success(request, f'تکلیف با موفقیت {status} شد!')
    except Homework.DoesNotExist:
        messages.error(request, 'تکلیف مورد نظر یافت نشد!')
    
    return redirect('teacher_homework')


def student_login(request):
    """ورود حکمت‌جویان"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        try:
            student_user = StudentUser.objects.get(username=username, is_active=True)
            if student_user.check_password(password):
                # ذخیره اطلاعات در session
                request.session['student_id'] = student_user.student.id
                request.session['student_name'] = f"{student_user.student.first_name} {student_user.student.last_name}"
                messages.success(request, f'خوش آمدید {student_user.student.first_name}!')
                return redirect('student_dashboard')  # همین درسته
            else:
                messages.error(request, 'رمز عبور اشتباه است!')
        except StudentUser.DoesNotExist:
            messages.error(request, 'نام کاربری یافت نشد!')
    
    return render(request, 'students/student_login.html')

def student_logout(request):
    """خروج حکمت‌جو"""
    if 'student_id' in request.session:
        del request.session['student_id']
        del request.session['student_name']
    messages.success(request, 'با موفقیت خارج شدید!')
    return redirect('student_login')

def student_dashboard(request):
    """داشبورد حکمت‌جو"""
    if 'student_id' not in request.session:
        return redirect('student_login')
    
    try:
        student = Student.objects.get(id=request.session['student_id'])
        # دریافت تکالیف مربوط به شهر دانش‌آموز (یا grade اگر دارید)
        homeworks = Homework.objects.filter(
            grade=student.grade,  # اگر grade دارید
            # یا اگر city دارید:
            # Q(grade=student.grade) | Q(grade='همه')  # اگر می‌خواید برای همه باشه
            is_active=True
        ).order_by('-created_at')
        
        context = {
            'student': student,
            'homeworks': homeworks,
            'student_name': request.session.get('student_name', 'حکمت‌جو'),
        }
        return render(request, 'students/student_dashboard.html', context)
        
    except Student.DoesNotExist:
        messages.error(request, 'حکمت‌جوی یافت نشد!')
        return redirect('student_login')

def download_homework(request, homework_id):
    """دانلود تکلیف"""
    if 'student_id' not in request.session:
        return redirect('student_login')
    
    try:
        homework = Homework.objects.get(id=homework_id, is_active=True)
        # بررسی آیا دانش‌آموز به این تکلیف دسترسی داره
        student = Student.objects.get(id=request.session['student_id'])
        
        # اگر براساس city فیلتر می‌کنید:
        # if homework.city == student.city or homework.city == 'همه':
        # اگر براساس grade فیلتر می‌کنید:
        if homework.grade == student.grade or homework.grade == 'همه':
            response = FileResponse(homework.file.open(), as_attachment=True)
            response['Content-Disposition'] = f'attachment; filename="{homework.title}_{homework.file.name}"'
            return response
        else:
            messages.error(request, 'شما دسترسی به این تکلیف ندارید!')
            return redirect('student_dashboard')
            
    except Homework.DoesNotExist:
        messages.error(request, 'تکلیف یافت نشد!')
        return redirect('student_dashboard')