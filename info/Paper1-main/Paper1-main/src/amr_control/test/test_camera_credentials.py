"""Offline credential checks; never construct a camera node or open a stream."""

import pytest

from amr_control.camera import camera_credentials


@pytest.fixture(autouse=True)
def clear_camera_environment(monkeypatch):
    for name in (
        'CAMERA_USERNAME', 'CAMERA_USER', 'CAMERA_PASSWORD',
        'CAMERA_PASS', 'CAMERA_IP', 'CAMERA_PORT',
    ):
        monkeypatch.delenv(name, raising=False)


def test_missing_credentials_fail_without_values_in_error():
    with pytest.raises(RuntimeError, match='local environment'):
        camera_credentials()


def test_template_aliases_and_default_port(monkeypatch):
    monkeypatch.setenv('CAMERA_USER', 'test-user')
    monkeypatch.setenv('CAMERA_PASS', 'test-password')
    monkeypatch.setenv('CAMERA_IP', '192.0.2.1')
    assert camera_credentials() == ('test-user', 'test-password', '192.0.2.1', '554')


def test_original_names_override_aliases(monkeypatch):
    monkeypatch.setenv('CAMERA_USER', 'fallback-user')
    monkeypatch.setenv('CAMERA_PASS', 'fallback-password')
    monkeypatch.setenv('CAMERA_USERNAME', 'test-user')
    monkeypatch.setenv('CAMERA_PASSWORD', 'test-password')
    monkeypatch.setenv('CAMERA_IP', '192.0.2.1')
    monkeypatch.setenv('CAMERA_PORT', '8554')
    assert camera_credentials() == ('test-user', 'test-password', '192.0.2.1', '8554')
