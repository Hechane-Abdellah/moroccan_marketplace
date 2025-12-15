# conversations/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.http import JsonResponse

User = get_user_model()

@login_required
def send_message(request, recipient_id):
    """إرسال رسالة إلى مستخدم"""
    if request.method == 'POST':
        recipient = get_object_or_404(User, id=recipient_id)
        message = request.POST.get('message', '').strip()
        product_id = request.POST.get('product_id')
        
        if not message:
            messages.error(request, 'الرسالة لا يمكن أن تكون فارغة')
            return redirect(request.META.get('HTTP_REFERER', '/'))
        
        # هنا يمكنك إضافة منطق حفظ الرسالة في قاعدة البيانات
        # مؤقتاً سنستخدم رسالة نجاح فقط
        
        messages.success(request, f'تم إرسال رسالتك إلى {recipient.username}')
        
        # إعادة التوجيه إلى صفحة المنتج
        if product_id:
            return redirect('products:detail', product_id=product_id)
        return redirect('conversations:inbox')
    
    return redirect('products:list')

@login_required
def inbox(request):
    """صندوق الوارد"""
    context = {
        'title': 'صندوق الوارد',
    }
    return render(request, 'conversations/inbox.html', context)

@login_required
def thread_detail(request, thread_id):
    """تفاصيل محادثة"""
    context = {
        'title': 'المحادثة',
    }
    return render(request, 'conversations/thread.html', context)