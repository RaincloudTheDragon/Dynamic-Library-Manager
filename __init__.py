import bpy

from .ui import CLASSES
from .ui.properties import DynamicLibraryManagerProperties
from .ui.preferences import DynamicLibraryManagerPreferences
from .utils import handlers as dlm_handlers
from . import rainys_repo_deployer

# Host-unique Deploy operator class returned by rainys_repo_deployer.register()
_rainys_repo_deploy_op = None


def register():
    DynamicLibraryManagerPreferences.bl_idname = __name__
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.dynamic_library_manager = bpy.props.PointerProperty(type=DynamicLibraryManagerProperties)
    from .ui.preferences import _addon_prefs, ensure_search_path_collection
    prefs = _addon_prefs()
    try:
        from .utils.prefs_sidecar import restore_sidecar_into_prefs
        restore_sidecar_into_prefs(prefs)
    except Exception as e:
        print(f"[DLM] Prefs sidecar restore failed: {e}")
    if prefs and hasattr(prefs, "symlink_search_paths"):
        ensure_search_path_collection(prefs.symlink_search_paths)
    dlm_handlers.register()

    # Opt-in Rainy's Extensions Deploy operator (prefs UI only; no auto-run)
    global _rainys_repo_deploy_op
    _rainys_repo_deploy_op = rainys_repo_deployer.register(
        "dlm.deploy_rainys_repo"
    )


def unregister():
    try:
        from .utils.prefs_sidecar import save_sidecar
        save_sidecar()
    except Exception:
        pass
    global _rainys_repo_deploy_op
    rainys_repo_deployer.unregister(_rainys_repo_deploy_op)
    _rainys_repo_deploy_op = None
    dlm_handlers.unregister()
    del bpy.types.Scene.dynamic_library_manager
    for cls in reversed(CLASSES):
        try:
            bpy.utils.unregister_class(cls)
        except RuntimeError:
            pass


if __name__ == "__main__":
    register()
