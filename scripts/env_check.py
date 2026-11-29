"""Verify Python, PyTorch, and GPU setup for CleanSight.

Run with: python scripts/env_check.py
"""

import sys


def main() -> int:
    print(f"Python: {sys.version}")

    try:
        import torch
    except ImportError:
        print("FAIL: torch is not installed")
        return 1

    print(f"PyTorch: {torch.__version__}")

    if not torch.cuda.is_available():
        print("FAIL: CUDA is not available to PyTorch")
        return 1

    device_name = torch.cuda.get_device_name(0)
    capability = torch.cuda.get_device_capability(0)
    print(f"GPU: {device_name}")
    print(f"Compute capability: {capability}")

    if capability[0] < 12:
        print(
            "WARNING: compute capability below 12.0 - this script expects a "
            "Blackwell GPU (RTX 50-series); results below are still informative."
        )

    x = torch.randn(2048, 2048, device="cuda")
    y = x @ x
    torch.cuda.synchronize()
    print(f"GPU matmul check OK (sum={y.sum().item():.2f})")

    try:
        import ultralytics

        print(f"Ultralytics: {ultralytics.__version__}")
    except ImportError:
        print("NOTE: ultralytics not installed yet")

    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
