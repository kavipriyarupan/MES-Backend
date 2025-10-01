import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.contrib.auth.hashers import make_password, check_password
from enum import IntEnum


class Role(IntEnum):
    SUPERADMIN = 1
    ADMIN = 2
    MANAGER = 3
    OPERATOR = 4


class CustomUserManager(BaseUserManager):
    def create_user(self, user_id, name, password, role_id, created_by, **extra_fields):
        if not user_id:
            raise ValueError("The User ID must be set")
        
        user = self.model(
            user_id=user_id,
            name=name,
            role_id=role_id,
            created_by=created_by,
            **extra_fields
        )
        user.set_password(password) 
        user.save(using=self._db)
        return user

    def create_superuser(self, user_id, name, password, role_id=Role.SUPERADMIN, created_by="system"):
        return self.create_user(user_id, name, password, role_id, created_by)

class CustomUser(AbstractBaseUser):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    role_id = models.IntegerField(choices=[(role.value, role.name) for role in Role])
    user_id = models.CharField(max_length=255, unique=True)
    created_by = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'user_id'
    REQUIRED_FIELDS = ['name', 'role_id', 'created_by']

    def set_password(self, raw_password):
        """Store password using Django's built-in hashing method"""
        self.password = make_password(raw_password)  

    def check_password(self, raw_password):
        """Verify password using Django's built-in check_password method"""
        return check_password(raw_password, self.password)  

    def __str__(self):
        return self.name
