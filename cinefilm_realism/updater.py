"""Built-in Zero-Reinstall Auto-Updater for CineFilm Realism Compositor."""

import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
import zipfile
import bpy

ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(ADDON_DIR, "blender_manifest.toml")
DEFAULT_GITHUB_REPO = "khallure/CineFilms-Blender-Add-ons"
DEFAULT_BRANCH = "main"

UPDATE_STATE = {
    "checked": False,
    "update_available": False,
    "installed_version": "",
    "remote_version": "",
    "source": "",
    "status": "Belum dicek.",
    "error": "",
}


def parse_version_tuple(v_str):
    parts = re.findall(r"\d+", str(v_str))
    return tuple(int(p) for p in parts[:3]) if parts else (0, 0, 0)


def read_manifest_version(toml_text):
    m = re.search(r'^\s*version\s*=\s*"([^"]+)"', toml_text, flags=re.MULTILINE)
    return m.group(1).strip() if m else "0.0.0"


def get_installed_version():
    if os.path.isfile(MANIFEST_PATH):
        try:
            with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
                ver = read_manifest_version(f.read())
                UPDATE_STATE["installed_version"] = ver
                return ver
        except OSError:
            pass
    return "2.0.0"


def is_online_access_allowed():
    return bool(getattr(bpy.app, "online_access", True))


def _github_headers(token=""):
    headers = {
        "User-Agent": "CineFilm-Blender-Updater/2.0",
        "Accept": "application/vnd.github.v3+json",
    }
    tok = (token or "").strip()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    return headers


def _copy_package_inplace(src_pkg_dir, dst_pkg_dir=ADDON_DIR):
    """Overwrite installed extension package files in-place while preserving non-package data."""
    if not os.path.isfile(os.path.join(src_pkg_dir, "blender_manifest.toml")):
        raise RuntimeError("Folder sumber tidak berisi cinefilm_realism/blender_manifest.toml.")
    if not os.path.isfile(os.path.join(src_pkg_dir, "__init__.py")):
        raise RuntimeError("Folder sumber tidak berisi cinefilm_realism/__init__.py.")

    copied = 0
    for root, dirs, files in os.walk(src_pkg_dir):
        dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
        rel = os.path.relpath(root, src_pkg_dir)
        target_dir = dst_pkg_dir if rel == "." else os.path.join(dst_pkg_dir, rel)
        os.makedirs(target_dir, exist_ok=True)
        for fn in files:
            if fn.endswith((".pyc", ".pyo")):
                continue
            src_file = os.path.join(root, fn)
            dst_file = os.path.join(target_dir, fn)
            if os.path.abspath(src_file) == os.path.abspath(dst_file):
                continue
            shutil.copy2(src_file, dst_file)
            copied += 1
    return copied


def _find_extracted_package_dir(extract_root):
    direct = os.path.join(extract_root, "cinefilm_realism")
    if os.path.isfile(os.path.join(direct, "blender_manifest.toml")):
        return direct
    for root, dirs, files in os.walk(extract_root):
        if "blender_manifest.toml" in files and os.path.basename(root) == "cinefilm_realism":
            return root
    for root, _dirs, files in os.walk(extract_root):
        if "blender_manifest.toml" in files and "__init__.py" in files:
            return root
    return None


def check_github_update(repo=DEFAULT_GITHUB_REPO, branch=DEFAULT_BRANCH, token=""):
    installed = get_installed_version()
    UPDATE_STATE.update({
        "checked": True,
        "installed_version": installed,
        "source": "GITHUB",
        "error": "",
    })

    if not is_online_access_allowed():
        msg = "Allow Online Access di Blender masih OFF (Preferences > System > Network). Aktifkan dulu, atau pakai Sync Local Repo."
        UPDATE_STATE.update({"update_available": False, "status": msg, "error": msg})
        return False, msg

    url = f"https://api.github.com/repos/{repo.strip()}/contents/cinefilm_realism/blender_manifest.toml?ref={branch.strip()}"
    req = urllib.request.Request(url, headers=_github_headers(token))
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        raw_b64 = payload.get("content", "")
        toml_text = base64.b64decode(raw_b64).decode("utf-8", errors="replace")
        remote_ver = read_manifest_version(toml_text)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 404):
            msg = (
                f"GitHub HTTP {e.code}. Jika repo masih Private, isi Personal Access Token (PAT) di Preferences > CineFilm, "
                "atau ubah repo ke Public."
            )
        else:
            msg = f"Gagal cek GitHub (HTTP {e.code})."
        UPDATE_STATE.update({"update_available": False, "status": msg, "error": msg})
        return False, msg
    except Exception as e:
        msg = f"Gagal koneksi GitHub: {e}"
        UPDATE_STATE.update({"update_available": False, "status": msg, "error": msg})
        return False, msg

    newer = parse_version_tuple(remote_ver) > parse_version_tuple(installed)
    UPDATE_STATE["remote_version"] = remote_ver
    UPDATE_STATE["update_available"] = newer
    if newer:
        msg = f"Tersedia versi baru v{remote_ver} (terpasang v{installed})!"
    else:
        msg = f"Sudah paling baru (terpasang v{installed}, GitHub v{remote_ver})."
    UPDATE_STATE["status"] = msg
    return newer, msg


def install_update_from_github(repo=DEFAULT_GITHUB_REPO, branch=DEFAULT_BRANCH, token=""):
    if not is_online_access_allowed():
        raise RuntimeError(
            "Allow Online Access di Blender belum aktif (Edit > Preferences > System > Network > Allow Online Access)."
        )

    url = f"https://api.github.com/repos/{repo.strip()}/zipball/{branch.strip()}"
    req = urllib.request.Request(url, headers=_github_headers(token))
    with tempfile.TemporaryDirectory() as tmpdir:
        zip_path = os.path.join(tmpdir, "cinefilm_update.zip")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp, open(zip_path, "wb") as out_f:
                shutil.copyfileobj(resp, out_f)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404):
                raise RuntimeError(
                    f"Gagal download GitHub (HTTP {e.code}). Pastikan repo Public atau isi PAT Token di Add-on Preferences."
                ) from e
            raise RuntimeError(f"Gagal download update dari GitHub: HTTP {e.code}") from e

        extract_dir = os.path.join(tmpdir, "extracted")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        pkg_dir = _find_extracted_package_dir(extract_dir)
        if pkg_dir is None:
            raise RuntimeError("Struktur paket cinefilm_realism/ tidak ditemukan di arsip GitHub.")

        copied = _copy_package_inplace(pkg_dir, ADDON_DIR)

    new_ver = get_installed_version()
    UPDATE_STATE.update({
        "checked": True,
        "update_available": False,
        "installed_version": new_ver,
        "remote_version": new_ver,
        "error": "",
        "status": f"Update ke v{new_ver} selesai ({copied} file). Add-on siap dipakai!",
    })
    return new_ver, copied


def check_local_repo_update(repo_path):
    installed = get_installed_version()
    UPDATE_STATE.update({
        "checked": True,
        "installed_version": installed,
        "source": "LOCAL_REPO",
        "error": "",
    })
    manifest = os.path.join((repo_path or "").strip(), "cinefilm_realism", "blender_manifest.toml")
    if not os.path.isfile(manifest):
        msg = "Folder Repo Lokal belum valid (tidak ada cinefilm_realism/blender_manifest.toml)."
        UPDATE_STATE.update({"update_available": False, "status": msg, "error": msg})
        return False, msg

    with open(manifest, "r", encoding="utf-8") as f:
        local_ver = read_manifest_version(f.read())
    newer = parse_version_tuple(local_ver) > parse_version_tuple(installed)
    UPDATE_STATE["remote_version"] = local_ver
    UPDATE_STATE["update_available"] = newer
    if newer:
        msg = f"Ada versi baru di folder repo: v{local_ver} (terpasang v{installed})."
    else:
        msg = f"Folder repo v{local_ver} | Terpasang v{installed} (bisa tetap di-sync kapan saja)."
    UPDATE_STATE["status"] = msg
    return newer, msg


def sync_update_from_local_repo(repo_path, pull_git=True):
    clean_path = os.path.abspath((repo_path or "").strip())
    pkg_dir = os.path.join(clean_path, "cinefilm_realism")
    if not os.path.isfile(os.path.join(pkg_dir, "blender_manifest.toml")):
        raise RuntimeError(f"Path tidak valid: {pkg_dir} tidak berisi blender_manifest.toml")

    git_msg = ""
    if pull_git and os.path.isdir(os.path.join(clean_path, ".git")) and is_online_access_allowed():
        try:
            res = subprocess.run(
                ["git", "-C", clean_path, "pull", "--ff-only"],
                capture_output=True,
                text=True,
                timeout=12,
                check=False,
            )
            if res.returncode == 0:
                git_msg = " + git pull OK"
        except Exception:
            pass

    copied = _copy_package_inplace(pkg_dir, ADDON_DIR)
    new_ver = get_installed_version()
    UPDATE_STATE.update({
        "checked": True,
        "update_available": False,
        "installed_version": new_ver,
        "remote_version": new_ver,
        "error": "",
        "status": f"Sync ke v{new_ver} berhasil ({copied} file{git_msg}).",
    })
    return new_ver, copied, git_msg
