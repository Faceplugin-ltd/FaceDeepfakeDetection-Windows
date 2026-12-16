Import `FaceDeepfake-API.postman_collection.json`.

baseUrl: `http://127.0.0.1:8095`

Flow: Health → Machine code → License status → Activate (FP1.) → Deepfake.

The library is the Face Liveness SDK. A Liveness only key, or Recognition + Liveness, is required.

`POST /api/deepfake` (alias `/api/check_deepfake`) scores the whole frame. A face is not required. Success `data`: `{ "fake_score": <float>, "fake": <bool>, "threshold": 0.5 }`. `fake` is true when `fake_score` is strictly above `0.5`.

A missing or undecodable image returns `Image not suitable`.
