"""Offline native compatibility report; availability is not a claim about a device's state."""
from .host_inventory import load_inventory
from .native_modules import MENU, PLAYER, QUICK
from .packager import load_theme_source


def plan_native(target, host_inventory=None):
    report, _ = load_theme_source(target)
    if not report.ok:
        return {"ok": False, "errors": report.errors}
    try:
        inv = load_inventory(host_inventory)
    except (OSError, ValueError) as exc:
        return {"ok": False, "errors": [str(exc)]}
    caps, manifest, theme = set(inv["capabilities"]), report.manifest, report.theme
    req, opt = set(manifest.get("requires", [])), set(manifest.get("optional", []))
    missing = sorted(req - caps)
    modules = {}
    layouts = theme.get("layouts", {})
    errors = [f"Target lacks required capability: {x}" for x in missing]
    # Before nativeModules, the installed host recognized a mixed player donor only with
    # its own single-state HUD. A manifest-only capability check would falsely pass.
    if ("theme.module_mix_v1" in caps and PLAYER not in caps and "player" in (manifest.get("moduleExports") or [])
            and "player.hud" not in layouts):
        errors.append("Target requires a player.hud layout for an explicit player module export")
    for key, spec in theme.get("nativeModules", {}).items():
        if errors:
            status = "package-rejected"
        elif key not in caps:
            status = "unsupported-optional"
        elif key == QUICK:
            status = "requires-user-switch"
        elif ((key == MENU and "menu.surface" not in layouts) or
              (key == PLAYER and "player.hud" not in layouts and "player.controls.normal" not in layouts)):
            status = "depends-on-parent-layout" if manifest.get("extends") else "native-fallback"
        else:
            status = "supported"
        modules[key] = {"status": status}
        if key == PLAYER:
            modules[key]["declaredPlayHold"] = spec.get("playHold", "inherit")
    return {"ok": not errors, "themeId": manifest["id"], "nativeModules": modules,
            "missingRequired": missing, "missingOptional": sorted(opt-caps),
            "errors": errors,
            "note": "离线契约对照。实际是否挂载取决于页面、用户开关、无障碍状态与原生权限。"}
