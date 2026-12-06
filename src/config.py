import json
import os
import urllib.error
import urllib.request
from typing import Final, Optional, Tuple

# =======================================
#  Build and Path Configuration
# =======================================
# Directory where source font files are downloaded.
DOWNLOAD_PATH: Final[str] = "assets"

# Directory where final font files are saved.
BUILT_FONTS_PATH: Final[str] = "built_fonts"

# If True, use the system's `wget` command for downloading.
# If False, use the `wget` Python library.
USE_SYSTEM_WGET: Final[bool] = True


# =======================================
#  Korean Monospace Font (D2Coding) Configuration
# =======================================
# Zip layout: D2Coding/ (standard), D2CodingLigature/, D2CodingAll/, OFL.txt.
# JBD2 merges Hangul glyphs from the standard Regular TTF only.
KOREAN_FONT_REPO: Final[str] = "naver/d2-coding-font"
KOREAN_FONT_VERSION_ENV: Final[str] = "D2CODING_VERSION"
KOREAN_FONT_ZIP_NAME: Final[str] = "D2_Coding.zip"
KOREAN_FONT_WIDTH: Final[int] = 1000
KOREAN_FONT_DIR: Final[str] = os.path.join(DOWNLOAD_PATH, "D2Coding")


def resolve_korean_font_release(version: Optional[str] = None) -> Tuple[str, str]:
    """Resolve the D2Coding release tag and zip asset URL from GitHub Releases."""
    tag = (version if version is not None else os.environ.get(KOREAN_FONT_VERSION_ENV, "")).strip()
    if tag:
        api_url = f"https://api.github.com/repos/{KOREAN_FONT_REPO}/releases/tags/{tag}"
    else:
        api_url = f"https://api.github.com/repos/{KOREAN_FONT_REPO}/releases/latest"

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "JBD2-font-builder",
    }
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(api_url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"GitHub API request failed for {api_url}: HTTP {exc.code} {exc.reason}"
        ) from exc
    except (urllib.error.URLError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Failed to resolve D2Coding release from {api_url}: {exc}") from exc

    assets = payload.get("assets") or []
    zip_assets = [
        asset
        for asset in assets
        if isinstance(asset, dict)
        and isinstance(asset.get("name"), str)
        and isinstance(asset.get("browser_download_url"), str)
        and asset["name"].lower().endswith(".zip")
    ]
    preferred = [a for a in zip_assets if a["name"].lower().startswith("d2coding")]
    selected = (preferred or zip_assets)
    if not selected:
        raise RuntimeError(f"No .zip asset found in {KOREAN_FONT_REPO} release ({api_url}).")

    resolved_tag = str(payload.get("tag_name") or tag or "unknown")
    return resolved_tag, selected[0]["browser_download_url"]


def get_korean_font_path(font_dir: str = KOREAN_FONT_DIR) -> str:
    """Locate the extracted standard Regular D2Coding TTF file."""
    if not os.path.isdir(font_dir):
        raise FileNotFoundError(f"D2Coding directory not found: {font_dir}")

    candidates = [
        name
        for name in sorted(os.listdir(font_dir))
        if name.lower().endswith(".ttf")
        and "bold" not in name.lower()
        and "ligature" not in name.lower()
    ]
    if not candidates:
        raise FileNotFoundError(f"No standard Regular D2Coding TTF found in {font_dir}")
    if len(candidates) > 1:
        raise RuntimeError(f"Multiple candidate Regular D2Coding TTFs found in {font_dir}: {candidates}")
    return os.path.join(font_dir, candidates[0])


# =======================================
#  English Monospace Font (JetBrains Mono) Configuration
# =======================================
ENGLISH_FONT_VERSION: Final[str] = "2.304"
ENGLISH_FONT_URL: Final[str] = (
    f"https://github.com/JetBrains/JetBrainsMono/releases/download/v{ENGLISH_FONT_VERSION}/"
    f"JetBrainsMono-{ENGLISH_FONT_VERSION}.zip"
)
ENGLISH_FONT_ZIP_NAME: Final[str] = "JetBrains_Mono.zip"
ENGLISH_FONT_WIDTH: Final[int] = 1200

# Path to the directory containing the extracted JetBrains Mono TTF files.
ENGLISH_FONT_PATH: Final[str] = os.path.join(DOWNLOAD_PATH, "fonts", "ttf")


# =======================================
#  English Nerd Font Configuration
# =======================================
# URL for JetBrains Mono Nerd Font from ryanoasis/nerd-fonts repository.
ENGLISH_FONT_NF_URL: Final[str] = (
    "https://github.com/ryanoasis/nerd-fonts/releases/download/v3.4.0/JetBrainsMono.zip"
)
ENGLISH_FONT_NF_ZIP_NAME: Final[str] = "JetBrains_Mono_NF.zip"
ENGLISH_FONT_NF_WIDTH: Final[int] = 1200

# Path to the directory containing the extracted JetBrains Mono Nerd Font TTF files.
ENGLISH_FONT_NF_PATH: Final[str] = DOWNLOAD_PATH
