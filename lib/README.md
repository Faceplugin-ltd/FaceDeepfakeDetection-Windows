# Runtime libraries

Download `runtime.zip` and extract it into `cpu\`:

https://github.com/Faceplugin-ltd/FaceDeepfakeDetection-Windows/releases/tag/latest

Expected files:

- `FaceLivenessSDK.dll`
- `onnxruntime.dll`
- `onnxruntime_providers_shared.dll`
- `fpmodels\det.fpx`
- `fpmodels\deepfake.fpx`

`det.fpx` loads at init. `deepfake.fpx` loads on the first deepfake call.

Then `python app.py`.
