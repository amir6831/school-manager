import jdatetime
from django import template
from django.utils import timezone

register = template.Library()

@register.filter
def to_persian_date(value):
    if value:
        try:
            gregorian_date = value
            if hasattr(value, 'date'):
                gregorian_date = value.date()
            
            persian_date = jdatetime.date.fromgregorian(date=gregorian_date)
            return persian_date.strftime('%Y/%m/%d')
        except:
            return value
    return value

@register.filter
def to_persian_datetime(value):
    if value:
        try:
            persian_datetime = jdatetime.datetime.fromgregorian(datetime=value)
            return persian_datetime.strftime('%Y/%m/%d %H:%M')
        except:
            return value
    return value