from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.db import models


class Message(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name=_("المرسل")
    )

    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_messages',
        verbose_name=_("المستقبل")
    )

    product = models.ForeignKey(
        'products.Product',   # ⬅️ string reference (مهم)
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_("المنتج")
    )

    content = models.TextField(_("الرسالة"))
    is_read = models.BooleanField(_("مقروءة"), default=False)
    created_at = models.DateTimeField(_("تاريخ الإرسال"), auto_now_add=True)

    class Meta:
        verbose_name = _("رسالة")
        verbose_name_plural = _("الرسائل")
        ordering = ['-created_at']

    def __str__(self):
        return f"من {self.sender} إلى {self.receiver}"
