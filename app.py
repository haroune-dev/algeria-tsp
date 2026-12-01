"""Launch the DzTSP Lab interactive dashboard."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dztsp_ui.dashboard import create_app

app = create_app()
server = app.server


@server.route("/debug")
def _debug():
    import json

    controller = app._dztsp_default_controller
    snap = controller.execution.snapshot()
    payload = {
        "status": controller.status.value,
        "frames": len(snap.frames),
        "playhead": controller.playhead,
        "finished": snap.finished,
        "error": snap.error,
        "result": snap.result is not None,
        "stopped": snap.stopped,
        "paused": snap.paused,
        "speed": controller.speed,
    }
    return json.dumps(payload), 200, {"Content-Type": "application/json"}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050, debug=False, threaded=True)
