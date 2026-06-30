# api.py
from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import shutil

from pseudonymizer import pseudonymize_csv
from reverse_pseudonymizer import recover_csv
from differential_privacy import apply_dp_to_csv
from ml_risk_model import run_risk_model

API_KEY = "demo-secret-key"

app = FastAPI(title="Quantum-Secure Data Protection API")


def _check_api_key(x_api_key: str | None):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.post("/pseudonymize")
def api_pseudonymize(
    file: UploadFile = File(...),
    x_api_key: str | None = Header(default=None),
):
    _check_api_key(x_api_key)

    # save uploaded file
    proj_input = Path("sample_data.csv")
    with proj_input.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    output_path = Path("pseudonymized_data.csv")
    pseudonymize_csv(str(proj_input), str(output_path))

    return FileResponse(
        path=str(output_path),
        media_type="application/vnd.ms-excel",
        filename=output_path.name,
    )


@app.post("/recover")
def api_recover(
    file: UploadFile = File(...),
    x_api_key: str | None = Header(default=None),
):
    _check_api_key(x_api_key)

    proj_input = Path("pseudonymized_data.csv")
    with proj_input.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    output_path = Path("recovered_data.csv")
    recover_csv(str(proj_input), str(output_path))

    return FileResponse(
        path=str(output_path),
        media_type="application/vnd.ms-excel",
        filename=output_path.name,
    )


@app.post("/dp")
def api_dp(
    file: UploadFile = File(...),
    epsilon: float = 1.0,
    x_api_key: str | None = Header(default=None),
):
    _check_api_key(x_api_key)

    proj_input = Path("pseudonymized_data.csv")
    with proj_input.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    output_path = Path("dp_protected_data.csv")
    apply_dp_to_csv(str(proj_input), str(output_path), epsilon=epsilon)

    return FileResponse(
        path=str(output_path),
        media_type="application/vnd.ms-excel",
        filename=output_path.name,
    )


@app.post("/risk")
def api_risk(
    original: UploadFile = File(...),
    pseudonymized: UploadFile = File(...),
    x_api_key: str | None = Header(default=None),
):
    _check_api_key(x_api_key)

    orig_path = Path("risk_original.csv")
    pseudo_path = Path("risk_pseudonymized.csv")

    with orig_path.open("wb") as b1:
        shutil.copyfileobj(original.file, b1)

    with pseudo_path.open("wb") as b2:
        shutil.copyfileobj(pseudonymized.file, b2)

    res = run_risk_model(str(orig_path), str(pseudo_path))
    return res
