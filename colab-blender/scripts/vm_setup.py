# Runs in the Colab kernel (sent by `cb.py up` through `colab exec`). Idempotent: a second run only reports.
# Installs the same Blender version as the local Mac under /opt/blender, the system libraries Blender needs on
# Ubuntu, and the Python packages our asset kits import (sdfkit: numpy scipy scikit-image trimesh pillow).
import os, subprocess, shutil, json, time

BV = os.environ.get("BLENDER_VERSION", "5.2.2")
MAJ = ".".join(BV.split(".")[:2])
URL = f"https://download.blender.org/release/Blender{MAJ}/blender-{BV}-linux-x64.tar.xz"
DEST = "/opt/blender"
CB = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/content/_cb"
PKGS = os.environ.get("PIP_PKGS", "trimesh scipy scikit-image pillow numpy").split()


def sh(cmd, check=True):
    p = subprocess.run(cmd, shell=True, executable="/bin/bash", capture_output=True, text=True)
    if check and p.returncode:
        raise SystemExit(f"FAILED ({p.returncode}): {cmd}\n{p.stdout[-3000:]}\n{p.stderr[-3000:]}")
    return p.stdout.strip()


t0 = time.time()
have = os.path.exists(f"{DEST}/blender") and BV in sh(f"{DEST}/blender --version 2>/dev/null | head -1", check=False)
if not have:
    sh("apt-get -qq update && DEBIAN_FRONTEND=noninteractive apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 "
       "libxrender1 libgl1 libegl1 libxkbcommon0 libxkbcommon-x11-0 libsm6 libice6 libglu1-mesa libvulkan1 xz-utils "
       "> /dev/null")
    shutil.rmtree(DEST, ignore_errors=True)
    sh(f"curl -fsSL {URL} -o /tmp/blender.tar.xz && tar -xJf /tmp/blender.tar.xz -C /opt && "
       f"mv /opt/blender-{BV}-linux-x64 {DEST} && rm /tmp/blender.tar.xz && ln -sf {DEST}/blender /usr/local/bin/blender")
# Eevee needs the GPU through EGL. Colab ships NVIDIA's libEGL_nvidia in /usr/lib64-nvidia but registers only Mesa
# with glvnd, so Eevee silently fell back to software GL (141 s vs 3 s a frame). Register the NVIDIA vendor.
if os.path.exists("/usr/lib64-nvidia/libEGL_nvidia.so.0"):
    os.makedirs("/usr/share/glvnd/egl_vendor.d", exist_ok=True)
    with open("/usr/share/glvnd/egl_vendor.d/10_nvidia.json", "w") as fh:
        json.dump({"file_format_version": "1.0.0", "ICD": {"library_path": "/usr/lib64-nvidia/libEGL_nvidia.so.0"}}, fh)
missing = [p for p in PKGS if subprocess.run(["python3", "-c", f"import {p.replace('scikit-image', 'skimage').replace('pillow', 'PIL')}"],
                                             capture_output=True).returncode]
if missing:
    sh("pip install -q " + " ".join(missing))
os.makedirs("/content/_xfer", exist_ok=True)
os.makedirs("/content/_logs", exist_ok=True)
info = {
    "blender": sh(f"{DEST}/blender --version 2>/dev/null | head -1", check=False),
    "gpu": sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>/dev/null", check=False) or "none",
    "gl": sh(f"{DEST}/blender -b --python {CB}/gl_probe.py 2>/dev/null | grep GL= | cut -d= -f2", check=False),
    "cpus": os.cpu_count(),
    "ram_gb": round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30, 1),
    "disk_free_gb": round(shutil.disk_usage("/content").free / 2**30, 1),
    "installed_now": not have,
    "pip_installed": missing,
    "setup_s": round(time.time() - t0, 1),
}
print("[vm_setup] " + json.dumps(info))
