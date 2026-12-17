<div align="center">
<img alt="FacePlugin" src="https://raw.githubusercontent.com/Faceplugin-ltd/faceplugin-assets/main/brand/logo.png" width="400"/>
</div>

#### 🌐 Company Site - [Here](https://faceplugin.com)
#### 🤗 Hugging Face - [Here](https://huggingface.co/FacePlugin-Ltd)
#### 🛟 Help Center - [Here](https://doc.faceplugin.com)

# FacePlugin Face Deepfake Detection — Windows

Whole-frame deepfake score. The library is the **Face Liveness SDK** (`FaceLivenessSDK.dll`). This app does not run a liveness check.

Jump: [Quick start](#quick-start) · [Get the runtime](#get-the-runtime) · [Start the API](#start-the-api) · [SDK License](#sdk-license) · [Try it](#try-it)

## Quick start

- [ ] Clone [FaceDeepfakeDetection-Windows](https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Windows)
- [ ] Download `runtime.zip` from [Releases](https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Windows/releases/tag/latest) and extract it into `lib\cpu\` — [Get the runtime](#get-the-runtime)
- [ ] Start the API: `python app.py`
- [ ] Confirm it is running: `curl -s http://127.0.0.1:8095/api/health`
- [ ] Activate a **Liveness only** or **Recognition + Liveness** key
- [ ] Try `POST /api/deepfake`, or the Gradio demo on **9095** (`python demo.py`)

No Docker on Windows. For Docker, use [FaceDeepfakeDetection-Docker](https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Docker).

## Introduction

Face Deepfake answers one question about one photo: *is this frame a deepfake?* The score covers the whole frame. A face does not have to be present. `fake` is true when `fake_score` is strictly above `0.5`.

The process loads the Face Liveness SDK. `det.fpx` loads at init. `deepfake.fpx` loads on the first deepfake call.

Presentation-attack liveness (print, screen, mask) is Face Liveness Detection on port **8093**, not this app.

### Main Functionalities

| Feature | API |
| ------- | --- |
| **Deepfake** — whole-frame score. A face is not required. Fake when `fake_score` is strictly above 0.5 | `POST /api/deepfake` · `sdk.deepfake` |
| Health / machine code / activate / license | `GET /api/health` · `GET /api/machinecode` · `POST /api/activate` · `GET /api/licenseStatus` |
| Which runtime is loaded | `GET /api/backend` |

`POST /api/check_deepfake` is an alias of `/api/deepfake`.

### Product List

| Platform | Repository |
| -------- | ---------- |
| **Windows** | **[FaceDeepfakeDetection-Windows](https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Windows)** **(this repo)** |
| Docker | [FaceDeepfakeDetection-Docker](https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Docker) |

## Get the runtime

`.\lib\cpu\` is empty on GitHub because the native binaries and the model are too large. This product is **CPU-only** — there is no `gpu\` package.

**[Download the runtime from Releases](https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Windows/releases/tag/latest)**

The release holds one archive, **`runtime.zip`**.

1. Clone the repo (if you have not already):

```bat
git clone https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Windows.git
cd FaceDeepfakeDetection-Windows
```

2. Open the release page above and download **`runtime.zip`**.
3. Extract it and put every file **directly** into `.\lib\cpu\` — not inside a nested subfolder.

```text
FaceDeepfakeDetection-Windows/
└── lib/cpu/
        ├── FaceLivenessSDK.dll
        ├── onnxruntime.dll
        ├── onnxruntime_providers_shared.dll
        └── fpmodels/
                ├── det.fpx
                └── deepfake.fpx
```

`det.fpx` loads at init. `deepfake.fpx` loads on the first deepfake call.

Wrong layout: `lib\cpu\SomeFolder\FaceLivenessSDK.dll` (a nested folder breaks local runs).

```bat
dir lib\cpu\FaceLivenessSDK.dll
dir lib\cpu\fpmodels\det.fpx
dir lib\cpu\fpmodels\deepfake.fpx
```

## Start the API

You do **not** need a license to start the API. The server prints your machine code on startup.

```bat
python -m pip install -r requirements.txt
python app.py
```

API: **http://127.0.0.1:8095**.

## SDK License

This product uses the Face Liveness license bit. A key labelled **Liveness only** (level 1) or **Recognition + Liveness** (level 2 or higher) unlocks `/api/deepfake`. A **Recognition only** key (level 0) does not.

```bat
curl -s -X POST http://127.0.0.1:8095/api/activate -H "Content-Type: text/plain" --data-binary @license.txt
```

## Try it

```bat
curl -s -X POST http://127.0.0.1:8095/api/deepfake -H "Content-Type: application/json" -d "{\"image\":\"<base64-jpeg>\"}"
curl -s -X POST http://127.0.0.1:8095/api/deepfake -F "image=@frame.jpg"
```

```json
{ "success": true, "code": 0, "message": "OK",
  "data": { "fake_score": 0.999991, "fake": true, "threshold": 0.5 } }
```

`fake` is true when `fake_score` is strictly above `0.5`. A missing or undecodable image returns `Image not suitable`.

### Gradio

```bat
python -m pip install -r requirements-demo.txt
python demo.py
```

Open **http://127.0.0.1:9095**. The API must already be running on **8095**.

### Postman

Import [`postman/FaceDeepfake-API.postman_collection.json`](postman/FaceDeepfake-API.postman_collection.json). `baseUrl` is `http://127.0.0.1:8095`.

## About SDK

[`sdk.py`](sdk.py) binds `FaceSDK_deepfake_all`.

```python
import sdk

sdk.activate("license.txt")
sdk.init_sdk()
print(sdk.deepfake(base64_image))   # JSON string
```

HTTP endpoints: `/api/health`, `/api/machinecode`, `/api/licenseStatus`, `/api/backend`, `/api/activate`, `/api/deepfake`, `/api/check_deepfake`.

## Contact

<div align="left">
<a target="_blank" href="mailto:info@faceplugin.com"><img src="https://img.shields.io/badge/email-info@faceplugin.com-blue.svg?logo=gmail" alt="faceplugin.com"></a>&emsp;
<a target="_blank" href="https://t.me/FacePluginSupport"><img src="https://img.shields.io/badge/telegram-@FacePluginSupport-blue.svg?logo=telegram" alt="Telegram @FacePluginSupport"></a>&emsp;
<a target="_blank" href="https://wa.me/+14692784822"><img src="https://img.shields.io/badge/whatsapp-faceplugin-blue.svg?logo=whatsapp" alt="faceplugin.com"></a>
</div>
