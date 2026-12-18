"""多文件主题源码编译器：支持极简双文件与模块化分拆目录，编译为宿主兼容的标准单文件 `theme.json`。

严格遵守 `.rebtheme` Schema v1 合并冲突规则：
同一层级内不同文件对同一语义路径重复赋值必须报错，绝不依赖文件顺序静默覆盖。
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any

from rebili_sdk.contracts import (
    FORBIDDEN_EXTENSIONS, MAX_JSON_DEPTH, MAX_SINGLE_FILE_BYTES,
    MAX_TOTAL_UNCOMPRESSED_BYTES, MAX_ZIP_ENTRIES,
)
from rebili_sdk.layouts import collect_layout_files


@dataclass
class CompileResult:
    ok: bool
    manifest: dict[str, Any] | None = None
    theme: dict[str, Any] | None = None
    asset_files: dict[str, bytes] = field(default_factory=dict)
    source_map: dict[str, str] = field(default_factory=dict)  # 语义路径 -> 来源相对文件
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _json_depth(obj: Any, depth: int = 0) -> int:
    if depth > MAX_JSON_DEPTH:
        return depth
    if isinstance(obj, dict):
        return max((_json_depth(v, depth + 1) for v in obj.values()), default=depth + 1)
    if isinstance(obj, list):
        return max((_json_depth(v, depth + 1) for v in obj), default=depth + 1)
    return depth


def _load_json_file(path: Path, rel: str, errors: list[str]) -> Any:
    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except Exception as exc:
        errors.append(f"{rel}: JSON 解析失败 ({exc})")
        return None
    if _json_depth(data) > MAX_JSON_DEPTH:
        errors.append(f"{rel}: JSON 嵌套深度超过上限 {MAX_JSON_DEPTH}")
        return None
    return data


def _merge_dict_strict(
    target: dict[str, Any],
    incoming: dict[str, Any],
    prefix: str,
    rel_file: str,
    source_map: dict[str, str],
    errors: list[str],
) -> None:
    """严格合并字典：同一叶子路径在多个文件中重复赋值则报错。"""
    for key, value in incoming.items():
        full_path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            _merge_dict_strict(target[key], value, full_path, rel_file, source_map, errors)
        elif key in target:
            prev_file = source_map.get(full_path, "<unknown>")
            errors.append(f"同层语义路径冲突 `{full_path}`：同时定义于 `{prev_file}` 与 `{rel_file}`")
        else:
            target[key] = value
            _record_source_paths(value, full_path, rel_file, source_map)


def _record_source_paths(value: Any, prefix: str, rel_file: str, source_map: dict[str, str]) -> None:
    if isinstance(value, dict):
        if not value:
            source_map[prefix] = rel_file
        for k, v in value.items():
            _record_source_paths(v, f"{prefix}.{k}", rel_file, source_map)
    else:
        source_map[prefix] = rel_file


def compile_theme_directory(source_dir: str | Path) -> CompileResult:
    """将主题源码目录编译为标准 `(manifest, theme, asset_files)` 结构。

    支持的目录组织方式：
    - 必填：`manifest.json`
    - 主题主体：`theme.json`（可选；若省略则至少须提供分拆子目录之一）
    - 可选分拆目录/文件（编译期合并进 `theme.json`，冲突报错）：
      - `colors/dark.json` -> `colors`
      - `colors/light.json` -> `light.colors`
      - `pages/<pageId>.json` -> `pages.<pageId>`
      - `components/*.json` -> `components`（对象直接合并）
      - `rules.json` / `rules/*.json` -> `rules[]`（按 id 查重）
      - `settings.json` / `settings/*.json` -> `settings[]`（按 id 查重）
      - `icons.json` -> `icons`
    - 可选静态资产目录（打包原样写入 ZIP，供宿主 `ThemeAssetManager` 解包）：
      - `assets/fonts/**`
      - `assets/backgrounds/**`
      - `assets/icons/**`
      - `preview/**`
    - 仅收集 `theme.layouts` 声明的 `layouts/**/*.json` 原文件，不合入设计令牌。
    """
    src = Path(source_dir)
    if not src.is_dir():
        return CompileResult(ok=False, errors=[f"源码目录不存在: {src}"])

    errors: list[str] = []
    warnings: list[str] = []
    source_map: dict[str, str] = {}
    asset_files: dict[str, bytes] = {}

    manifest_path = src / "manifest.json"
    if not manifest_path.is_file():
        return CompileResult(ok=False, errors=["缺少必填文件 manifest.json"])

    manifest = _load_json_file(manifest_path, "manifest.json", errors)
    if not isinstance(manifest, dict):
        if not errors:
            errors.append("manifest.json 必须是 JSON 对象")
        return CompileResult(ok=False, errors=errors, warnings=warnings)

    theme: dict[str, Any] = {}
    theme_path = src / "theme.json"
    has_any_theme_source = False

    if theme_path.is_file():
        has_any_theme_source = True
        base_theme = _load_json_file(theme_path, "theme.json", errors)
        if isinstance(base_theme, dict):
            _merge_dict_strict(theme, base_theme, "", "theme.json", source_map, errors)
        elif not errors:
            errors.append("theme.json 必须是 JSON 对象")

    # 1. colors/dark.json & colors/light.json
    colors_dir = src / "colors"
    if colors_dir.is_dir():
        for file in sorted(colors_dir.glob("*.json")):
            rel = file.relative_to(src).as_posix()
            has_any_theme_source = True
            data = _load_json_file(file, rel, errors)
            if not isinstance(data, dict):
                if data is not None:
                    errors.append(f"{rel}: 必须是 JSON 对象")
                continue
            stem = file.stem.lower()
            if stem == "dark":
                theme.setdefault("colors", {})
                if not isinstance(theme["colors"], dict):
                    errors.append(f"{rel}: theme.colors 必须是对象")
                else:
                    _merge_dict_strict(theme["colors"], data, "colors", rel, source_map, errors)
            elif stem == "light":
                theme.setdefault("light", {})
                if not isinstance(theme["light"], dict):
                    errors.append(f"{rel}: theme.light 必须是对象")
                else:
                    theme["light"].setdefault("colors", {})
                    _merge_dict_strict(
                        theme["light"]["colors"], data, "light.colors", rel, source_map, errors
                    )
            else:
                warnings.append(f"{rel}: 未识别的色板文件名（仅合并 dark.json / light.json），已忽略")

    # 2. pages/<pageId>.json
    pages_dir = src / "pages"
    if pages_dir.is_dir():
        for file in sorted(pages_dir.glob("*.json")):
            rel = file.relative_to(src).as_posix()
            has_any_theme_source = True
            data = _load_json_file(file, rel, errors)
            if not isinstance(data, dict):
                if data is not None:
                    errors.append(f"{rel}: 页面覆盖必须是 JSON 对象")
                continue
            page_id = file.stem
            theme.setdefault("pages", {})
            if not isinstance(theme["pages"], dict):
                errors.append(f"{rel}: theme.pages 必须是对象")
                continue
            if page_id in theme["pages"]:
                prev = source_map.get(f"pages.{page_id}", "theme.json")
                errors.append(f"同层语义路径冲突 `pages.{page_id}`：同时定义于 `{prev}` 与 `{rel}`")
            else:
                theme["pages"][page_id] = data
                _record_source_paths(data, f"pages.{page_id}", rel, source_map)

    # 3. components/*.json
    comp_dir = src / "components"
    if comp_dir.is_dir():
        for file in sorted(comp_dir.glob("*.json")):
            rel = file.relative_to(src).as_posix()
            has_any_theme_source = True
            data = _load_json_file(file, rel, errors)
            if not isinstance(data, dict):
                if data is not None:
                    errors.append(f"{rel}: 组件定义必须是 JSON 对象")
                continue
            theme.setdefault("components", {})
            if not isinstance(theme["components"], dict):
                errors.append(f"{rel}: theme.components 必须是对象")
            else:
                _merge_dict_strict(theme["components"], data, "components", rel, source_map, errors)

    # 4. rules.json & rules/*.json
    rule_files: list[Path] = []
    if (src / "rules.json").is_file():
        rule_files.append(src / "rules.json")
    if (src / "rules").is_dir():
        rule_files.extend(sorted((src / "rules").glob("*.json")))
    if rule_files:
        existing_rules = theme.get("rules")
        if existing_rules is None:
            existing_rules = []
            theme["rules"] = existing_rules
        if not isinstance(existing_rules, list):
            errors.append("theme.rules 必须是 JSON 数组")
        else:
            seen_rule_ids: dict[str, str] = {}
            for idx, r in enumerate(existing_rules):
                if isinstance(r, dict) and isinstance(r.get("id"), str):
                    seen_rule_ids[r["id"]] = "theme.json"
            for rf in rule_files:
                rel = rf.relative_to(src).as_posix()
                has_any_theme_source = True
                data = _load_json_file(rf, rel, errors)
                items = data if isinstance(data, list) else ([data] if isinstance(data, dict) else None)
                if items is None:
                    if data is not None:
                        errors.append(f"{rel}: 屏幕规则必须是 JSON 对象或数组")
                    continue
                for item in items:
                    if not isinstance(item, dict):
                        errors.append(f"{rel}: 规则项必须是对象")
                        continue
                    rid = item.get("id")
                    if isinstance(rid, str) and rid in seen_rule_ids:
                        errors.append(
                            f"屏幕规则 id 冲突 `{rid}`：同时定义于 `{seen_rule_ids[rid]}` 与 `{rel}`"
                        )
                        continue
                    if isinstance(rid, str):
                        seen_rule_ids[rid] = rel
                    existing_rules.append(item)

    # 5. settings.json & settings/*.json
    setting_files: list[Path] = []
    if (src / "settings.json").is_file():
        setting_files.append(src / "settings.json")
    if (src / "settings").is_dir():
        setting_files.extend(sorted((src / "settings").glob("*.json")))
    if setting_files:
        existing_settings = theme.get("settings")
        if existing_settings is None:
            existing_settings = []
            theme["settings"] = existing_settings
        if not isinstance(existing_settings, list):
            errors.append("theme.settings 必须是 JSON 数组")
        else:
            seen_setting_ids: dict[str, str] = {}
            for s in existing_settings:
                if isinstance(s, dict) and isinstance(s.get("id"), str):
                    seen_setting_ids[s["id"]] = "theme.json"
            for sf in setting_files:
                rel = sf.relative_to(src).as_posix()
                has_any_theme_source = True
                data = _load_json_file(sf, rel, errors)
                items = data if isinstance(data, list) else ([data] if isinstance(data, dict) else None)
                if items is None:
                    if data is not None:
                        errors.append(f"{rel}: 设置定义必须是 JSON 对象或数组")
                    continue
                for item in items:
                    if not isinstance(item, dict):
                        errors.append(f"{rel}: 设置项必须是对象")
                        continue
                    sid = item.get("id")
                    if isinstance(sid, str) and sid in seen_setting_ids:
                        errors.append(
                            f"设置项 id 冲突 `{sid}`：同时定义于 `{seen_setting_ids[sid]}` 与 `{rel}`"
                        )
                        continue
                    if isinstance(sid, str):
                        seen_setting_ids[sid] = rel
                    existing_settings.append(item)

    # 6. icons.json
    icons_file = src / "icons.json"
    if icons_file.is_file():
        has_any_theme_source = True
        data = _load_json_file(icons_file, "icons.json", errors)
        if isinstance(data, dict):
            theme.setdefault("icons", {})
            if not isinstance(theme["icons"], dict):
                errors.append("icons.json: theme.icons 必须是对象")
            else:
                _merge_dict_strict(theme["icons"], data, "icons", "icons.json", source_map, errors)
        elif data is not None:
            errors.append("icons.json: 必须是 JSON 对象")

    if not has_any_theme_source:
        errors.append("缺少必填文件 theme.json（或等效分拆目录 colors/、pages/、components/）")

    asset_files.update(collect_layout_files(src, theme.get("layouts", {}), errors))
    total_bytes = sum(map(len, asset_files.values()))

    # 7. 收集静态资产文件（忽略开发辅助文件如 AGENTS.md / README.md / .vscode/）
    allowed_asset_roots = ("assets/fonts/", "assets/backgrounds/", "assets/icons/", "preview/")
    ignored_top_names = {"AGENTS.md", "README.md", ".gitignore", ".vscode", ".git", ".agents"}
    for file in sorted(src.rglob("*")):
        if not file.is_file():
            continue
        rel = file.relative_to(src).as_posix()
        top = rel.split("/", 1)[0]
        if top in ignored_top_names or rel.startswith("."):
            continue
        ext = file.suffix.lower()
        if ext in FORBIDDEN_EXTENSIONS:
            errors.append(f"源码目录包含禁止打包的可执行/脚本文件: {rel}")
            continue
        if rel.startswith("layouts/"):
            if rel not in asset_files:
                warnings.append(f"{rel}: 不在打包布局清单中，已跳过（由 theme.layouts 显式引用）")
            continue
        if not rel.startswith(allowed_asset_roots):
            if not rel.startswith("assets/"):
                continue
            warnings.append(
                f"资产文件 `{rel}` 不在白名单目录（assets/fonts|backgrounds|icons）内，宿主解包时会跳过"
            )
        if file.is_symlink() or not file.resolve().is_relative_to(src.resolve()):
            errors.append(f"{rel}: 拒绝打包链接资源")
            continue
        if len(asset_files) + 3 > MAX_ZIP_ENTRIES:
            errors.append("文件数量超过 ZIP 条目上限")
            break
        try:
            with file.open("rb") as stream:
                data = stream.read(MAX_SINGLE_FILE_BYTES + 1)
        except OSError as exc:
            errors.append(f"{rel}: 无法读取资源 ({exc})")
            continue
        if len(data) > MAX_SINGLE_FILE_BYTES:
            errors.append(f"{rel}: 单文件体积超过上限")
            continue
        total_bytes += len(data)
        if total_bytes > MAX_TOTAL_UNCOMPRESSED_BYTES:
            errors.append("资源总体积超过 ZIP 解包上限")
            break
        asset_files[rel] = data

    return CompileResult(
        ok=(len(errors) == 0),
        manifest=manifest,
        theme=theme,
        asset_files=asset_files,
        source_map=source_map,
        errors=errors,
        warnings=warnings,
    )
