from django.contrib import admin
from authentication.models import User, EmailVerification, ForgetPasswordToken
# Register your models here.

class CustomUser(admin.ModelAdmin):
  
    list_display = ('id','fullname', 'email', 'role')
    search_fields =  ('id', 'fullname', 'email', 'role')


admin.site.register(User, CustomUser)
admin.site.register(EmailVerification)
admin.site.register(ForgetPasswordToken)