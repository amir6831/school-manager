from django import template
import jdatetime
from datetime import datetime

register = template.Library()

@register.filter
def persian_date(value):
    if not value:
        return ""
    
    try:
        # تبدیل تاریخ میلادی به شمسی
        persian_date = jdatetime.datetime.fromgregorian(datetime=value)
        return persian_date.strftime('%Y/%m/%d')
    except:
        return value

@register.filter
def persian_datetime(value):
    if not value:
        return ""
    
    try:
        # تبدیل تاریخ و زمان میلادی به شمسی
        persian_dt = jdatetime.datetime.fromgregorian(datetime=value)
        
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
        
        month_en = persian_dt.strftime('%B')
        month_fa = months.get(month_en, month_en)
        
        return f"{persian_dt.day} {month_fa} {persian_dt.year}، ساعت {persian_dt.strftime('%H:%M')}"
    except:
        return value