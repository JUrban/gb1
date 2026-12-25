"""Test text, schema and projector on synthetic input before reading manuscript material."""
from io import BytesIO
from pathlib import Path
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from qwen_local import ALIAS, PORT, Server, Ask
from qwen_text import fields


def main():
    server = Server(PORT, ALIAS)
    server.check()
    img = Image.new("RGB", (448, 336), "white")
    ImageDraw.Draw(img).rectangle([58, 60, 390, 276], fill="blue")
    buf = BytesIO()
    img.save(buf, format="PNG")
    with tempfile.TemporaryDirectory() as tmp:
        ask = Ask(server, Path(tmp))
        for tag, prompt, images, options, expected in [
            ("text", "What is 23 plus 8? Answer as digits.", [], ["21", "31", "41"], "31"),
            ("image", "Which color is the central rectangle?", [buf.getvalue()], ["blue", "red", "green"], "blue")
        ]:
            reply = ask(system="Respond in JSON.", prompt=prompt, images=images,
                        schema=fields({"answer": {"type": "string", "enum": options}}),
                        max_tokens=64, tag=tag)
            if reply != {"answer": expected}:
                raise RuntimeError(f"Failed {tag} smoke check")
    print("Both checks passed.")


if __name__ == "__main__":
    main()
