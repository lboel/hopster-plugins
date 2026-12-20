"""Validate the portable package and the documented OpenAI submission extension.

Run: uv run --no-project --with jsonschema==4.25.1 plugins/hopster/validate.py
No credentials, account access, submission, or file writes are performed.
"""

import argparse
import copy
import hashlib
import json
import math
import re
import struct
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parent
SCHEMA_BASE = "https://agent-plugins.org/schemas/1.0.0/"
AUTH_SCHEMA = {
    "type": "object",
    "required": ["com.openai"],
    "additionalProperties": False,
    "properties": {
        "com.openai": {
            "type": "object",
            "required": ["auth"],
            "additionalProperties": False,
            "properties": {
                "auth": {
                    "type": "object",
                    "required": ["type", "authorizationUrl", "tokenUrl", "client", "baseScopes", "defaultScopes"],
                    "additionalProperties": False,
                    "properties": {
                        # "mixed": public search tools carry noauth, so ChatGPT must not
                        # require account linking at install time (plugins/build/plugins
                        # "Configure MCP authentication"). mixed and oauth both need the
                        # two endpoint URLs even though the server publishes metadata.
                        "type": {"const": "mixed"},
                        "authorizationUrl": {"const": "https://hopster.app/mcp/authorize"},
                        "tokenUrl": {"const": "https://hopster.app/api/mcp/oauth/token"},
                        "client": {
                            "type": "object",
                            "required": ["mode"],
                            "additionalProperties": False,
                            "properties": {"mode": {"const": "cimd"}},
                        },
                        "baseScopes": {"const": ["hopster:read"]},
                        "defaultScopes": {"const": ["hopster:read", "hopster:write", "offline_access"]},
                    },
                }
            },
        }
    },
}
CATEGORIES = {
    "Productivity",
    "Creativity",
    "Developer Tools",
    "Business & Operations",
    "Data & Analytics",
    "Communication",
    "Education & Research",
    "Security",
    "Finance",
    "Healthcare",
    "Travel",
    "Entertainment",
    "Other",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load_schema(name, directory):
    if directory:
        return json.loads((directory / (name + ".schema.json")).read_text())
    with urlopen(SCHEMA_BASE + name + ".schema.json", timeout=30) as response:  # noqa: S310 -- fixed HTTPS schema host
        return json.load(response)


def text(value, limit, field, *, multiline=False):
    check(isinstance(value, str) and bool(value.strip()) and len(value) <= limit, f"Invalid {field}")
    check(multiline or ("\n" not in value and "\r" not in value), f"{field} must fit one line")


# What the ChatGPT ZIP may contain (scripts/package-hopster-plugin.sh builds it from this list).
PACKAGE_FILES_FOR_CHATGPT = {"plugin.json", "mcp.json", "skills", "assets", "README.md", "LICENSE"}
FORBIDDEN_TEXT = ("apps/mcp", "HOPSTER_MCP_TOKEN", "x-admin-secret", "Bearer ")


def check_claude_package(manifest, server):
    """Claude manifest, .mcp.json, skills and package hygiene shared by both stores."""
    claude_manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    check(claude_manifest["name"] == "hopster-events", "Claude plugin name must be hopster-events (kebab-case)")
    check(claude_manifest["version"] == manifest["version"], "Claude and ChatGPT manifests must share a version")
    claude_mcp = json.loads((ROOT / ".mcp.json").read_text())
    check(set(claude_mcp["mcpServers"]) == {"hopster"}, "Claude .mcp.json must declare only hopster")
    claude_server = claude_mcp["mcpServers"]["hopster"]
    check(claude_server == {"type": "http", "url": server["url"]}, "Claude .mcp.json must use the same URL, no headers")
    skills = sorted(path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md"))
    check(skills, "At least one skill is expected")
    for name in skills:
        body = (ROOT / "skills" / name / "SKILL.md").read_text()
        check(
            body.startswith("---\n") and f"\nname: {name}\n" in body.split("---")[1] + "\n",
            f"Skill {name} needs frontmatter",
        )
        check("\ndescription: " in body.split("---")[1], f"Skill {name} needs a description")
    check(len((ROOT / "README.md").read_text().split()) >= 40, "README needs at least 40 words")
    check((ROOT / "LICENSE").is_file(), "LICENSE is missing")
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        check(not path.is_symlink(), f"Symlinks are not allowed: {relative}")
        check(
            path.name not in {".DS_Store", "hooks", "bin", ".app.json", ".env"},
            f"Not allowed in the package: {relative}",
        )
        if path.is_file() and path.suffix in {".json", ".md"}:
            content = path.read_text()
            for needle in FORBIDDEN_TEXT:
                check(needle not in content, f"{relative} must not mention {needle}")
    return {"name": claude_manifest["name"], "version": claude_manifest["version"], "skills": skills}


COUNTRY = re.compile(r"[A-Z]{2}")
LOCALE = re.compile(r"[a-z]{2}-[A-Z]{2}")


def check_publication(publication):
    """Base listing fields stay English; other languages go to publication.translations."""
    countries = publication.get("countries")
    check(isinstance(countries, list) and countries, "publication.countries must list target countries")
    check(all(isinstance(c, str) and COUNTRY.fullmatch(c) for c in countries), "Countries must be ISO 3166-1 alpha-2")
    check(len(set(countries)) == len(countries), "Duplicate country")
    translations = publication.get("translations", {})
    check("de-DE" in translations, "The German listing belongs in publication.translations['de-DE']")
    for locale, entry in translations.items():
        check(LOCALE.fullmatch(locale) is not None and locale != "en-US", f"Invalid translation locale {locale}")
        check(isinstance(entry, dict), f"{locale} translation must be an object")
        text(entry.get("subtitle"), 30, f"{locale} subtitle")
        text(entry.get("description"), 4000, f"{locale} description", multiline=True)
    text(publication.get("release_notes"), 4000, "release_notes", multiline=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema-dir", type=Path, help="Optional directory with the two canonical schemas")
    parser.add_argument("--require-review-media", action="store_true", help="Also require a real demo recording URL")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "plugin.json").read_text())
    mcp = json.loads((ROOT / "mcp.json").read_text())
    Draft202012Validator(load_schema("plugin", args.schema_dir), format_checker=FormatChecker()).validate(manifest)

    # OpenAI documents this auth extension, but the referenced portable 1.0.0
    # MCP schema currently disallows all extra server properties. Extend exactly
    # that documented slot; keep all remaining portable constraints intact.
    schema = copy.deepcopy(load_schema("mcp", args.schema_dir))
    canonical_supports_extensions = "extensions" in schema["$defs"]["streamableHttpServer"]["properties"]
    schema["$defs"]["streamableHttpServer"]["properties"]["extensions"] = AUTH_SCHEMA
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(mcp)
    check(manifest["name"] == "hopster-events", "Unexpected package identity")
    check(re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"]) is not None, "version must be MAJOR.MINOR.PATCH")
    check(set(mcp["mcpServers"]) == {"hopster"}, "Exactly one remote MCP server is expected")
    server = mcp["mcpServers"]["hopster"]
    check(server["url"] == "https://hopster.app/api/mcp", "Unexpected production endpoint")
    check(not server.get("headers"), "Public packages cannot carry secret headers")

    extension = manifest["extensions"]["com.openai"]
    interface = extension["interface"]
    for key, limit in [("displayName", 30), ("shortDescription", 30), ("developerName", 80)]:
        text(interface[key], limit, key)
    text(interface["longDescription"], 4000, "longDescription", multiline=True)
    check(interface["category"] in CATEGORIES, "Unsupported listing category")
    check(len(interface["capabilities"]) <= 20, "Too many capabilities")
    for value in interface["capabilities"]:
        text(value, 120, "capability")
    check(len(interface["defaultPrompt"]) <= 3, "Too many starter prompts")
    for value in interface["defaultPrompt"]:
        text(value, 128, "starter prompt")
        check("@" not in value, "Starter prompts must omit app mentions")
    for key in ["websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"]:
        text(interface[key], 1024, key)
        url = urlsplit(interface[key])
        check(url.scheme == "https" and url.netloc == "hopster.app" and not url.username, f"Invalid {key}")

    for key in ["logo", "composerIcon"]:
        value = interface[key]
        check(value.startswith("./"), f"{key} must be relative to the plugin root")
        asset = (ROOT / value).resolve()
        check(asset.is_relative_to(ROOT) and asset.is_file(), f"Missing or escaping {key}")
        image = asset.read_bytes()
        check(len(image) <= 5 * 1024 * 1024 and image[:8] == b"\x89PNG\r\n\x1a\n", "Invalid PNG icon")
        width, height = struct.unpack(">II", image[16:24])
        check(width == height and 48 <= width <= 4096, "Invalid icon dimensions")
    source_icon = ROOT.parents[1] / "apps/web/public/icon-512.png"
    check(
        hashlib.sha256((ROOT / interface["logo"]).read_bytes()).digest()
        == hashlib.sha256(source_icon.read_bytes()).digest(),
        "Icon must remain an unedited copy",
    )
    rgb = [int(interface["brandColor"][offset : offset + 2], 16) / 255 for offset in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else math.pow((value + 0.055) / 1.055, 2.4) for value in rgb]
    contrast = 1.05 / (sum(a * b for a, b in zip(linear, [0.2126, 0.7152, 0.0722], strict=True)) + 0.05)
    check(contrast >= 2, "Brand color needs at least 2:1 contrast against white")

    # OpenAI submission docs: "Initial MCP app review requires exactly five positive
    # and three negative cases."
    cases = extension["review"]["test_cases"]
    check(
        len(cases["positive"]) == 5 and len(cases["negative"]) == 3,
        "Initial review requires exactly five positive and three negative cases",
    )
    check_publication(extension["publication"])
    for case in [*cases["positive"], *cases["negative"]]:
        text(case["description"], 4000, "case description", multiline=True)
        check(bool(case["prompt"].strip()) and bool(case["expected_behavior"].strip()), "Incomplete review case")
    for case in cases["positive"]:
        check(bool(case["tools_triggered"].strip()), "Positive cases need expected tools")
    forbidden = {
        "clientSecret",
        "client_secret",
        "access_token",
        "refresh_token",
        "password",
        "test_credentials",
        "reviewer_instructions",
    }

    def no_secrets(value):
        if isinstance(value, dict):
            check(not forbidden.intersection(value), "Private credentials do not belong in the package")
            for child in value.values():
                no_secrets(child)
        elif isinstance(value, list):
            for child in value:
                no_secrets(child)

    no_secrets(manifest)
    no_secrets(mcp)
    claude = check_claude_package(manifest, server)
    recording = extension["review"].get("demo_recording_url")
    if args.require_review_media:
        check(recording and urlsplit(recording).scheme == "https", "A real accessible review video URL is required")
    print(
        json.dumps(
            {
                "portable_plugin_schema": "valid",
                "portable_mcp_core_plus_documented_openai_auth": "valid",
                "canonical_mcp_schema_alone_supports_auth_extension": canonical_supports_extensions,
                "icon": f"{width}x{height}, unedited source copy",
                "brand_contrast_against_white": round(contrast, 2),
                "review_cases": {"positive": len(cases["positive"]), "negative": len(cases["negative"])},
                "claude_plugin": claude,
                "zip_contents": sorted(PACKAGE_FILES_FOR_CHATGPT),
                "review_video_provided": bool(recording),
                "portal_checks_still_required": True,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    try:
        main()
    except ValidationError as error:
        path = ".".join(str(part) for part in error.absolute_path)
        print(f"Schema validation failed at {path or '<root>'}: {error.validator}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1) from None
