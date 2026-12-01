from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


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