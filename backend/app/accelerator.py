"""Ollama auto placement is opt-in. Report only observed model allocations."""
import os
import httpx

def device_options():
    return {} if os.getenv("AEGIS_DEVICE") == "auto" else {"num_gpu": 0}

def allocation(models, name):
    for item in models:
        if item.get("name") != name and item.get("model") != name:
            continue
        vram = item.get("size_vram")
        if type(vram) is not int or vram < 0:
            return None
        return round(vram / 1024**2, 1)
    return None

def current_vram():
    try:
        response = httpx.get("http://127.0.0.1:11434/api/ps", trust_env=False, timeout=2)
        return allocation(response.raise_for_status().json()["models"],os.environ["OLLAMA_MODEL"])
    except (httpx.HTTPError,KeyError,ValueError,TypeError,AttributeError):
        return None
