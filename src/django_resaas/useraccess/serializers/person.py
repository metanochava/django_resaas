
from rest_framework import serializers


from django_resaas.useraccess.models.person import Person
from django_resaas.serializers import BaseSerializer
from django_resaas.saas.serializers.address import AddressSerializer
from django_resaas.saas.serializers.user import UserSerializer
from django_resaas.organizations.models.entity_user import EntityUser

class PersonSerializer(BaseSerializer):
    # NOT a nested UserSerializer(source='user'): that dumps the user's theme/
    # layout settings on every person payload. Only the account summary the
    # profile view shows is exposed - see get_user_data().
    user_data = serializers.SerializerMethodField()
    profile = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()

    # Person inherits AddressMixin (core/base/mixins/address.py) - see
    # BranchSerializer for the identical pattern/rationale.
    address = AddressSerializer(required=False, allow_null=True)

    class Meta:
        model = Person
        fields = "__all__"

    def validate(self, attrs):
        attrs = super().validate(attrs)

        # Linking a Person to a login account exposes that account's username,
        # email and mobile (get_user_data). Only the request's own user or a
        # member of the current Entity may be linked; never another Entity's user.
        user = attrs.get("user")
        request = self.context.get("request")

        if user is None or request is None or request.user.is_superuser:
            return attrs

        if user.pk == request.user.pk:
            return attrs

        entity_id = getattr(request, "entity_id", None)
        if entity_id and EntityUser.objects.filter(entity_id=entity_id, user_id=user.pk).exists():
            return attrs

        raise serializers.ValidationError({"user": "This user is not a member of the current entity."})

    def get_profile(self, obj):
        if not obj.user:
            return None

        data = UserSerializer(obj.user,
            context={  **self.context, "include_fields": ["profile"], # 👈 escolhe aqui
        }).data
        return data['profile']

    USER_SUMMARY_FIELDS = ("username", "email", "mobile", "is_verified_mobile", "is_verified_email")

    def get_user_data(self, obj):
        """Read-only summary of the linked login account (None when the
        Person has no User). profile keeps the same file shape as `profile`."""
        user = obj.user
        if not user:
            return None

        data = {"id": str(user.id)}
        data.update({name: getattr(user, name) for name in self.USER_SUMMARY_FIELDS})
        data["profile"] = self.get_profile(obj)
        return data

    def get_age(self, obj):
        # Person.age is a @property, not a method - obj.age() would try
        # to call its result (an int or None) as a function.
        return obj.age

    def create(self, validated_data):
        address_data = validated_data.pop("address", None)

        person = super().create(validated_data)

        if address_data:
            person.set_address(**address_data)

        return person

    def update(self, instance, validated_data):
        address_data = validated_data.pop("address", None)

        # An empty photo on update means "no new photo", never "delete the
        # current one": every Person-based form (employee, patient, ...)
        # shows the existing photo in the same input, and an empty value
        # (null/"" from a cleared input or a client that resends the
        # whole record) must not wipe it. Only a real upload replaces it.
        if "photo" in validated_data and not validated_data["photo"]:
            validated_data.pop("photo")

        person = super().update(instance, validated_data)

        if address_data:
            person.set_address(**address_data)

        return person

    # def to_representation(self, instance):
    #     data = super().to_representation(instance)

    #     valor = UserSerializer(instance.user, context={
    #             **self.context,
    #             "include_fields": ["profile"], # 👈 escolhe aqui
    #             "exclude_fields": ["user_permissions", "groups", "created_by", "updated_by", "created_by_id", "updated_by_id"]
    #         }).data if instance.user else None

    #     data["profile"] = valor['profile']
    #     return data


