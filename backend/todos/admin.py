from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.db.models import Count
from .models import Todo, Document, ChatMessage


# ── Customize the User display ───────────────────────
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'date_joined', 'is_active', 'todo_count', 'doc_count')
    list_filter = ('is_active', 'is_staff', 'date_joined')
    search_fields = ('username', 'email')
    ordering = ('-date_joined',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            _todo_count=Count('todos', distinct=True),
            _doc_count=Count('documents', distinct=True),
        )

    def todo_count(self, obj):
        return obj._todo_count
    todo_count.short_description = 'Todos'
    todo_count.admin_order_field = '_todo_count'

    def doc_count(self, obj):
        return obj._doc_count
    doc_count.short_description = 'Documents'
    doc_count.admin_order_field = '_doc_count'


# ── Todo Admin ────────────────────────────────────────
@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status_badge', 'created_at')
    list_filter = ('done', 'created_at')
    search_fields = ('title', 'user__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

    def status_badge(self, obj):
        if obj.done:
            return format_html(
                '<span style="background:#d1fae5;color:#065f46;'
                'padding:3px 10px;border-radius:99px;font-size:12px;">Done</span>'
            )
        return format_html(
            '<span style="background:#fef3c7;color:#92400e;'
            'padding:3px 10px;border-radius:99px;font-size:12px;">Pending</span>'
        )
    status_badge.short_description = 'Status'

    # Allow toggling done status directly from list
    actions = ['mark_done', 'mark_pending']

    def mark_done(self, request, queryset):
        queryset.update(done=True)
        self.message_user(request, f"{queryset.count()} todos marked as done.")
    mark_done.short_description = "Mark selected as done"

    def mark_pending(self, request, queryset):
        queryset.update(done=False)
        self.message_user(request, f"{queryset.count()} todos marked as pending.")
    mark_pending.short_description = "Mark selected as pending"


# ── Document Admin ────────────────────────────────────
@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('filename', 'user', 'file_type_badge', 'uploaded_at', 'chat_count')
    list_filter = ('file_type', 'uploaded_at')
    search_fields = ('filename', 'user__username')
    ordering = ('-uploaded_at',)
    readonly_fields = ('uploaded_at', 'chroma_collection')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_chat_count=Count('chats'))

    def file_type_badge(self, obj):
        colors = {
            'pdf':  ('background:#fce7f3;color:#9d174d', 'PDF'),
            'docx': ('background:#dbeafe;color:#1e40af', 'DOCX'),
            'txt':  ('background:#f3f4f6;color:#374151', 'TXT'),
        }
        style, label = colors.get(obj.file_type, ('background:#f3f4f6;color:#374151', obj.file_type.upper()))
        return format_html(
            '<span style="{};padding:3px 10px;border-radius:99px;font-size:12px;">{}</span>',
            style, label
        )
    file_type_badge.short_description = 'Type'

    def chat_count(self, obj):
        return obj._chat_count
    chat_count.short_description = 'Questions asked'
    chat_count.admin_order_field = '_chat_count'

    actions = ['delete_selected']


# ── Chat Message Admin ────────────────────────────────
@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('short_question', 'user', 'document', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('question', 'user__username', 'document__filename')
    ordering = ('-created_at',)
    readonly_fields = ('question', 'answer', 'created_at', 'user', 'document')

    def short_question(self, obj):
        return obj.question[:60] + '...' if len(obj.question) > 60 else obj.question
    short_question.short_description = 'Question'


# ── Re-register User with custom admin ───────────────
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


# ── Customize Admin Site Header ───────────────────────
admin.site.site_header  = "TodoApp Admin"
admin.site.site_title   = "TodoApp Admin"
admin.site.index_title  = "Welcome to TodoApp Admin Panel"