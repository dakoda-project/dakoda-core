"""Fast drop-in replacement for xsdata's enum converter.

xsdata's ``EnumConverter`` matches a value by looping over all enum members and
attempting a full type conversion against each of them. Some metadata enums are
very large (``LanguageCode`` has several thousand members), and when the value
does not match, e.g. a list such as ``['notAvailable']`` in a field typed as
``Union[LanguageCode, NaString]``, every member is tried before the parser moves
on to the next type. This dominated metadata loading time.

``FastEnumConverter`` produces exactly the same results as the original for
enums whose member values are all strings (which covers all metadata enums),
using a per-enum dictionary lookup instead of a linear scan. Other enums are
delegated to the original implementation.
"""

from __future__ import annotations

import warnings
from enum import Enum, EnumMeta
from typing import Any, Dict, Optional

from xsdata.exceptions import ConverterError
from xsdata.formats.converter import EnumConverter, converter
from xsdata.utils import collections


class FastEnumConverter(EnumConverter):
    """``EnumConverter`` with dictionary lookup for string-valued enums."""

    def __init__(self):
        # Maps an enum class to {member value: (definition index, member)},
        # or to None if the enum has non-string values (use the slow path).
        self._lookup: Dict[EnumMeta, Optional[Dict[str, tuple]]] = {}

    def _get_lookup(self, data_type: EnumMeta) -> Optional[Dict[str, tuple]]:
        try:
            return self._lookup[data_type]
        except KeyError:
            pass

        members = list(data_type)
        if all(isinstance(m.value, str) for m in members):
            lookup: Optional[Dict[str, tuple]] = {}
            for index, member in enumerate(members):
                # The original returns the first matching member in definition order.
                lookup.setdefault(member.value, (index, member))
        else:
            lookup = None

        self._lookup[data_type] = lookup
        return lookup

    def deserialize(
        self, value: Any, data_type: Optional[EnumMeta] = None, **kwargs: Any
    ) -> Enum:
        if data_type is None or not isinstance(data_type, EnumMeta):
            raise ConverterError(f"'{data_type}' is not an enum")

        lookup = self._get_lookup(data_type)
        if lookup is None:
            return super().deserialize(value, data_type=data_type, **kwargs)

        # Mirrors EnumConverter.deserialize/match for string member values.
        if isinstance(value, str):
            stripped = value.strip()
            candidates = [
                lookup.get(stripped),
                lookup.get(" ".join(stripped.split())),
            ]
        else:
            length = len(value) if collections.is_array(value) else 1
            if length != 1:
                raise ConverterError()

            # The original compares converter.deserialize(value, [str]) with each
            # member value. Note that for a one-element list the list itself is
            # converted, not its element.
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                key = converter.deserialize(value, [str], **kwargs)
            candidates = [lookup.get(key)]

        found = [c for c in candidates if c is not None]
        if not found:
            raise ConverterError()

        return min(found, key=lambda c: c[0])[1]


def register_fast_enum_converter() -> None:
    """Replace xsdata's global enum converter with ``FastEnumConverter``."""
    converter.register_converter(Enum, FastEnumConverter())
