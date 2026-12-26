# Offline regression tests for the standalone group_control plugin.

from __future__ import annotations

import importlib.util
import inspect
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load_plugin_module():
    spec = importlib.util.spec_from_file_location("group_control_main", ROOT / "main.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_manifest_and_schema() -> None:
    metadata = yaml.safe_load((ROOT / "metadata.yaml").read_text(encoding="utf-8"))
    assert metadata["name"] == "group_control"
    assert metadata["author"] == "CarefreeSongs712"
    assert metadata["version"] == "1.0.4"
    assert metadata["api_version"] == 1
    assert metadata["mohobot_version"] == ">=0.2.1"
    from packaging.specifiers import SpecifierSet
    from packaging.version import Version
    assert SpecifierSet(metadata["mohobot_version"]).contains(Version("0.2.1"))
    assert not SpecifierSet(metadata["mohobot_version"]).contains(Version("0.2.0"))
    assert not SpecifierSet(metadata["mohobot_version"]).contains(Version("0.1.0"))
    assert metadata["license"] == "MIT"
    assert metadata["repo"] == "https://github.com/CarefreeSongs712/mohobot-plugin-group_control"
    schema = json.loads((ROOT / "_conf_schema.json").read_text(encoding="utf-8"))
    assert set(schema) == {"llm_excluded_groups", "disabled_groups"}
    for key in ("llm_excluded_groups", "disabled_groups"):
        assert schema[key]["type"] == "list"
        assert schema[key]["default"] == []
        assert schema[key]["description"]
        assert schema[key]["hint"]
    assert not (ROOT / "requirements.txt").exists()


def test_plugin_policy_parsing_and_hot_config() -> None:
    module = _load_plugin_module()
    plugin = module.Plugin()
    assert plugin.group_llm_excluded(100) is False
    assert plugin.group_disabled(300) is False
    assert not inspect.iscoroutinefunction(plugin.group_llm_excluded)
    assert not inspect.iscoroutinefunction(plugin.group_disabled)

    plugin.plugin_config = {
        "llm_excluded_groups": "100, 200,bad,0,-5,200, 200.9",
        "disabled_groups": ["300", " 301 ", "oops", "-1", "100"],
    }
    for gid in (100, "200", 200):
        assert plugin.group_llm_excluded(gid) is True
    for bad in (0, -5, 300, "bad", None, True, 200.9, "200.9"):
        assert plugin.group_llm_excluded(bad) is False
    for gid in (300, "301"):
        assert plugin.group_disabled(gid) is True
    for bad in (0, -1, "oops", None, False, 200.9, 100.5):
        assert plugin.group_disabled(bad) is False
    assert plugin.group_disabled(100) is True

    # 同名配置原地更新后立即可见，无需重建插件实例。
    plugin.plugin_config.clear()
    plugin.plugin_config.update({
        "llm_excluded_groups": [500],
        "disabled_groups": "600,700",
    })
    assert plugin.group_llm_excluded(100) is False
    assert plugin.group_llm_excluded(500) is True
    assert plugin.group_disabled(300) is False
    assert plugin.group_disabled(600) is True
    assert plugin.group_disabled("700") is True

    # 空字符串、非集合值和缺失配置均安全返回 False。
    plugin.plugin_config = {}
    assert plugin.group_llm_excluded(500) is False
    assert plugin.group_disabled(600) is False
    plugin.plugin_config = {"disabled_groups": None}
    assert plugin.group_disabled(600) is False
    plugin.plugin_config = {"disabled_groups": 123}
    assert plugin.group_disabled(123) is False
