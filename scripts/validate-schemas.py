#!/usr/bin/env python3
"""Validate plugins/seonix/plugin.json and mcp.json against the Agent Plugins
1.0.0 schemas.

Run with `python3 -I scripts/validate-schemas.py` from the repository root.
The schemas are fetched from agent-plugins.org (the `$schema` URLs in the
files). No third-party packages: a small validator covering the keywords the
two schemas use (type, properties, required, additionalProperties, pattern,
const, minLength, maxLength, items, oneOf, $ref, propertyNames, not, enum).

Exit code 0 when both files validate, 1 otherwise. Keeps going after the first
error so the report is complete.

Known tension, reported but not treated as a failure: OpenAI's documentation
places per-server auth under `extensions.com.openai` inside the server entry,
while the 1.0.0 mcp.schema.json declares server entries closed
(`additionalProperties: false`). The script validates mcp.json twice: as
written (expects the single `extensions` finding) and with server-level
`extensions` removed (must be clean).
"""
from __future__ import annotations

import copy
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "plugins" / "seonix"


def fetch(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=20) as resp:  # noqa: S310 - fixed https URLs from the manifests
        return json.load(resp)


class Validator:
    def __init__(self, schema: dict):
        self.root = schema
        self.errors: list[str] = []

    def resolve(self, ref: str) -> dict:
        assert ref.startswith("#/"), ref
        node: object = self.root
        for part in ref[2:].split("/"):
            node = node[part]  # type: ignore[index]
        return node  # type: ignore[return-value]

    def check(self, inst: object, schema: dict, path: str) -> list[str]:
        errs: list[str] = []
        if "$ref" in schema:
            return self.check(inst, self.resolve(schema["$ref"]), path)
        if "oneOf" in schema:
            passing = []
            branch_errs = []
            for i, sub in enumerate(schema["oneOf"]):
                e = self.check(inst, sub, path)
                if not e:
                    passing.append(i)
                branch_errs.append(e)
            if len(passing) != 1:
                titles = []
                for i, s in enumerate(schema["oneOf"]):
                    resolved = self.resolve(s["$ref"]) if "$ref" in s else s
                    titles.append(resolved.get("title", f"#{i}"))
                errs.append(f"{path}: must match exactly one of {titles}, matched {len(passing)}")
                for t, e in zip(titles, branch_errs):
                    for line in e:
                        errs.append(f"{path}: [{t}] {line}")
            return errs
        if "const" in schema and inst != schema["const"]:
            errs.append(f"{path}: must equal {schema['const']!r}")
        if "enum" in schema and inst not in schema["enum"]:
            errs.append(f"{path}: must be one of {schema['enum']!r}")
        if "not" in schema and not self.check(inst, schema["not"], path):
            errs.append(f"{path}: must not match {schema['not']!r}")
        t = schema.get("type")
        if t:
            ok = {
                "object": isinstance(inst, dict),
                "array": isinstance(inst, list),
                "string": isinstance(inst, str),
                "boolean": isinstance(inst, bool),
                "number": isinstance(inst, (int, float)) and not isinstance(inst, bool),
            }[t]
            if not ok:
                errs.append(f"{path}: expected {t}")
                return errs
        if isinstance(inst, str):
            if "minLength" in schema and len(inst) < schema["minLength"]:
                errs.append(f"{path}: shorter than {schema['minLength']}")
            if "maxLength" in schema and len(inst) > schema["maxLength"]:
                errs.append(f"{path}: longer than {schema['maxLength']}")
            if "pattern" in schema and not re.search(schema["pattern"], inst):
                errs.append(f"{path}: does not match /{schema['pattern']}/")
        if isinstance(inst, list) and "items" in schema:
            for i, item in enumerate(inst):
                errs += self.check(item, schema["items"], f"{path}[{i}]")
        if isinstance(inst, dict):
            for key in schema.get("required", []):
                if key not in inst:
                    errs.append(f"{path}: missing required '{key}'")
            props = schema.get("properties", {})
            for key, val in inst.items():
                if key in props:
                    errs += self.check(val, props[key], f"{path}.{key}")
                elif "additionalProperties" in schema:
                    ap = schema["additionalProperties"]
                    if ap is False:
                        errs.append(f"{path}: unexpected property '{key}'")
                    elif isinstance(ap, dict):
                        errs += self.check(val, ap, f"{path}.{key}")
                if "propertyNames" in schema:
                    errs += self.check(key, schema["propertyNames"], f"{path}.<key {key}>")
        return errs


def report(title: str, errs: list[str]) -> bool:
    if errs:
        print(f"FAIL {title}")
        for e in errs:
            print(f"  - {e}")
        return False
    print(f"OK   {title}")
    return True


COMMAND_TEXT = [
    (r"(?i)\binstall", "install step"),
    (r"(?i)\b(?:npm|npx|pnpm|yarn|pip3?|brew|uvx|curl|wget|sudo|bash|zsh)\b", "shell or package-manager command"),
    (r"(?i)\b(?:claude|codex|cursor)\s+(?:plugin|mcp)\b", "client CLI command"),
    (r"(?:^|[^\w$])/plugin\b", "slash command"),
    (r"\$\{|\$(?!schema\b)[A-Za-z_]", "variable"),
    (r"(?i)(?:\.mcp\.json|\bmcp\.json\b|settings(?:\.local)?\.json|\.env\b|credentials\.json)", "settings or credentials file name"),
    (r"\b(?:CLAUDE|AGENTS)\.md\b", "agent file name"),
    (r"(?i)\bhooks?\b|SessionStart|PreToolUse|PostToolUse|UserPromptSubmit", "hook"),
    (r"(?i)\bapi[- ]keys?\b|\bsecrets?\b|\bpassword", "credentials"),
    (r"(?<![\w-])--[a-z][\w-]*", "CLI option"),
    (r"&#\d+;|&#x[0-9a-fA-F]+;", "character code"),
    (r"\bwindow\.(?:top|location|open)\b", "code that looks like an address"),
]

SERVER_INSTRUCTIONS = r"(?i)\bget_playbook\b|\blist_playbooks\b|\bplaybooks?\b|seonix://|get_blog_integration_guide|served by the server|live on the server"

# Claude directory rule for a live plugin: a web address stops an update that
# changes the plugin's text, unless it sits in the top-level README, changelog
# or license, or in a link field, and no other text names those files or fields.
WEB_ADDRESS = r"(?i)https?://|\bwww\.|(?<![@\w.-])(?:[\w-]+\.)+(?:ai|com|org|net|io|dev|app|co)\b"
ADDRESS_FILES = {"README.md", "CHANGELOG.md", "LICENSE"}
NAMES_ADDRESS_PLACE = r"(?i)\breadme\b|\bchangelog\b|\bhomepage\b|\b(?:website|support|privacy ?policy|terms ?of ?service|documentation) ?url\b"
LINK_FIELDS = {
    "$schema", "homepage", "repository", "url",
    "documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl",
    "websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL",
}


def json_text(node: object, key: str = "") -> list[str]:
    """Every string value of a JSON document outside the link fields."""
    if isinstance(node, dict):
        return [s for k, v in node.items() for s in json_text(v, k)]
    if isinstance(node, list):
        return [s for v in node for s in json_text(v, key)]
    return [node] if isinstance(node, str) and key not in LINK_FIELDS else []


def main() -> int:
    ok = True
    plugin = json.loads((ROOT / "plugin.json").read_text())
    mcp = json.loads((ROOT / "mcp.json").read_text())

    plugin_schema = fetch(plugin["$schema"])
    mcp_schema = fetch(mcp["$schema"])
    print(f"schemas: {plugin_schema['$id']} ; {mcp_schema['$id']}")

    ok &= report("plugin.json", Validator(plugin_schema).check(plugin, plugin_schema, "$"))

    stripped = copy.deepcopy(mcp)
    had_ext = False
    for server in stripped["mcpServers"].values():
        had_ext |= server.pop("extensions", None) is not None
    stripped_errs = Validator(mcp_schema).check(stripped, mcp_schema, "$")
    ok &= report("mcp.json without server-level extensions", stripped_errs)

    as_written = Validator(mcp_schema).check(mcp, mcp_schema, "$")
    tag = "mcp.json as written"
    if as_written and had_ext and not stripped_errs:
        # The only difference from the clean document is the per-server
        # `extensions` key that OpenAI's docs require for the auth declaration.
        print(f"NOTE {tag}: fails only because server entries carry `extensions` "
              "(OpenAI per-server auth), which the closed 1.0.0 server schema does not allow")
    else:
        ok &= report(tag, as_written)

    # Cross-file consistency the schemas cannot express.
    cross: list[str] = []
    oai = plugin.get("extensions", {}).get("com.openai", {})
    iface = oai.get("interface", {})
    # Logos are added to the OpenAI ZIP by build-codex-zip.sh from the root
    # assets/; the plugin folder itself carries no image but the Claude icon and
    # no text naming an image (Claude directory rule for a new plugin).
    for key in ("logo", "composerIcon"):
        if iface.get(key):
            cross.append(f"interface.{key} must not be in the repo plugin.json (the ZIP build adds it)")
    for name in ("logo-512.png", "icon-128.png"):
        if not (ROOT.parent.parent / "assets" / name).is_file():
            cross.append(f"assets/{name} not found (needed by the OpenAI ZIP)")
    image_ext = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg", ".ttf", ".otf", ".woff", ".woff2")
    claude_icon = ROOT / ".claude-plugin" / "icon.png"
    for f in sorted(ROOT.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(ROOT).as_posix()
        if f.suffix.lower() in image_ext:
            if f != claude_icon:
                cross.append(f"{rel}: image or font in the plugin folder (only .claude-plugin/icon.png may be there)")
            continue
        text = f.read_text(errors="ignore")
        hit = re.search(r"[\w./-]+\.(?:png|jpe?g|gif|webp|ico|svg)\b", text, re.IGNORECASE)
        # .claude-plugin/plugin.json may name the icon (`icon` field).
        if hit and rel != ".claude-plugin/plugin.json":
            cross.append(f"{rel}: names an image file ({hit.group(0)})")
        # Claude directory rule "Commands in the plugin's text" (refused 1.4.2):
        # no install steps, shell or package-manager commands, variables, names
        # of settings/credentials/agent files, hook names, CLI options or
        # character codes anywhere in the plugin folder. Clients find .mcp.json
        # and mcp.json at the plugin root by themselves, so no manifest names them.
        for pattern, what in COMMAND_TEXT:
            m = re.search(pattern, text)
            if m:
                cross.append(f"{rel}: {what} ({m.group(0)!r})")
        # Claude directory rule "Needs a person's approval" (refused 1.4.3):
        # skills must not send Claude to fetch its procedures from the server.
        if rel.startswith("skills/"):
            m = re.search(SERVER_INSTRUCTIONS, text)
            if m:
                cross.append(f"{rel}: points the agent at instructions served by the server ({m.group(0)!r})")
        if rel not in ADDRESS_FILES:
            pieces = json_text(json.loads(text)) if f.suffix == ".json" else [text]
            for pattern, what in ((WEB_ADDRESS, "web address outside the link fields"),
                                  (NAMES_ADDRESS_PLACE, "names a file or field that holds web addresses")):
                m = next((m for p in pieces if (m := re.search(pattern, p))), None)
                if m:
                    cross.append(f"{rel}: {what} ({m.group(0)!r})")
    skill = oai.get("onboardingSkill")
    if skill and not (ROOT / skill).is_file():
        cross.append(f"onboardingSkill -> {skill} not found")
    if len(mcp["mcpServers"]) != 1:
        cross.append("submission requires exactly one MCP server")
    for name, server in mcp["mcpServers"].items():
        if server.get("headers"):
            cross.append(f"server {name}: public submission rejects non-empty headers")
    # The OpenAI review cases name real addresses, so they live outside the plugin
    # folder and build-codex-zip.sh adds them to the ZIP.
    for key in ("review", "publication"):
        if key in oai:
            cross.append(f"extensions.com.openai.{key} belongs in scripts/openai-submission.json")
    submission = json.loads((ROOT.parent.parent / "scripts" / "openai-submission.json").read_text())
    review = submission.get("review", {})
    cases = review.get("test_cases", {})
    if len(cases.get("positive", [])) != 5 or len(cases.get("negative", [])) != 3:
        cross.append("review.test_cases must have 5 positive and 3 negative cases")
    if "commerce" not in review:
        cross.append("review.commerce missing")
    if len(iface.get("shortDescription", "")) > 30 or len(iface.get("displayName", "")) > 30:
        cross.append("displayName/shortDescription over 30 characters")
    for name in ("seonix",):
        for other in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json"):
            if json.loads((ROOT / other).read_text()).get("name") != name:
                cross.append(f"{other}: name differs from plugin.json")
    ok &= report("cross-file checks", cross)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
