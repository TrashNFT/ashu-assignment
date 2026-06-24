"""Week 1 — environment sanity check.

Run this after `pip install -r requirements.txt` to confirm the whole stack
imports correctly. It deliberately imports each library separately so a missing
one tells you exactly which install failed.

    python Week1_Setup/check_setup.py
"""

import sys


def check(name, import_fn):
    """Try an import and report the version, returning True/False."""
    try:
        version = import_fn()
        print(f"  ✅ {name:<12} {version}")
        return True
    except Exception as exc:  # noqa: BLE001 - we want any failure reported
        print(f"  ❌ {name:<12} NOT AVAILABLE — {exc}")
        return False


def main():
    print(f"Python: {sys.version.split()[0]}")
    if sys.version_info[:2] != (3, 11):
        print("  ⚠️  Python 3.11 is recommended for the MediaPipe legacy API.")
    print("Checking dependencies:")

    results = [
        check("OpenCV", lambda: __import__("cv2").__version__),
        check("MediaPipe", lambda: __import__("mediapipe").__version__),
        check("Pygame", lambda: __import__("pygame").__version__),
        check("NumPy", lambda: __import__("numpy").__version__),
    ]

    if all(results):
        print("\n✅ Environment looks good — you're ready for Week 2.")
        return 0
    print("\n❌ Some dependencies are missing. Run: pip install -r requirements.txt")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
