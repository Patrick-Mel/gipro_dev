from django.contrib import admin
from .models import Idea, IdeaAttachment, IdeaComment, IdeaStatusHistory


@admin.register(Idea)
class IdeaAdmin(admin.ModelAdmin):
    list_display = ("title", "domain", "status", "created_by", "created_at")
    list_filter = ("status", "domain")
    search_fields = ("title", "description", "domain", "created_by__username")


@admin.register(IdeaAttachment)
class IdeaAttachmentAdmin(admin.ModelAdmin):
    list_display = ("idea", "file", "uploaded_at")


@admin.register(IdeaComment)
class IdeaCommentAdmin(admin.ModelAdmin):
    list_display = ("idea", "author", "created_at")


@admin.register(IdeaStatusHistory)
class IdeaStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ("idea", "previous_status", "new_status", "changed_by", "changed_at")

# Register your models here.
