
from django.contrib import admin, messages
from django.db import transaction
from django.utils import timezone
from .models import SellerApplication


@admin.register(SellerApplication)
class SellerApplicationAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'status',
        'submitted_at',
        'reviewed_at',
        'reviewed_by'
    )

    list_filter = ('status', 'submitted_at')

    search_fields = ('user__username', 'user__email')

    readonly_fields = (
        'user',
        'reason',
        'submitted_at',
        'reviewed_at',
        'reviewed_by'
    )

    actions = ['approve_applications', 'reject_applications']

    @admin.action(description="Approve selected applications")
    def approve_applications(self, request, queryset):

        count = 0

        with transaction.atomic():
            for application in queryset.select_related('user'):

                if application.status != 'PENDING':
                    continue

                application.user.role = 'SELLER'
                application.user.save(update_fields=['role'])

                application.status = 'APPROVED'
                application.reviewed_at = timezone.now()
                application.reviewed_by = request.user

                application.save()

                count += 1

        self.message_user(
            request,
            f'{count} application(s) approved.',
            messages.SUCCESS
        )

    @admin.action(description="Reject selected applications")
    def reject_applications(self, request, queryset):

        count = 0

        with transaction.atomic():
            for application in queryset:

                if application.status != 'PENDING':
                    continue

                application.status = 'REJECTED'
                application.reviewed_at = timezone.now()
                application.reviewed_by = request.user

                application.save()

                count += 1

        self.message_user(
            request,
            f'{count} application(s) rejected.',
            messages.WARNING
        )
