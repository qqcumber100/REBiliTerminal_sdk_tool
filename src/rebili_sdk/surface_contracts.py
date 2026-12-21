"""Host feature validations in addition to the SDK's asset/token/contrast checks.

The public inventory describes what can exist; it cannot validate option shapes.
These bounded validators are shared with the corresponding host packaging tools.
"""
from .corner_shortcuts import validate_corner_shortcuts
from .dashboard import validate_dashboard
from .dialog_presentation import validate_dialog_presentation
from .hardware_input import validate_hardware_input
from .in_app_notice import validate_notice
from .message_composer import validate_message_composer
from .module_mix import validate_module_exports
from .native_modules import validate_modules
from .scroll_overlay import validate_scroll_overlay
from .settings_form import validate_settings_form
from .watch_comfort import check_watch_comfort


def validate_surface_contracts(manifest, theme):
    req, opt = manifest.get("requires", []), manifest.get("optional", [])
    errors = validate_modules(manifest, theme)
    if errors:
        return errors
    if "theme.partial_v1" in opt or ("theme.partial_v1" in req and not manifest.get("extends")):
        errors.append("theme.partial_v1 must be required and have a parent")
    errors.extend(validate_module_exports(manifest, theme))
    errors.extend(validate_corner_shortcuts(theme, manifest))
    errors.extend(validate_dashboard(manifest, theme))
    errors.extend(validate_dialog_presentation(manifest, theme))
    errors.extend(validate_notice(manifest, theme))
    errors.extend(validate_message_composer(theme, req))
    errors.extend(validate_scroll_overlay(theme, req))
    errors.extend(validate_settings_form(theme.get("settings"), req))
    errors.extend(check_watch_comfort(manifest, theme))
    validate_hardware_input(manifest, theme, errors)
    return errors
