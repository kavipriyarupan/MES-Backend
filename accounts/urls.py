from django.urls import path
from .views import RegisterView, LoginView, ForgotPasswordView, ChangePasswordView , GetUsersView, EditUserView, DeleteUserView,UserExistenceCheckView
urlpatterns = [
path('register', RegisterView.as_view(), name='register'),
path('login/', LoginView.as_view(), name='login'),
path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
path('change-password/', ChangePasswordView.as_view(), name='change-password'),
path('users/', GetUsersView.as_view(), name='get-users'),
path('edit-user/<str:user_id>', EditUserView.as_view(), name='edit_user'),
path('delete-user/<str:user_id>', DeleteUserView.as_view(), name='delete-user'),
path('check-user', UserExistenceCheckView.as_view(), name='check-user'),]