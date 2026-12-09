from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password


class EmailOrUsernameModelBackend:
    """
    Authentication backend that allows login with either username or email.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate a user by checking both username and email fields.
        """
        if username is None:
            return None

        UserModel = get_user_model()

        # Try to find user by username first
        try:
            user = UserModel.objects.get(username=username)
        except UserModel.DoesNotExist:
            # If not found by username, try email
            try:
                user = UserModel.objects.get(email=username)
            except UserModel.DoesNotExist:
                return None

        # Verify the password
        if not check_password(password, user.password):
            return None

        return user

    def get_user(self, user_id):
        try:
            return get_user_model().objects.get(pk=user_id)
        except get_user_model().DoesNotExist:
            return None