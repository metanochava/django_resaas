"""ColorField: any CSS color or CSS gradient, written in any CSS form.

Accepted values (case-insensitive, surrounding whitespace ignored):

- hex: #RGB, #RGBA, #RRGGBB, #RRGGBBAA
- color functions: rgb(), rgba(), hsl(), hsla(), hwb(), lab(), lch(), oklab(), oklch(), color()
- named colors: every CSS named color, plus transparent and currentcolor
- gradients: linear-gradient(), radial-gradient(), conic-gradient() and their repeating-* forms
- CSS custom properties: var(--name)

The value is checked for shape (known function or keyword, balanced parentheses,
allowed characters); the browser remains the authority on whether a given
argument list is meaningful.
"""

import re

from django.core.exceptions import ValidationError
from django.db import models

NAMED_COLORS = frozenset("""
aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown
burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan
darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid
darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet
deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro
ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki
lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow
lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray
lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine mediumblue
mediumorchid mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise
mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive olivedrab orange
orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum
powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell
sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato
turquoise violet wheat white whitesmoke yellow yellowgreen transparent currentcolor
""".split())

HEX = re.compile(r"^#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$", re.IGNORECASE)
COLOR_FUNCTION = re.compile(
    r"^(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|var)\(.+\)$", re.IGNORECASE
)
GRADIENT_FUNCTION = re.compile(
    r"^(?:repeating-)?(?:linear|radial|conic)-gradient\(.+\)$", re.IGNORECASE
)
# characters a CSS color or gradient argument list may use
ALLOWED_BODY = re.compile(r"^[0-9a-z\s.,%/#+\-*()'\"]+$", re.IGNORECASE)
MAX_LENGTH = 1024


def _balanced(value):
    depth = 0
    for char in value:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def is_valid_css_color(value):
    value = (value or "").strip()
    if not value or len(value) > MAX_LENGTH:
        return False
    lowered = value.lower()
    if lowered in NAMED_COLORS or HEX.match(value):
        return True
    if COLOR_FUNCTION.match(value) or GRADIENT_FUNCTION.match(value):
        return _balanced(value) and bool(ALLOWED_BODY.match(value))
    return False


def validate_css_color(value):
    if not is_valid_css_color(value):
        raise ValidationError(
            "Enter a CSS color (hex, rgb(), hsl(), a named color) or a CSS gradient.",
            code="invalid_color",
        )


class ColorField(models.CharField):
    """Any CSS color value or CSS gradient, stored as written (trimmed)."""

    description = "CSS color or gradient"

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_length", MAX_LENGTH)
        super().__init__(*args, **kwargs)
        self.validators.append(validate_css_color)

    def clean(self, value, model_instance):
        if isinstance(value, str):
            value = value.strip()
        return super().clean(value, model_instance)
