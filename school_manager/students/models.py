from django.db import models
from django.core.validators import MinLengthValidator
from django.contrib.auth.models import User
from django.utils import timezone
import jdatetime
from datetime import datetime

class Student(models.Model):
    GENDER_CHOICES = [
        ('M', 'پسر'),
        ('F', 'دختر'),
    ]

    first_name = models.CharField(max_length=100, verbose_name='نام')
    last_name = models.CharField(max_length=100, verbose_name='نام خانوادگی')
    national_code = models.CharField(
        max_length=10,
        verbose_name='کد ملی',
        validators=[MinLengthValidator(10)],
        unique=True
    )
    age = models.IntegerField(verbose_name='سن')
    city = models.CharField(max_length=50, verbose_name='شهر', blank=True, default='ثبت نشده')
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name='جنسیت')
    phone_number = models.CharField(max_length=15, blank=True, verbose_name='شماره تماس')
    address = models.TextField(blank=True, verbose_name='آدرس')
    registration_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت نام')

    class Meta:
        verbose_name = 'حکمت جو'
        verbose_name_plural = 'حکمت جویان'

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.city}"

    def get_persian_registration_date(self):
        """تبدیل تاریخ ثبت نام به تاریخ شمسی"""
        try:
            persian_date = jdatetime.date.fromgregorian(date=self.registration_date)
            return persian_date.strftime('%Y/%m/%d')
        except:
            return self.registration_date.strftime('%Y/%m/%d')

    @property
    def registration_date_persian(self):
        return self.get_persian_registration_date()

class Teacher(models.Model):
    ACCESS_LEVELS = [
        ('basic', 'پایه'),
        ('advanced', 'پیشرفته'),
        ('admin', 'مدیر علمداران'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='حساب کاربری')
    phone_number = models.CharField(max_length=15, verbose_name='شماره تماس')
    subject = models.CharField(max_length=100, verbose_name='درس تدریس')
    experience_years = models.IntegerField(default=0, verbose_name='سابقه تدریس (سال)')
    bio = models.TextField(blank=True, verbose_name='توضیحات')
    hire_date = models.DateField(auto_now_add=True, verbose_name='تاریخ استخدام')
    access_level = models.CharField(max_length=10, choices=ACCESS_LEVELS, default='basic', verbose_name='سطح دسترسی')

    class Meta:
        verbose_name = 'علمدار'
        verbose_name_plural = 'علمداران'

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} - {self.subject}"

    def get_persian_hire_date(self):
        """تبدیل تاریخ استخدام به تاریخ شمسی"""
        try:
            persian_date = jdatetime.date.fromgregorian(date=self.hire_date)
            return persian_date.strftime('%Y/%m/%d')
        except:
            return self.hire_date.strftime('%Y/%m/%d')

    @property
    def hire_date_persian(self):
        return self.get_persian_hire_date()

class Homework(models.Model):
    # تعریف GRADE_CHOICES قبل از استفاده
    GRADE_CHOICES = [
        ('حضرت عمار', 'حضرت عمار'),
        ('حضرت یاسر', 'حضرت یاسر'),
    ]
    
    FILE_TYPES = [
        ('text', 'متن'),
        ('pdf', 'PDF'),
        ('image', 'تصویر'),
        ('video', 'ویدیو'),
        ('audio', 'صدا'),
    ]

    title = models.CharField(max_length=200, verbose_name='عنوان تکلیف')
    description = models.TextField(verbose_name='توضیحات', blank=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, verbose_name='علمدار')
    file = models.FileField(upload_to='homeworks/', verbose_name='فایل تکلیف')
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, verbose_name='نوع فایل')
    grade = models.CharField(
        max_length=20,  # افزایش طول برای متن فارسی
        choices=GRADE_CHOICES,
        verbose_name='دوره',
        blank=True,
        null=True
    )
    city = models.CharField(max_length=50, verbose_name='شهر')
    deadline = models.DateField(verbose_name='مهلت تحویل', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'تکلیف'
        verbose_name_plural = 'تکالیف'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.teacher.user.first_name}"

    def get_file_icon(self):
        icons = {
            'text': '📝',
            'pdf': '📄',
            'image': '🖼️',
            'video': '🎬',
            'audio': '🎵',
        }
        return icons.get(self.file_type, '📎')

    def get_file_size(self):
        if self.file:
            size = self.file.size
            if size < 1024 * 1024:
                return f"{size / 1024:.1f} KB"
            return f"{size / (1024 * 1024):.1f} MB"
        return "0 KB"

class StudentUser(models.Model):
    """حساب کاربری برای حکمت‌جویان"""
    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        verbose_name='حکمت‌جو'
    )
    username = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='نام کاربری'
    )
    password = models.CharField(
        max_length=128,
        verbose_name='رمز عبور'
    )  # بعداً hash می‌شه
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )


class Meta:
    verbose_name = 'حساب حکمت‌جو'
    verbose_name_plural = 'حساب‌های حکمت‌جویان'

def __str__(self):
    return f"{self.student.first_name} {self.student.last_name} ({self.username})"

def set_password(self, raw_password):
    """Hash کردن رمز عبور"""
    from django.contrib.auth.hashers import make_password
    self.password = make_password(raw_password)
    self.save()

def check_password(self, raw_password):
    """بررسی رمز عبور"""
    from django.contrib.auth.hashers import check_password
    return check_password(raw_password, self.password)