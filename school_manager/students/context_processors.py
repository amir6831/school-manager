import jdatetime
from django.utils import timezone
from datetime import datetime
from django.db.models import Count, Q
from .models import Student, Teacher

def persian_date(request):
    """کانتکست پروسسور برای تاریخ و زمان شمسی"""
    try:
        now = timezone.now()
        persian_now = jdatetime.datetime.fromgregorian(datetime=now)
        
        # ترجمه روزهای هفته
        weekdays = {
            'Saturday': 'شنبه',
            'Sunday': 'یکشنبه', 
            'Monday': 'دوشنبه',
            'Tuesday': 'سه‌شنبه',
            'Wednesday': 'چهارشنبه',
            'Thursday': 'پنجشنبه',
            'Friday': 'جمعه'
        }
        
        # ترجمه ماه‌ها
        months = {
            'Farvardin': 'فروردین',
            'Ordibehesht': 'اردیبهشت',
            'Khordad': 'خرداد',
            'Tir': 'تیر',
            'Mordad': 'مرداد',
            'Shahrivar': 'شهریور',
            'Mehr': 'مهر',
            'Aban': 'آبان',
            'Azar': 'آذر',
            'Dey': 'دی',
            'Bahman': 'بهمن',
            'Esfand': 'اسفند'
        }
        
        weekday_en = persian_now.strftime('%A')
        month_en = persian_now.strftime('%B')
        
        weekday_fa = weekdays.get(weekday_en, weekday_en)
        month_fa = months.get(month_en, month_en)
        
        current_persian_date_full = f"{weekday_fa} {persian_now.day} {month_fa} {persian_now.year}"
        current_time = persian_now.strftime('%H:%M')
        
        return {
            'current_persian_date': persian_now.strftime('%Y/%m/%d'),
            'current_persian_date_full': current_persian_date_full,
            'current_persian_datetime': f"{current_persian_date_full} - {current_time}",
            'current_persian_year': persian_now.year,
            'current_persian_month': month_fa,
            'current_persian_day': persian_now.day,
            'current_persian_weekday': weekday_fa,
            'current_persian_time': current_time,
            'is_persian_date_available': True,
        }
    except Exception as e:
        now = timezone.now()
        return {
            'current_persian_date': now.strftime('%Y/%m/%d'),
            'current_persian_date_full': 'تاریخ شمسی در دسترس نیست',
            'current_persian_datetime': now.strftime('%Y/%m/%d %H:%M'),
            'current_persian_year': now.year,
            'current_persian_month': now.strftime('%B'),
            'current_persian_day': now.day,
            'current_persian_weekday': now.strftime('%A'),
            'current_persian_time': now.strftime('%H:%M'),
            'is_persian_date_available': False,
            'date_error': str(e),
        }

def teacher_context(request):
    """افزودن اطلاعات علمدار به تمام تمپلیت‌ها"""
    context = {}
    try:
        if request.user.is_authenticated and hasattr(request.user, 'teacher'):
            teacher = request.user.teacher
            context.update({
                'current_teacher': teacher,
                'teacher_full_name': f"{teacher.user.first_name} {teacher.user.last_name}",
                'teacher_subject': teacher.subject,
                'teacher_experience': teacher.experience_years,
                'teacher_access_level': teacher.get_access_level_display(),
                'teacher_hire_date_persian': get_persian_date_simple(teacher.hire_date),
                'is_teacher_authenticated': True,
            })
        else:
            context.update({
                'current_teacher': None,
                'is_teacher_authenticated': False,
            })
    except Exception as e:
        context.update({
            'current_teacher': None,
            'is_teacher_authenticated': False,
            'teacher_context_error': str(e),
        })
    
    return context

def system_stats(request):
    """آمار کلی سیستم برای نمایش در فوتر یا sidebar"""
    context = {}
    try:
        # آمار حکمت‌جویان
        total_students = Student.objects.count()
        boys_count = Student.objects.filter(gender='M').count()
        girls_count = Student.objects.filter(gender='F').count()
        
        # آمار علمداران
        total_teachers = Teacher.objects.count()
        
        # آمار کلاس‌ها
        grade_stats = Student.objects.values('grade').annotate(
            count=Count('id')
        ).order_by('-count')[:5]  # 5 کلاس پرجمعیت
        
        # جدیدترین ثبت‌نام‌ها
        recent_students_count = Student.objects.filter(
            registration_date__gte=timezone.now() - timezone.timedelta(days=7)
        ).count()
        
        context.update({
            'total_students': total_students,
            'total_teachers': total_teachers,
            'boys_count': boys_count,
            'girls_count': girls_count,
            'recent_students_count': recent_students_count,
            'grade_stats': grade_stats,
            'boys_percentage': round((boys_count / total_students * 100), 1) if total_students > 0 else 0,
            'girls_percentage': round((girls_count / total_students * 100), 1) if total_students > 0 else 0,
        })
        
    except Exception as e:
        context.update({
            'total_students': 0,
            'total_teachers': 0,
            'boys_count': 0,
            'girls_count': 0,
            'recent_students_count': 0,
            'grade_stats': [],
            'stats_error': str(e),
        })
    
    return context

def navigation_context(request):
    """اطلاعات مربوط به نویگیشن و منوها"""
    context = {}
    
    # تعیین صفحه فعال
    current_path = request.path
    active_pages = {
        'dashboard': current_path == '/alamdar_panel/',
        'students': current_path.startswith('/alamdar_panel/students'),
        'statistics': current_path.startswith('/alamdar_panel/statistics'),
        'profile': current_path.startswith('/alamdar_panel/profile'),
    }
    
    context.update({
        'current_path': current_path,
        'active_pages': active_pages,
        'is_alamdar_panel': current_path.startswith('/alamdar_panel/'),
        'is_admin_panel': current_path.startswith('/admin/'),
    })
    
    return context

def user_preferences(request):
    """تنظیمات و ترجیحات کاربر"""
    context = {}
    
    try:
        # تنظیمات تم (دارک/لایت مود)
        theme = request.session.get('theme', 'light')
        context['current_theme'] = theme
        context['is_dark_theme'] = theme == 'dark'
        
        # تنظیمات زبان
        language = request.session.get('language', 'fa')
        context['current_language'] = language
        context['is_persian'] = language == 'fa'
        
        # تنظیمات نمایش
        items_per_page = request.session.get('items_per_page', 20)
        context['items_per_page'] = items_per_page
        
    except Exception as e:
        context.update({
            'current_theme': 'light',
            'is_dark_theme': False,
            'current_language': 'fa',
            'is_persian': True,
            'items_per_page': 20,
            'preferences_error': str(e),
        })
    
    return context

def system_info(request):
    """اطلاعات کلی سیستم"""
    context = {
        'system_name': 'سامانه مدیریت حکمت‌جویان',
        'system_version': '2.0.0',
        'system_year': '1403',
        'developer_name': 'تیم توسعه حکمت',
        'support_email': 'support@hekmat-system.ir',
        'system_description': 'سیستم مدیریت یکپارچه حکمت‌جویان و علمداران',
    }
    return context

def security_context(request):
    """اطلاعات امنیتی و دسترسی"""
    context = {}
    
    try:
        # اطلاعات session
        context.update({
            'session_age': request.session.get('_session_init_timestamp', None),
            'is_secure_connection': request.is_secure(),
            'client_ip': get_client_ip(request),
        })
        
        # اطلاعات دسترسی
        if request.user.is_authenticated:
            context.update({
                'user_last_login': request.user.last_login,
                'user_date_joined': request.user.date_joined,
                'is_admin_user': request.user.is_staff or request.user.is_superuser,
            })
            
    except Exception as e:
        context.update({
            'security_error': str(e),
        })
    
    return context

# 🔧 توابع کمکی
def get_persian_date_simple(gregorian_date):
    """تبدیل ساده تاریخ میلادی به شمسی"""
    try:
        if isinstance(gregorian_date, datetime):
            persian_date = jdatetime.datetime.fromgregorian(datetime=gregorian_date)
        else:
            persian_date = jdatetime.date.fromgregorian(date=gregorian_date)
        return persian_date.strftime('%Y/%m/%d')
    except:
        return gregorian_date.strftime('%Y/%m/%d') if hasattr(gregorian_date, 'strftime') else str(gregorian_date)

def get_client_ip(request):
    """دریافت IP کاربر"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def get_persian_season():
    """دریافت فصل فعلی به فارسی"""
    try:
        now = jdatetime.datetime.now()
        month = now.month
        
        if 1 <= month <= 3:
            return 'بهار'
        elif 4 <= month <= 6:
            return 'تابستان'
        elif 7 <= month <= 9:
            return 'پاییز'
        else:
            return 'زمستان'
    except:
        return 'فصل نامشخص'

# 🎯 کانتکست پروسسور اصلی که همه را ترکیب می‌کند
def global_context(request):
    """کانتکست پروسسور اصلی که تمام اطلاعات را ترکیب می‌کند"""
    context = {}
    
    # ترکیب تمام کانتکست پروسسورها
    context.update(persian_date(request))
    context.update(teacher_context(request))
    context.update(system_stats(request))
    context.update(navigation_context(request))
    context.update(user_preferences(request))
    context.update(system_info(request))
    context.update(security_context(request))
    
    # اطلاعات اضافی
    context.update({
        'current_season': get_persian_season(),
        'is_production': not getattr(request, 'DEBUG', True),
        'app_version': '2.0.0',
    })
    
    return context