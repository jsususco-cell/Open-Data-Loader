"""
OpenDataLoader PDF — minimal HTTP service.

Wraps the bundled opendataloader-pdf engine (Java JAR via the pip package) behind
a REST endpoint so tools like n8n can POST a PDF and get back structured output.

Endpoints:
  GET  /health          -> {"status": "ok"}
  POST /convert         -> multipart upload (field name: "file"), returns
                           {"filename", "markdown", "json"}

Auth: if env ODL_API_KEY is set, requests must send header  X-API-Key: <key>.
"""
import glob
import json
import os
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from opendataloader_pdf import convert

API_KEY = os.environ.get("ODL_API_KEY", "")

app = FastAPI(title="OpenDataLoader PDF Service", version="1.0.0")


def _check_key(x_api_key: Optional[str]) -> None:
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/convert")
async def convert_pdf(
    file: UploadFile = File(...),
    x_api_key: Optional[str] = Header(default=None),
):
    _check_key(x_api_key)

    name = file.filename or "upload.pdf"
    if not name.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    with tempfile.TemporaryDirectory() as tmp:
        in_path = os.path.join(tmp, os.path.basename(name))
        out_dir = os.path.join(tmp, "out")
        os.makedirs(out_dir, exist_ok=True)

        with open(in_path, "wb") as fh:
            fh.write(await file.read())

        try:
            # markdown = clean text/tables for downstream field extraction;
            # json    = full structure with bounding boxes (kept for later use).
            convert(
                input_path=in_path,
                output_dir=out_dir,
                format="markdown,json",
                reading_order="xycut",
                quiet=True,
            )
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=500, detail=f"Conversion failed: {exc}")

        result = {"filename": name}

        md_files = glob.glob(os.path.join(out_dir, "**", "*.md"), recursive=True)
        json_files = glob.glob(os.path.join(out_dir, "**", "*.json"), recursive=True)

        if md_files:
            result["markdown"] = Path(md_files[0]).read_text(
                encoding="utf-8", errors="replace"
            )
        if json_files:
            result["json"] = json.loads(
                Path(json_files[0]).read_text(encoding="utf-8", errors="replace")
            )

        if "markdown" not in result and "json" not in result:
            raise HTTPException(
                status_code=500, detail="OpenDataLoader produced no output"
            )

        return result
