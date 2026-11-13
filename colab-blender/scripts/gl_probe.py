# Inside Blender: print which GPU OpenGL/EGL renders with (Eevee speed depends on it). "llvmpipe" = software, slow.
import gpu
try:
    gpu.init()
except Exception:
    pass
print("GL=" + gpu.platform.renderer_get())
