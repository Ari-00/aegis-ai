"""Optional local inference assets. Run from project root, once."""

from pathlib import Path
import urllib.request, hashlib, sys


def get(repo, file, local, checksum):
    p = Path("models") / local
    p.parent.mkdir(exist_ok=True, parents=True)
    if (
        p.exists()
        and hashlib.file_digest(p.open("rb"), "sha256").hexdigest() == checksum
    ):
        return
    print("Downloading", file, flush=True)
    tmp = p.with_suffix(".part")
    urllib.request.urlretrieve(
        "https://huggingface.co/" + repo + "/resolve/main/" + file, tmp
    )
    if hashlib.file_digest(tmp.open("rb"), "sha256").hexdigest() != checksum:
        raise ValueError("Asset changed, verify source before proceeding")
    tmp.replace(p)


tok = "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66"
for repo, folder, file, digest in [
    (
        "BAAI/bge-small-en-v1.5",
        "bge",
        "model.onnx",
        "828e1496d7fabb79cfa4dcd84fa38625c0d3d21da474a00f08db0f559940cf35",
    ),
    (
        "Xenova/ms-marco-MiniLM-L-6-v2",
        "rerank",
        "model_quantized.onnx",
        "e9d8ebf845c413e981c175bfe49a3bfa9b3dcce2a3ba54875ee5df5a58639fbe",
    ),
]:
    get(repo, "tokenizer.json", folder + "/tokenizer.json", tok)
    get(repo, "onnx/" + file, folder + "/" + file, digest)
if "--qwen" in sys.argv:
    get(
        "Qwen/Qwen3-0.6B-GGUF",
        "Qwen3-0.6B-Q8_0.gguf",
        "qwen.gguf",
        "9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031",
    )
