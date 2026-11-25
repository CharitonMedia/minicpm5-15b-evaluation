# Project Odyssey one-shot replay

GPT-OSS-20B received the exact archived Project Odyssey prompt as a single user message, with temperature 0, no tools and the same request fields. The generation finished normally and returned an HTML artifact. The original startup probe produced zero canvases. The extended offline verifier also marked startup as failed.

The frozen extended verifier allows the repair challenge's r160 modules only. The one-shot response is free to choose different libraries. A separate exact-URL diagnostic verified the generated Three.js r152.2 build (HTTP 200) and confirmed that its OrbitControls URL returns HTTP 404. Supplying the authentic Three.js build to the original Chromium startup probe still yielded zero canvases. Chromium raised “Cannot read properties of undefined (reading 'isWebGLAvailable')”. Playback and navigation checks remain unverified for this artifact.

[Generated HTML](project-odyssey.html) · [Response](response.txt) · [Startup receipt](browser-original-probe/browser.json) · [Exact-URL diagnostic](model-linked-dependency-check.json) · [Diagnostic browser receipt](browser-authentic-dependencies/browser.json)
