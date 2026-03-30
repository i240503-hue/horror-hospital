"""
main.py - Hospital Escape: Survival Horror
Entry point: creates the Game instance and starts the Panda3D application loop.

Usage:
    python -m src.core.main
    python src/core/main.py
"""

import sys
import os

# Ensure the repo root is on the Python path so sibling packages resolve
# regardless of how the script is invoked.
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from src.core.game import Game  # noqa: E402  (import after path fixup)


def configure_panda3d_settings() -> None:
    """
    Apply Panda3D PRC configuration before ShowBase is instantiated.

    These settings must be set before any Panda3D class is imported (they
    are read once at startup), so we write them via loadPrcFileData.
    """
    from panda3d.core import loadPrcFileData  # type: ignore
    from src.core.constants import (  # noqa: F401
        WINDOW_TITLE,
        WINDOW_WIDTH,
        WINDOW_HEIGHT,
        TARGET_FPS,
        ANISOTROPIC_DEGREE,
    )

    loadPrcFileData(
        "",
        f"window-title {WINDOW_TITLE}\n"
        f"win-size {WINDOW_WIDTH} {WINDOW_HEIGHT}\n"
        f"sync-video #f\n"                    # allow uncapped FPS during dev
        f"show-frame-rate-meter #t\n"
        f"texture-anisotropic-degree {ANISOTROPIC_DEGREE}\n"
        f"audio-library-name p3openal_audio\n"  # use OpenAL for 3-D sound
        f"model-cache-compressed-textures 1\n"
    )


def main() -> None:
    """Create the game and enter the Panda3D main loop."""
    configure_panda3d_settings()

    game = Game()

    try:
        game.run()
    except SystemExit:
        # ShowBase.run() may raise SystemExit on normal window close; swallow
        # it so we can run our own cleanup first.
        pass
    finally:
        # Ensure graceful shutdown even if an exception escaped the loop.
        try:
            game.cleanup()
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
