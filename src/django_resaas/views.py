"""Public view namespace for RESAAS applications.

`from django_resaas.views import BaseAPIView, registerView` gives the same objects as
`django_resaas.saas.core.base.views`. `registerView` is the supported alias of `register_view`.
(`django_resaas.view` is the backend welcome page, unrelated.)
"""

from django_resaas.saas.core.base.views import BaseAPIView, register_view, registerView

__all__ = ["BaseAPIView", "register_view", "registerView"]
