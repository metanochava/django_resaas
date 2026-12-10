"""Strong password rule for every password the platform accepts.

Plugged into AUTH_PASSWORD_VALIDATORS (the project's settings) and called
explicitly where a password is set without Django's validators. The rule is
the same one the frontend shows (quasar_resaas utils/passwordStrength.js):
at least 8 characters with an upper case letter, a lower case letter, a
digit and a symbol; no common word; no single repeated character.
"""
import re

from django.core.exceptions import ValidationError

from django_resaas.saas.core.utils.translate import Translate

COMMON_WORDS = ("password", "passw0rd", "12345678", "123456789", "qwerty", "abc123", "admin", "letmein", "iloveyou")


class StrongPasswordValidator:
    min_length = 8

    def validate(self, password, user=None):
        value = str(password or "")
        problems = []
        if len(value) < self.min_length:
            problems.append(Translate.tdc(None, "At least 8 characters"))
        if not re.search(r"[A-Z]", value):
            problems.append(Translate.tdc(None, "One upper case letter"))
        if not re.search(r"[a-z]", value):
            problems.append(Translate.tdc(None, "One lower case letter"))
        if not re.search(r"\d", value):
            problems.append(Translate.tdc(None, "One digit"))
        if not re.search(r"[^A-Za-z0-9]", value):
            problems.append(Translate.tdc(None, "One symbol"))
        if any(word in value.lower() for word in COMMON_WORDS):
            problems.append(Translate.tdc(None, "Not a common word"))
        if re.fullmatch(r"(.)\1+", value):
            problems.append(Translate.tdc(None, "Not a single repeated character"))
        if problems:
            raise ValidationError(
                Translate.tdc(None, "The password is not strong enough. It needs: ") + "; ".join(problems) + ".",
                code="password_not_strong",
            )

    def get_help_text(self):
        return Translate.tdc(None, "At least 8 characters, with upper and lower case letters, a digit and a symbol.")
