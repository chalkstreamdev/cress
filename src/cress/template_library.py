"""Shared Django template ``Library`` for cress plugins.

``build_engine`` registers this module as a ``builtins`` for every Engine
it constructs, so plugin-registered filters and globals (``simple_tag``) are
available in every template without an explicit ``{% load %}`` tag. cress's
own ``smart_typography`` filter lives here too.

A single :class:`~django.template.Library` instance lives on this module.
``install_plugin_registrations`` clears any previous registrations and
re-applies the current :class:`~cress.plugins.PluginRegistry`. Because a
fresh Engine is built each ``build()``, plugin filter/global hot-reload
is automatic — stale registrations die with the old Engine instance.
"""

from typing import Any

from django.template import Library
from django.utils.safestring import SafeData

from cress.plugins import PluginRegistry
from cress.typography import smarten

register: Library = Library()


def _smart_typography_filter(value: Any) -> Any:
    """Return plain text ``value`` with curly quotes, dashes and ellipses.

    Text already marked safe is HTML, where a quote may sit inside a tag, so
    the filter returns it unchanged.
    """
    if isinstance(value, SafeData):
        return value
    return smarten(str(value))


def _unchanged(value: Any) -> Any:
    """Return ``value`` as it is: the ``smart_typography`` filter while the feature is off."""
    return value


def install_plugin_registrations(
    registry: PluginRegistry, *, smart_typography: bool = False
) -> None:
    """Reset the shared Library and apply cress's own filter, then ``registry``'s filters + globals.

    cress's own filter is ``smart_typography``. It changes text only when the
    ``features.smart_typography`` flag is on, so a template can use it on any
    site. A plugin filter with the same name replaces it.
    """
    register.filters.clear()
    register.tags.clear()
    register.filter(
        "smart_typography", _smart_typography_filter if smart_typography else _unchanged
    )
    for name, fn in registry.template_filters.items():
        register.filter(name, fn)
    for name, fn in registry.template_globals.items():
        register.simple_tag(fn, name=name)
