"""Maskaxda turjumaadda: NLLB-200 (CTranslate2), si buuxda offline."""
import csv
import re
import sys
from pathlib import Path

LANGS = {"Soomaali": "som_Latn", "Carabi": "arb_Arab",
         "Ingiriis": "eng_Latn", "Sawaaxili": "swh_Latn"}


def base_dir():
    # PyInstaller wuxuu faylasha ku furaa _MEIPASS
    return Path(getattr(sys, "_MEIPASS", Path(__file__).parent))


def split_sentences(line):
    return [s for s in re.split(r"(?<=[.!?؟۔])\s+", line.strip()) if s]


def key(text):
    text = re.sub(r"[\u064B-\u0652\u0640]", "", text)
    return " ".join(text.lower().split()).rstrip(".!?؟۔ ")


def load_glossary(path):
    """CSV: from,to,source,target  ->  {(from, to, source): target}"""
    table = {}
    if Path(path).exists():
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                if all(row.get(c) for c in ("from", "to", "source", "target")):
                    table[(row["from"], row["to"], key(row["source"]))] = row["target"]
    return table


class Translator:
    def __init__(self, model_dir=None, glossary=None):
        import ctranslate2
        import sentencepiece
        model_dir = Path(model_dir or base_dir() / "model")
        if not (model_dir / "model.bin").exists():
            raise FileNotFoundError(f"Model-ka lama helin: {model_dir}")
        self.model = ctranslate2.Translator(str(model_dir), device="cpu", compute_type="int8")
        # Akhri bytes si magac folder oo aan Latin ahayn u shaqeeyo
        self.sp = sentencepiece.SentencePieceProcessor(
            model_proto=(model_dir / "sentencepiece.bpe.model").read_bytes())
        self.glossary = glossary or {}

    def _one(self, sentence, src, tgt):
        hit = self.glossary.get((src, tgt, key(sentence)))
        if hit:
            return hit
        tokens = [LANGS[src]] + self.sp.encode(sentence, out_type=str) + ["</s>"]
        result = self.model.translate_batch(
            [tokens], target_prefix=[[LANGS[tgt]]], beam_size=4,
            max_decoding_length=512, no_repeat_ngram_size=4)
        return self.sp.decode(result[0].hypotheses[0][1:])

    def translate(self, text, src, tgt):
        if src == tgt:
            return text
        # Qoraalka oo dhan haddii uu qaamuuska ku jiro
        hit = self.glossary.get((src, tgt, key(text)))
        if hit:
            return hit
        return "\n".join(
            " ".join(self._one(s, src, tgt) for s in split_sentences(line))
            for line in text.strip().split("\n"))
