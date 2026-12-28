"""Hal mar ku orod kombiitarka software-ka lagu dhisayo (internet ayuu u baahan yahay)."""
from huggingface_hub import snapshot_download

snapshot_download(
    "JustFrederik/nllb-200-distilled-600M-ct2-int8",
    revision="f84941bd43259bdf2e6e56ab779bc30b481df5a0",
    local_dir="model",
    allow_patterns=["model.bin", "config.json", "sentencepiece.bpe.model", "shared_vocabulary.*"],
)
