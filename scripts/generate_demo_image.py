"""Generates a deterministic synthetic placeholder image for demo/smoke-test
use.

Important: this is NOT a real waste photograph. It exists only to exercise
the pipeline end-to-end when no licensed real-world sample is available
locally. Sourcing a real litter photo (e.g. from the TACO dataset, CC BY
4.0) with verified license/provenance is a separate task, intentionally
deferred beyond this 4-day MVP sprint - see README limitations. Using a
random image here, rather than a stock "trash" photo pulled from the web
without checked provenance, keeps the project's own data-provenance rule
from being violated by its own demo assets.

Run with: python scripts/generate_demo_image.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

OUTPUT_PATH = Path("data/raw/demo/synthetic_placeholder.jpg")
SEED = 0


def main() -> None:
    rng = np.random.default_rng(seed=SEED)
    array = (rng.random((480, 640, 3)) * 255).astype("uint8")
    image = Image.fromarray(array)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT_PATH)
    print(f"Wrote synthetic placeholder image to {OUTPUT_PATH} (seed={SEED}, not a real photo)")


if __name__ == "__main__":
    main()
