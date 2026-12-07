"""Helper script to validate, build, and generate an index.json for Blender 5.x Extensions."""

import os
import subprocess
import sys

BLENDER_EXE_DEFAULT = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(root, "cinefilm_realism")
    out_dir = os.path.join(root, "dist")
    os.makedirs(out_dir, exist_ok=True)

    blender_exe = sys.argv[1] if len(sys.argv) > 1 else BLENDER_EXE_DEFAULT
    if not os.path.isfile(blender_exe):
        raise SystemExit(f"Blender executable not found: {blender_exe}")

    print("[1/3] Validating extension...")
    subprocess.run([blender_exe, "--command", "extension", "validate", src_dir], check=True)

    print("[2/3] Building extension zip...")
    subprocess.run(
        [blender_exe, "--command", "extension", "build", "--source-dir", src_dir, "--output-dir", out_dir],
        check=True,
    )

    print("[3/3] Generating Blender Extension repository index.json...")
    subprocess.run(
        [blender_exe, "--command", "extension", "server-generate", "--repo-dir", out_dir],
        check=True,
    )
    print(f"Done! Outputs in: {out_dir}")


if __name__ == "__main__":
    main()
