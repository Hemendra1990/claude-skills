# Inside Blender on the Colab VM. Import enable_gpu() from it, or pass it on the command line before rendering:
#   blender -b shot.blend --python /content/_cb/cb_gpu.py -o //frames/#### -a
# Run as a script it switches Cycles to the NVIDIA GPU (OptiX, else CUDA) for every scene.
import bpy


def enable_gpu():
    """Turn on every NVIDIA device for Cycles (OptiX first, then CUDA). Returns 'KIND:names' or 'NONE'."""
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return "NONE"
    for kind in ("OPTIX", "CUDA", "METAL"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == kind]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == kind
                return kind + ":" + ",".join(d.name for d in gpus)
        except (TypeError, ValueError):
            continue
    return "NONE"


if __name__ == "__main__":
    used = enable_gpu()
    if used != "NONE":
        for sc in bpy.data.scenes:
            sc.cycles.device = "GPU"
    print(f"[gpu] cycles device {used}", flush=True)
