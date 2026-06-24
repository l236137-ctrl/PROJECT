from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.contrib.auth.models import User
from .models import Todo, Document, ChatMessage

@staff_member_required
def admin_stats(request):
    context = {
        'total_users':     User.objects.count(),
        'total_todos':     Todo.objects.count(),
        'completed_todos': Todo.objects.filter(done=True).count(),
        'total_docs':      Document.objects.count(),
        'total_chats':     ChatMessage.objects.count(),
    }
    return render(request, 'admin/stats.html', context)