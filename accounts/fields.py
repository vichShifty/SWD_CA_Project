
import os

from cryptography.fernet import Fernet
from django.db import models


def get_encryption_cipher():
    key = os.environ.get('REWEAR_TOTP_ENCRYPTION_KEY')

    if not key:
        raise RuntimeError(
            'REWEAR_TOTP_ENCRYPTION_KEY environment variable is missing.'
        )

    return Fernet(key.encode())


class EncryptedCharField(models.CharField):

    def from_db_value(self, value, expression, connection):
        if not value:
            return value

        try:
            return get_encryption_cipher().decrypt(
                value.encode()
            ).decode()
        except Exception as error:
            raise ValueError(
                'Unable to decrypt the stored TOTP secret. '
                'Check the encryption key.'
            ) from error

    def get_prep_value(self, value):
        value = super().get_prep_value(value)

        if not value:
            return value

        return get_encryption_cipher().encrypt(
            value.encode()
        ).decode()
