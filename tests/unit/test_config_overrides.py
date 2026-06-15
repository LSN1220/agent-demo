from app.infra.config.loader import load_settings
from app.runtime.request_overrides import apply_request_overrides


def test_request_overrides_update_allowed_model_fields_only():
    settings = load_settings()

    updated = apply_request_overrides(
        settings,
        {
            "model_name": "deepseek-v4-pro",
            "temperature": 0.1,
            "max_tokens": 512,
        },
    )

    assert updated.model.default_chat_model == "deepseek-v4-pro"
    assert updated.model.temperature == 0.1
    assert updated.model.max_tokens == 512


def test_request_overrides_reject_secret_and_infra_fields():
    settings = load_settings()

    try:
        apply_request_overrides(settings, {"api_key": "leaked", "redis_url": "redis://bad"})
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected forbidden override to raise ValueError")

    assert "api_key" in message
    assert "redis_url" in message

