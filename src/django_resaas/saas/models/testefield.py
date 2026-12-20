import uuid

from django_resaas.db import models


def _testefield_upload(instance, filename):
    return f"testefield/{instance.pk or 'new'}/{filename}"


class Testefield(models.TimeModel):
    """Test model with one field of every input type: the schema generator and the
    automatic forms are checked against it. Not used by any business flow."""

    # text
    char_field = models.CharField(max_length=100, null=True, blank=True)
    text_field = models.TextField(null=True, blank=True)
    email_field = models.EmailField(null=True, blank=True)
    url_field = models.URLField(null=True, blank=True)
    slug_field = models.SlugField(null=True, blank=True)
    uuid_field = models.UUIDField(default=uuid.uuid4, editable=False)
    ip_address_field = models.GenericIPAddressField(null=True, blank=True)
    file_path_field = models.FilePathField(path="/usr/share/doc", null=True, blank=True)
    choice_field = models.CharField(
        max_length=20, null=True, blank=True,
        choices=[("low", "Low"), ("medium", "Medium"), ("high", "High")],
    )

    # numbers
    integer_field = models.IntegerField(null=True, blank=True)
    big_integer_field = models.BigIntegerField(null=True, blank=True)
    small_integer_field = models.SmallIntegerField(null=True, blank=True)
    positive_integer_field = models.PositiveIntegerField(null=True, blank=True)
    positive_small_integer_field = models.PositiveSmallIntegerField(null=True, blank=True)
    positive_big_integer_field = models.PositiveBigIntegerField(null=True, blank=True)
    float_field = models.FloatField(null=True, blank=True)
    decimal_field = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # boolean, dates and times
    boolean_field = models.BooleanField(default=False)
    date_field = models.DateField(null=True, blank=True)
    time_field = models.TimeField(null=True, blank=True)
    datetime_field = models.DateTimeField(null=True, blank=True)
    duration_field = models.DurationField(null=True, blank=True)

    # structured and binary
    json_field = models.JSONField(null=True, blank=True)
    binary_field = models.BinaryField(null=True, blank=True)

    # files
    file_field = models.FileField(upload_to=_testefield_upload, null=True, blank=True)
    image_field = models.ImageField(upload_to=_testefield_upload, null=True, blank=True)

    # specialised (django_resaas.fields / money)
    color_field = models.ColorField(max_length=120, null=True, blank=True)
    percentage_field = models.PercentageField(null=True, blank=True)
    phone_field = models.PhoneNumberField(max_length=30, null=True, blank=True)
    money_field = models.MoneyField(max_digits=12, decimal_places=2, default_currency="MZN", default=0)

    # relations
    fk_field = models.ForeignKey(
        "useraccess.Person", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="testefield_fk",
    )
    o2o_field = models.OneToOneField(
        "useraccess.Person", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="testefield_o2o",
    )
    m2m_field = models.ManyToManyField("useraccess.Person", blank=True, related_name="testefield_m2m")

    def __str__(self):
        return f"Testefield {self.pk}"

    class RESAAS:
        label_field = "char_field"
        crud = True
