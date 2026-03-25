from django.contrib import admin
from revoraapp.models import Contact, UserDetails, CompanyProfile, JobPosting, JobApplication, Follower, Userpost

# Register your models here.
admin.site.register(UserDetails)
admin.site.register(CompanyProfile)
admin.site.register(JobPosting)
admin.site.register(JobApplication)
admin.site.register(Follower)
admin.site.register(Userpost)
admin.site.register(Contact)