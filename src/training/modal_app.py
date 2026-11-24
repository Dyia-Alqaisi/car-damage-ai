"""Train all models on Modal GPUs.

Upload data once:
    modal volume create car-damage-data
    modal volume put car-damage-data data/processed/yolo_damage /yolo_damage
    modal volume put car-damage-data data/processed/yolo_parts  /yolo_parts
    modal volume put car-damage-data data/processed/cnn         /cnn

Run (detached, keeps running if the laptop sleeps):
    modal run --detach src/training/modal_app.py --job damage
    modal run --detach src/training/modal_app.py --job parts
    modal run --detach src/training/modal_app.py --job cnn
Download results:
    modal volume get car-damage-data /runs runs
"""
import json
from pathlib import Path

import modal

ULTRA = "8.4.218"
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("libgl1", "libglib2.0-0")
    .pip_install("torch==2.11.0", "torchvision==0.26.0", f"ultralytics=={ULTRA}", "scikit-learn", "pandas", "pyyaml")
    .add_local_dir(Path(__file__).parent, "/root/training")
)
vol = modal.Volume.from_name("car-damage-data", create_if_missing=True)
app = modal.App("car-damage-train", image=image)
V = "/vol"

# ---- configs (also documented in configs/*.yaml) -----------------------------
JOBS = {
    "damage": dict(data="yolo_damage", model="yolo26m-seg.pt", imgsz=1024, epochs=80, patience=20, batch=12,
                   mosaic=1.0, close_mosaic=15, translate=0.2, scale=0.3, fliplr=0.5, degrees=0.0,
                   copy_paste=0.0, mask_ratio=2, cos_lr=True, seed=42, deterministic=True, gpu="L40S"),
    "parts": dict(data="yolo_parts", model="yolo26m-seg.pt", imgsz=640, epochs=60, patience=15, batch=32,
                  mosaic=1.0, close_mosaic=10, fliplr=0.5, flipud=0.0, degrees=0.0, cos_lr=True,
                  seed=42, deterministic=True, gpu="L40S"),
    # ablations for the report
    "damage_640": dict(data="yolo_damage", model="yolo26m-seg.pt", imgsz=640, epochs=80, patience=20, batch=24,
                       mosaic=1.0, close_mosaic=15, translate=0.2, scale=0.3, fliplr=0.5, degrees=0.0,
                       copy_paste=0.0, mask_ratio=4, cos_lr=True, seed=42, deterministic=True, gpu="L40S"),
    "damage_y11": dict(data="yolo_damage", model="yolo11m-seg.pt", imgsz=1024, epochs=80, patience=20, batch=12,
                       mosaic=1.0, close_mosaic=15, translate=0.2, scale=0.3, fliplr=0.5, degrees=0.0,
                       copy_paste=0.0, mask_ratio=2, cos_lr=True, seed=42, deterministic=True, gpu="L40S"),
}


@app.function(gpu="L40S", volumes={V: vol}, timeout=6 * 3600, cpu=8, memory=32768)
def train_yolo(job: str):
    import yaml
    from ultralytics import YOLO

    cfg = dict(JOBS[job]); cfg.pop("gpu")
    root = Path(V) / cfg.pop("data")
    data_yaml = Path("/tmp") / f"{job}.yaml"
    d = yaml.safe_load(open(root / "data.yaml")); d["path"] = str(root)
    yaml.safe_dump(d, open(data_yaml, "w"))
    model = YOLO(cfg.pop("model"))

    def commit(trainer):  # make checkpoints visible outside the container every 5 epochs
        if (trainer.epoch + 1) % 5 == 0:
            vol.commit()
    model.add_callback("on_fit_epoch_end", commit)
    model.train(data=str(data_yaml), project=f"{V}/runs", name=job, exist_ok=True, workers=8, plots=True, **cfg)
    best = YOLO(f"{V}/runs/{job}/weights/best.pt")
    res = {}
    for split in ["val", "test"]:  # test is evaluated once, after model selection on val
        m = best.val(data=str(data_yaml), split=split, imgsz=cfg["imgsz"], project=f"{V}/runs/{job}", name=f"eval_{split}",
                     exist_ok=True, plots=True)
        res[split] = {"box_map50": m.box.map50, "box_map50_95": m.box.map, "mask_map50": m.seg.map50,
                      "mask_map50_95": m.seg.map, "per_class_mask_map50_95": dict(zip(m.names.values(), map(float, m.seg.maps))),
                      "speed_ms": m.speed}
    json.dump(res, open(f"{V}/runs/{job}/final_metrics.json", "w"), indent=2, default=float)
    vol.commit()
    return res


@app.function(gpu=["L4", "A10G", "L40S"], volumes={V: vol}, timeout=3 * 3600, cpu=8, memory=32768)
def train_cnn():
    import sys
    sys.path.insert(0, "/root/training")
    from train_cnn import main
    main(data=V, out=f"{V}/runs/cnn", epochs=25)
    vol.commit()


@app.local_entrypoint()
def run(job: str = "damage"):
    if job == "cnn":
        train_cnn.remote()
    else:
        print(json.dumps(train_yolo.remote(job), indent=2, default=float))
