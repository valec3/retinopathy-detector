from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.main import create_app


def _make_image_bytes(fmt: str = "JPEG", size=(320, 320), color=(180, 90, 60)) -> bytes:
    buf = BytesIO()
    img = Image.new("RGB", size, color=color)
    img.save(buf, format=fmt)
    return buf.getvalue()


def test_root_endpoint():
    with TestClient(create_app()) as client:
        res = client.get("/")
        assert res.status_code == 200
        body = res.json()
        assert body["docs"] == "/docs"
        assert body["health"] == "/api/v1/health"
        assert body["model_info"] == "/api/v1/model/info"
        assert "X-Request-ID" in res.headers
        assert "X-Process-Time-Ms" in res.headers


def test_health_v1_and_alias():
    with TestClient(create_app()) as client:
        for path in ("/api/v1/health", "/health"):
            res = client.get(path)
            assert res.status_code == 200
            data = res.json()
            assert data["status"] == "ok"
            assert data["model_loaded"] is True
            assert data["mode"] == "mock"


def test_model_info_endpoint():
    with TestClient(create_app()) as client:
        for path in ("/api/v1/model/info", "/model/info"):
            res = client.get(path)
            assert res.status_code == 200
            data = res.json()
            assert data["num_classes"] == len(data["labels"])
            assert data["input_size"] == 224
            assert "image/jpeg" in data["allowed_formats"]


def test_predict_valid_jpeg_with_quality():
    with TestClient(create_app()) as client:
        img_bytes = _make_image_bytes("JPEG", size=(512, 512))
        res = client.post(
            "/api/v1/predict",
            files={"file": ("retina.jpg", img_bytes, "image/jpeg")},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["request_id"] == res.headers["X-Request-ID"]
        assert "top_prediction" in data
        assert len(data["predictions"]) >= 2
        probs = [p["probability"] for p in data["predictions"]]
        assert probs == sorted(probs, reverse=True)
        assert abs(sum(probs) - 1.0) < 0.01
        assert data["top_prediction"]["label"] == data["predictions"][0]["label"]
        assert data["image_quality"]["width"] == 512
        assert data["image_quality"]["height"] == 512
        assert "brightness" in data["image_quality"]
        assert "contrast" in data["image_quality"]


def test_predict_low_res_triggers_quality_warning():
    with TestClient(create_app()) as client:
        img_bytes = _make_image_bytes("PNG", size=(120, 120))
        res = client.post(
            "/api/v1/predict",
            files={"file": ("tiny.png", img_bytes, "image/png")},
        )
        assert res.status_code == 200
        quality = res.json()["image_quality"]
        assert quality["status"] == "warning"
        assert any("Resolución baja" in n for n in quality["notes"])


def test_predict_rejects_invalid_mime():
    with TestClient(create_app()) as client:
        res = client.post(
            "/api/v1/predict",
            files={"file": ("notes.txt", b"hola mundo", "text/plain")},
        )
        assert res.status_code == 415


def test_predict_rejects_corrupted_image():
    with TestClient(create_app()) as client:
        res = client.post(
            "/api/v1/predict",
            files={"file": ("broken.jpg", b"not-a-real-jpeg", "image/jpeg")},
        )
        assert res.status_code == 400
