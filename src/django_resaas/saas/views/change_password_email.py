from django.contrib import auth
from django.core.exceptions import ValidationError

from rest_framework import generics, permissions, status
from rest_framework.response import Response

from django_resaas.saas.core.utils.translate import Translate
from django_resaas.saas.core.validators.password import StrongPasswordValidator
from django_resaas.useraccess.models.user import User
from django_resaas.saas.serializers.login import LoginSerializer
from django_resaas.saas.core.base.response_mixin import ResaasResponseMixin


class ChangePasswordEmailAPIView(ResaasResponseMixin, generics.GenericAPIView):
    """
    POST password/change/email/  {email, password, passwordNova}

    PROTECTED: it changes the password of the SIGNED-IN account. It used to be
    public - anyone could probe another account's password (no session, no
    throttle) and replace it - so the account in `email` must now be the
    authenticated one.
    """

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        email = str(request.data.get('email') or '').strip().lower()

        if not email or email != str(request.user.email or '').strip().lower():
            return Response(
                {
                    'alert_error': Translate.tdc(
                        request,
                        'The current password is incorrect'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        user = auth.authenticate(
            email=request.data.get('email'),
            password=request.data.get('password')
        )

        if not user:
            return Response(
                {
                    'alert_error': Translate.tdc(
                        request,
                        'The current password is incorrect'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            StrongPasswordValidator().validate(request.data.get('passwordNova', ''), user=user)
        except ValidationError as error:
            return Response(
                {'alert_error': error.messages[0]},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.get(id=user.id)
        user.set_password(request.data.get('passwordNova'))
        user.save()

        return Response(
            {
                'alert_success': Translate.tdc(
                    request,
                    'Password changed successfully'
                )
            },
            status=status.HTTP_202_ACCEPTED
        )


