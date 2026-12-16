"""Gradio demo — Face Deepfake (local only).

Upload or capture a photo, then Check deepfake. Fake when the score is strictly above 0.5.
"""

from __future__ import annotations

import base64
import json
import os
import time
from pathlib import Path

import gradio as gr
import requests

import demo_ui

ROOT = Path(__file__).resolve().parent
SAMPLES = ROOT / "assets" / "examples" / "samples"

# ---- product settings
PRODUCT = "Face Deepfake"
EDITION = "Standard"
DEFAULT_API_PORT = "8095"
DEFAULT_DEMO_PORT = "9095"
START_HINT = "python app.py"
# ----

API = os.environ.get(
    "API_BASE",
    f"http://127.0.0.1:{os.environ.get('PORT', os.environ.get('FACESDK_PORT', DEFAULT_API_PORT))}",
).rstrip("/")
DEMO_PORT = int(os.environ.get("DEMO_PORT", DEFAULT_DEMO_PORT))
esc = demo_ui.esc


def _b64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def _sample_images() -> list[str]:
    images = demo_ui.list_images(SAMPLES)
    named = [str(p) for p in images if p.stem.lower().startswith(("real", "fake", "spoof_"))]
    return named or [str(p) for p in images]


def _license_status() -> tuple[bool, dict]:
    try:
        r = requests.get(f"{API}/api/licenseStatus", timeout=5)
        body = r.json() if r.ok else {}
        data = body.get("data") if isinstance(body, dict) else None
        return True, data if isinstance(data, dict) else {}
    except Exception:  # noqa: BLE001
        return False, {}


def header_html() -> str:
    online, status = _license_status()
    return demo_ui.header_html(PRODUCT, EDITION, API, status=status, online=online)



# Still-image checks the Plus engine returns beside the ArtFace score.
# status 0 means that ICAO check passed.
_CHECK_LABELS = (
    ("ArtFace", "Artificial face"),
    ("FaceOccluded", "Face occluded"),
    ("FaceOccludedCl", "Face occluded (close)"),
    ("DarkGlasses", "Dark glasses"),
    ("HeadCovering", "Head covering"),
    ("ForeheadCovering", "Forehead covering"),
    ("MedicalMask", "Medical mask"),
    ("UnnaturalSkinTone", "Unnatural skin"),
    ("FaceGlare", "Face glare"),
    ("ReflectionOnGlasses", "Glasses reflection"),
    ("TooDark", "Too dark"),
    ("TooLight", "Too light"),
    ("BlurLevel", "Blur"),
    ("EyeRightClosed", "Right eye closed"),
    ("EyeLeftClosed", "Left eye closed"),
    ("EyeRightOccluded", "Right eye occluded"),
    ("EyeLeftOccluded", "Left eye occluded"),
    ("OtherFaces", "Other faces"),
    ("Headphones", "Headphones"),
    ("StrongMakeup", "Strong makeup"),
    ("Yaw", "Yaw"),
    ("Pitch", "Pitch"),
    ("Roll", "Roll"),
)


def _check_text(item) -> str:
    if not isinstance(item, dict):
        return esc(item)
    value = item.get("value")
    status = item.get("status")
    shown = esc(value)
    if isinstance(status, int):
        shown += " · pass" if status == 0 else " · fail"
    return shown


def _check_rows(checks) -> str:
    if not isinstance(checks, dict) or not checks:
        return ""
    rows = []
    for key, label in _CHECK_LABELS:
        if key not in checks:
            continue
        rows.append(f"<li><span>{esc(label)}</span><span>{_check_text(checks[key])}</span></li>")
    extra = len(checks) - len(rows)
    if extra > 0:
        rows.append(f"<li><span>Other quality checks</span><span>{extra} in the Result table</span></li>")
    return "".join(rows)


def idle_html() -> str:
    return demo_ui.verdict_html("idle", "No result yet",
                                "Upload or capture a photo, or pick a sample, then press Check deepfake.")



def check_deepfake(path):
    """Whole-frame deepfake. A face does not have to be present."""
    online, status = _license_status()
    if not online:
        return demo_ui.verdict_html("bad", "API offline", f"Start the API with {START_HINT} first."), [], ""
    if not status.get("licensed"):
        return demo_ui.verdict_html("warn", "Not licensed", "Activate with your license key first."), [], ""
    if not status.get("liveness"):
        return demo_ui.verdict_html("warn", "Deepfake needs a liveness license", "Use a Liveness only key, or Recognition + Liveness."), [], ""
    if not path:
        return demo_ui.verdict_html("warn", "Choose a photo first"), [], ""
    started = time.perf_counter()
    try:
        r = requests.post(f"{API}/api/deepfake", json={"image": _b64(path)}, timeout=180)
        payload = r.json()
    except Exception as ex:  # noqa: BLE001
        return demo_ui.verdict_html("bad", "Request failed", esc(ex)), [], ""
    elapsed = (time.perf_counter() - started) * 1000
    raw = json.dumps(payload, indent=2, ensure_ascii=False)
    if not isinstance(payload, dict):
        return demo_ui.verdict_html("bad", "Unexpected response"), [], raw
    if payload.get("licenseError") or payload.get("success") is False:
        msg = str(payload.get("licenseError") or payload.get("message") or "Request failed")
        return demo_ui.verdict_html("warn", msg), [], raw
    data = payload.get("data") if isinstance(payload.get("data"), dict) else {}
    score = data.get("fake_score")
    fake = data.get("fake")
    threshold = data.get("threshold") if isinstance(data.get("threshold"), (int, float)) else 0.5
    if not isinstance(score, (int, float)):
        message = data.get("message") or payload.get("message") or "Deepfake check failed."
        return demo_ui.verdict_html("warn", str(message)), demo_ui.flatten_rows(data, source="api"), raw
    is_fake = fake is True or (fake is None and float(score) > float(threshold))
    verdict = demo_ui.verdict_html(
        "bad" if is_fake else "ok",
        "Deepfake" if is_fake else "Not a deepfake",
        "Whole-frame score is above the line." if is_fake
        else "Whole-frame score is at or below the line. A face does not have to be in the photo.",
        big=f"{float(score):.6f}",
    )
    details = (
        '<ul class="fp-checks">'
        f"<li><span>Fake score</span><span>{float(score):.6f}</span></li>"
        f"<li><span>Line</span><span>{float(threshold):.1f} (fake when strictly above)</span></li>"
        f"<li><span>Fake</span><span>{'Yes' if is_fake else 'No'}</span></li>"
        "</ul>"
    )
    metrics = demo_ui.metrics_html([("Round trip", f"{elapsed:.0f} ms"), ("Photo", Path(path).name)])
    rows = [
        ["fake_score", f"{float(score):.6f}", "api"],
        ["fake", "true" if is_fake else "false", "api"],
        ["threshold", str(threshold), "api"],
    ]
    rows += [
        row for row in demo_ui.flatten_rows(data, source="api")
        if row[0] not in ("fake_score", "fake", "threshold")
    ]
    return verdict + details + metrics, rows, raw


EXAMPLES = _sample_images()

with gr.Blocks(title=f"FacePlugin {PRODUCT}", fill_width=True) as demo:
    header = gr.HTML(header_html())
    demo_ui.consent_row()
    gr.HTML('<p class="fp-intro"><strong>Deepfake</strong> scores the whole frame. '
            "A face does not have to be present. Fake when the score is strictly above 0.5.</p>")

    with gr.Row(equal_height=False):
        with gr.Column(scale=5, elem_classes=["fp-panel"]):
            liv_in = gr.Image(type="filepath", label="Photo", sources=["upload", "webcam", "clipboard"], height=340)
            if EXAMPLES:
                gr.Examples(EXAMPLES, inputs=liv_in, label="Samples")
            with gr.Row():
                df_btn = gr.Button("Check deepfake", elem_classes=["primary"], size="lg")
        with gr.Column(scale=6, elem_classes=["fp-panel"]):
            liv_verdict = gr.HTML(idle_html())
            with gr.Tabs():
                with gr.Tab("Result"):
                    liv_table = demo_ui.result_dataframe(headers=["Field", "Value", "Source"], label="Response fields")
                with gr.Tab("Raw JSON"):
                    liv_raw = gr.Code(language="json", label="API response")

    df_btn.click(check_deepfake, inputs=liv_in, outputs=[liv_verdict, liv_table, liv_raw])
    df_btn.click(header_html, outputs=[header])
    demo.load(header_html, outputs=[header])

if __name__ == "__main__":
    print(f"Gradio demo -> http://127.0.0.1:{DEMO_PORT}  (API {API})")
    demo_ui.launch(demo, DEMO_PORT, server_name="0.0.0.0")
