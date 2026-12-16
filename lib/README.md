# Runtime libraries

Use the Face Liveness CPU runtime, then add `deepfake.fpx`. Copy the files into `cpu\`.

Expected files:

- `FaceLivenessSDK.dll`
- `onnxruntime.dll`
- `onnxruntime_providers_shared.dll`
- `fpmodels\det.fpx`
- `fpmodels\lmk.fpx`
- `fpmodels\live.fpx`
- `fpmodels\deepfake.fpx` — loaded on the first deepfake call; not in the Face Liveness runtime zip today

`det.fpx`, `lmk.fpx`, and `live.fpx` load at init. This app calls `FaceSDK_deepfake_all` only.

Then `python app.py`.
