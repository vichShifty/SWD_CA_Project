
import os

import accounts.fields
from cryptography.fernet import Fernet
from django.db import migrations


def encrypt_existing_secrets(apps, schema_editor):
    key = os.environ.get('REWEAR_TOTP_ENCRYPTION_KEY')

    if not key:
        raise RuntimeError(
            'REWEAR_TOTP_ENCRYPTION_KEY environment variable is missing.'
        )

    cipher = Fernet(key.encode())

    User = apps.get_model('accounts', 'User')
    table = schema_editor.connection.ops.quote_name(User._meta.db_table)
    id_column = schema_editor.connection.ops.quote_name('id')
    secret_column = schema_editor.connection.ops.quote_name('totp_secret')

    with schema_editor.connection.cursor() as cursor:
        cursor.execute(
            f'SELECT {id_column}, {secret_column} FROM {table}'
        )
        records = cursor.fetchall()

        for user_id, secret in records:
            if secret:
                encrypted_secret = cipher.encrypt(
                    secret.encode()
                ).decode()

                cursor.execute(
                    f'UPDATE {table} '
                    f'SET {secret_column} = %s '
                    f'WHERE {id_column} = %s',
                    [encrypted_secret, user_id]
                )


def decrypt_existing_secrets(apps, schema_editor):
    key = os.environ.get('REWEAR_TOTP_ENCRYPTION_KEY')

    if not key:
        raise RuntimeError(
            'REWEAR_TOTP_ENCRYPTION_KEY environment variable is missing.'
        )

    cipher = Fernet(key.encode())

    User = apps.get_model('accounts', 'User')
    table = schema_editor.connection.ops.quote_name(User._meta.db_table)
    id_column = schema_editor.connection.ops.quote_name('id')
    secret_column = schema_editor.connection.ops.quote_name('totp_secret')

    with schema_editor.connection.cursor() as cursor:
        cursor.execute(
            f'SELECT {id_column}, {secret_column} FROM {table}'
        )
        records = cursor.fetchall()

        for user_id, secret in records:
            if secret:
                plaintext_secret = cipher.decrypt(
                    secret.encode()
                ).decode()

                cursor.execute(
                    f'UPDATE {table} '
                    f'SET {secret_column} = %s '
                    f'WHERE {id_column} = %s',
                    [plaintext_secret, user_id]
                )


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0005_user_totp_enabled_user_totp_secret'),
    ]

    operations = [
        migrations.RunPython(
            encrypt_existing_secrets,
            decrypt_existing_secrets
        ),
        migrations.AlterField(
            model_name='user',
            name='totp_secret',
            field=accounts.fields.EncryptedCharField(
                blank=True,
                default='',
                max_length=255
            ),
        ),
    ]
