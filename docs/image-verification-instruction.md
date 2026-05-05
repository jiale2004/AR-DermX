# Image Verification Instruction (Postman Desktop)

This guide validates AR-DermX image verification by uploading sample scan files from `assets/sample_scans` to the backend API.

## 1) Prerequisites (must pass first)

- Backend API running at `http://localhost:8000`
- MySQL running and reachable (API startup runs DB init before serving requests)
- Endpoint available:
  - `POST /api/v1/scans/verify`
- Sample images available in:
  - `assets/sample_scans/`

### Preflight check (recommended)

Before opening Postman, verify backend health from terminal:

```bash
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/api/v1/health/db
```

Expected:
- `health` returns HTTP `200`
- `health/db` returns HTTP `200` with `"database": "reachable"`

If either fails, fix backend/database first; `scans/verify` will fail until these pass.

## 2) Create / Reuse Postman Environment

Use your existing local environment (recommended):

- `baseUrl` = `http://localhost:8000`

## 3) Create the request in Postman Desktop

1. In Postman Desktop, create a request named **Scan Verify (Image Upload)**.
2. Method: `POST`
3. URL: `{{baseUrl}}/api/v1/scans/verify`
4. Open **Body** -> select **form-data**.
5. Add one row:
   - Key: `image`
   - Type: **File**
   - Value: choose a file from `assets/sample_scans/` (example: `sample_scan_01.png`).
6. Do **not** manually add a `Content-Type` header (Postman will set multipart boundary automatically).
7. Click **Send**.

## 4) Expected Response

Successful response returns HTTP `200` with JSON:

```json
{
  "status": "ok",
  "filename": "sample_scan_01.png",
  "predicted_label": "unloaded",
  "confidence": 0.0,
  "model_ready": false,
  "preprocessing": "BGR decode -> RGB -> resize 224x224 -> float32 normalize [0,1]",
  "heatmap_summary": {
    "shape": [224, 224],
    "min_value": 0.0,
    "max_value": 0.0,
    "mean_value": 0.0
  }
}
```

### Notes on current model behavior

- `model_ready: false` and `predicted_label: "unloaded"` means weights are not loaded yet in the current runtime.
- Once the EfficientNet-B0 model is wired and loaded, this response will return real class labels and confidence values.

## 5) Postman Test Script (Optional)

Paste into the request **Tests** tab:

```javascript
pm.test("HTTP status is 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Response is JSON", function () {
  pm.response.to.be.json;
});

const body = pm.response.json();

pm.test("status is ok", function () {
  pm.expect(body.status).to.eql("ok");
});

pm.test("filename exists", function () {
  pm.expect(body.filename).to.be.a("string").and.not.empty;
});

pm.test("confidence is between 0 and 1", function () {
  pm.expect(body.confidence).to.be.at.least(0);
  pm.expect(body.confidence).to.be.at.most(1);
});

pm.test("heatmap summary has valid shape", function () {
  pm.expect(body.heatmap_summary.shape).to.have.length(2);
  pm.expect(body.heatmap_summary.shape[0]).to.eql(224);
  pm.expect(body.heatmap_summary.shape[1]).to.eql(224);
});
```

## 6) Quick cURL Alternative

From project root:

```bash
curl -X POST "http://localhost:8000/api/v1/scans/verify" \
  -F "image=@assets/sample_scans/sample_scan_01.png"
```

## 7) Common failures and exact fixes

- `400 Upload must be an image file`:
  - `image` field not set to File type in Postman.
- `422 Unprocessable Entity`:
  - missing form-data key `image`, wrong key name, or Body not set to `form-data`.
- `400 Uploaded image is empty`:
  - selected file is empty or invalid.
- `400 Unable to decode uploaded image`:
  - unsupported or corrupted image format.
- `ECONNREFUSED`:
  - backend server not running or wrong `baseUrl`.
- `503` or startup crash before requests:
  - MySQL not running / DB connection failed; fix DB and retry preflight health checks.
