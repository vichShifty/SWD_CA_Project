# SWD_CA_Project
Secure Web Development - CA : Project

ReWear - Secure Online Thrift Marketplace

1. Project Overview
ReWear is a Django based web-application developed for CA: Project of the Secure Web Development Module at National College of Ireland. It is a online platform where users can login, apply to be sellers, look through listings and chat with sellers with the inbuilt messaging system. 

The objective of this project is to develop a sucrutiy integrated web application. The technology stack used to develop the application are Python, Django, SQLite, HTML, CSS, Bootstrap and PyTOP.

2. Features and Security Objectives
Functional Features :
    - User registration, login and logout
    - Password reset fucntion
    - Guest browsing in marketplace
    - Product search and filtering
    - Seller applications
    - Product creation, deletion and editing
    - Admin aproval of users and listings
    - Upto 5 images uploadable for a product listing
    - Messaginf between buyer and seller
    - Seller dashboard with product management and ability to mark products as sold
Security Features :
    - Django authentication and password hashing
    - TOTP based 2FA for admin and user accounts
    - Protection against repeated password and 2FA code attempts
    - Temporary lockout after 5 failed attempts
    - Access based on role for all users (guests, users, sellers and admin)
    - Ownership checks on the server-side for product management
    - Server-side image validation, including size, file extention and limit to number of files uploadable
    - Protected image access to unauthorised users (guests)
    - User authentication in messages
    - Conversion of private keys into environment variables instead of hardcoded in source code
    - Built in CSRF protection from Django

3. Project Structure

CA2_Project/
│
├── accounts/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── fields.py
│   ├── urls.py
│   └── admin.py
│
├── marketplace/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── admin.py
│
├── chat/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── media/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md

4. Setup and Installation Instructions (for Windows)
Prerequisites - 
    - Python 3.11 or later.
    - Git
    - VS Code (or any python IDE)

Installation - 
    - Clone Repo: 
        >>> git clone https://github.com/vichShifty/SWD_CA_Project.git
        >>> cd SWD_CA_Project
    - Create Virtual Env:
        >>> python -m venv venv
        >>> .\venv\Scripts\Activate.ps1
    - Install Dependencies:
        >>> pip install -r requirements.txt
    - Config Env Variables:
        - Django Secret Key
            >>> python -c "import secrets; print(secrets.token_urlsafe(50))"
        - Fernet encryption key
            >>> python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
        - Set values into env
            >>> $env:DJANGO_SECRET_KEY="your-generated-secret"
            >>> $env:REWEAR_TOTP_ENCRYPTION_KEY="your-generated-fernet-key"
    - Apply DB Migrations:
        >>> python manage.py migrate
    - Create Admin(superuser)
        >>> python manage.py createsuperuser
    - Start Server
        >>> python manage.py runserver
        - Open localhost (http://127.0.0.1:8000/)

5. Usage Guidelines
Guest:
    - Open marketplace to browse items
    - Search for items or filter by category
    - View (limited) product images
    - Register with 2FA to become user
User: 
    - Log in with 2FA
    - Browse product listings
    - View all images and details
    - Message sellers
    - Apply to become seller and wait for admin approval     
Seller:
    - Create product listings and upload images
    - Edit and delete own listings
    - Reply to buyer messages
    - View listings and message other sellers
    - Mark sold products as sold to remove from marketplace.
Admin:
    - Access Django admin interface
    - TOTP based 2FA
    - Approve or reject seller applications
    - Approve or reject product listing and images
    - Manage application records

6. Security Improvements

Authentication - Django authentication and password management
MFA - TOTP based 2FA
Secret Protection - Fernet encryption for stored TOTP secrets
Brute-Force protection - 15 minute lockout if login attempts failed 5 times
Authorisation - Role-based permission and ownership checks on server-side
File handling - File extension validation for images, size limit and maximum number limit for uploads
Resource protection - Protected image viewing and user authentication for chats
CSRF protection - Django's built-in CSRF middleware
Configuration - Sensitive keys are all stored as environment variables

-> Limitations - 
    - HTTPS is not configurised
    - HSTS not implemented
    - CSRF and secure session need confiuration
    - Password lockout is IP dependent

7. Testing Process

Functional and testing process: 

Admin 2FA -- Attempted access wihtout 2FA -- Passed
2FA Lockout -- Entered incorrect verification code 5 times -- Passed
Brute-force protection -- Entered incorrect password 5 times -- Passed
Lockout persistance -- Attempted login through another browser while locked out -- Passed
Image validation -- Uploaded an oversized and more than 5 images -- Passed
Image access control -- Attempted to access images directly -- Passed
Listing authorisation -- Attempted to access pending listing images as another user -- Passed
Message authorisation -- Attempted access to conversations by unauthorised users -- Passed

Static Application Security Testing:

Tool used : Bandit
    - Bandit was used to analyse Python source code for potentially unsafe coding practices. 
    Scan results : 
        Lines of code : 1,862
        High-Severity Findings : 0 
        Medium-Severity Findings : 5
        Low-Severity Findings : 0

        The medium findings were four B608 warnings regarding dynamic SQL statements and the last one was B104 warning related to the fallback IP address value which is a false positive.

    Django security checks were also run which only returned few warnings which do not relate to any major security vulnerabilities.

8. Contributions and References

Some of the main references used in this project are:
    - OWASP Foundation – OWASP Top 10: https://top10.owasp.org/2025/
    - NIST – Secure Software Development Framework: https://doi.org/10.6028/NIST.SP.800-218
    - Django Documentation: https://docs.djangoproject.com/
    - OWASP Cheat Sheet Series: https://cheatsheetseries.owasp.org/
    - Bandit Documentation: https://bandit.readthedocs.io/
    - PyOTP Documentation: https://pyauth.github.io/pyotp/
