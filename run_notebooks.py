"""run the four project notebooks in order"""
from argparse import ArgumentParser
from pathlib import Path
import os
import sys

import nbformat
from jupyter_client import KernelManager
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = (
    "01_eda_preprocessing.ipynb",
    "02_user_clustering.ipynb",
    "03_energy_demand_forecasting.ipynb",
    "04_user_retention.ipynb",
)


def main():
    parser = ArgumentParser(description=__doc__)
    stages = range(1, len(NOTEBOOKS) + 1)
    parser.add_argument("--from-stage", type=int, choices=stages, default=1)
    parser.add_argument("--to-stage", type=int, choices=stages, default=len(NOTEBOOKS))
    args = parser.parse_args()
    if args.from_stage > args.to_stage:
        parser.error("the first stage must come before or match the last stage")

    for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(name, "2")
    os.environ.setdefault("MPLBACKEND", "Agg")
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

    for name in NOTEBOOKS[args.from_stage - 1:args.to_stage]:
        path = ROOT / name
        notebook = nbformat.read(path, as_version=4)
        manager = KernelManager(kernel_name="python3")
        manager.kernel_spec.argv[0] = sys.executable
        client = NotebookClient(notebook, km=manager, timeout=3600,
                                resources={"metadata": {"path": str(ROOT)}})
        print(f"running {name}", flush=True)
        client.execute(cleanup_kc=True)
        nbformat.validate(notebook)
        nbformat.write(notebook, path)
        print(f"verified {name}", flush=True)


if __name__ == "__main__":
    main()
