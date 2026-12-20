"""Public serializer namespace for RESAAS applications.

`from django_resaas.serializers import BaseSerializer` is the same class as
`django_resaas.saas.core.base.serializers.BaseSerializer`; nothing is re-implemented.
"""

from django_resaas.saas.core.base.serializers import BaseSerializer

__all__ = ["BaseSerializer"]
