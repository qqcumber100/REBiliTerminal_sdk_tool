"""允许通过 `python -m rebili_sdk` 直接运行 CLI。"""

from rebili_sdk.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
