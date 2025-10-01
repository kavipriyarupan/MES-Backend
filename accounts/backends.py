from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist

class EmployeeIDBackend:
    """
    Custom authentication backend for authenticating users based on employee_id.
    """
    def authenticate(self, request, employee_id=None, password=None):
        try:
            user = get_user_model().objects.get(employee_id=employee_id)
            if user.check_password(password):
                return user
        except ObjectDoesNotExist:
            return None
        return None

    def get_user(self, user_id):
        try:
            return get_user_model().objects.get(pk=user_id)
        except ObjectDoesNotExist:
            return None
