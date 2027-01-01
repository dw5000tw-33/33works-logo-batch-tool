# 33 Works Logo Batch Tool V3.2.0

[Traditional Chinese](README.md) | [English](README_EN.md)

Free local batch image and watermark tool for personal and commercial image creation. Supports nine-grid placement, per-image overrides, opacity, batch renaming and saved projects.

[Download V3.2.0 / 下載正式版](https://raw.githubusercontent.com/dw5000tw-33/33works-logo-batch-tool/main/downloads/33Works-Logo-Batch-Tool-V3.2.0.zip)

ZIP: 268,271 bytes; SHA-256: `78bafbb943e6b9ba37ca2f6142626ed8bb638a9f032a2061421a14e5efdefcd4`

[Archived V3.1.0 download](https://raw.githubusercontent.com/dw5000tw-33/33works-logo-batch-tool/main/downloads/33_Works_Logo_Batch_Tool_V3.1.0.zip) | [V3.2.0 source and guide](source/README.md) | [Usage license](LICENSE) | [Changelog](CHANGELOG.md)

## Quick start
- Extract the ZIP, install Python with Tk, run `python -m pip install -r requirements.txt`.
- Run `run_tool.bat` or `python logo_batch_tool.py`. Set LOGO_PYTHON if using a different Python executable. Launcher does not automatically download dependencies.
- Choose images and a valid logo, adjust preview, then choose a separate local output folder.
- Each new batch uses a unique folder. Invalid logos fail; single-image re-export checks the result's identity/hash. Unsafe overlapping paths, links, UNC and ambiguous paths are refused. Keep backups.
- Tested Windows 11 / Python 3.13.14 / Tk 8.6 / Pillow 12.3.0. Other OS not verified; actual symlink creation skipped due to permissions. See guide for interrupted writes and malicious concurrent modifications. No independent safety acceptance claimed.

## License and feedback
Free to create personal and commercial images. No additional permission to redistribute, create derivative versions or resell program portions in which 33 Works holds full rights; previous grants and third-party licenses remain unaffected. Pillow is separately installed.
LINE: [@791gqyyp](https://lin.ee/Vyx52S4); [optional support](https://payment.ecpay.com.tw/QuickCollect/PayData?UV8kunudvpag0i8o5BpVheak%2blji826yhTg%2f3%2bI2iDo%3d).
