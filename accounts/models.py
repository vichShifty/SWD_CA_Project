from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from .fields import EncryptedCharField
#--
class User(AbstractUser):
    ROLE_CHOICES = [
        ('USER', 'User'),
        ('SELLER', 'Seller'),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='USER'
    )
    
    totp_secret = EncryptedCharField(
        max_length=255,
        blank=True,
        default=''
    )

    totp_enabled = models.BooleanField(
        default=False
    )
    totp_last_used_step = models.BigIntegerField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.username

class SellerApplication(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='seller_applications'
    )

    reason = models.TextField(
        blank=True,
        help_text="Why do you want to become a seller?"
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_seller_applications'
    )

    def __str__(self):
        return f"{self.user.username} - {self.status}"

class TwoFactorLoginAttempt(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='two_factor_attempt'
    )

    failed_attempts = models.PositiveIntegerField(
        default=0
    )

    locked_until = models.DateTimeField(
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.failed_attempts} failed attempts"


class TwoFactorRecoveryCode(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recovery_codes'
    )

    code_hash = models.CharField(
        max_length=128
    )

    used_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        status = 'Used' if self.used_at else 'Unused'
        return f"{self.user.username} - {status} recovery code"


class PasswordLoginAttempt(models.Model):
    username = models.CharField(
        max_length=150
    )

    ip_address = models.GenericIPAddressField()

    failed_attempts = models.PositiveIntegerField(
        default=0
    )

    locked_until = models.DateTimeField(
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['username', 'ip_address'],
                name='unique_password_login_attempt'
            )
        ]

    def __str__(self):
        return f"{self.username} - {self.ip_address}"
