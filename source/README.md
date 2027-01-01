# 33 Works Logo Batch Tool V3.2.0 / Logo 批次加圖工具

免費供個人與商業用途製作圖片；程式本體授權詳見 LICENSE。Free for creating personal and commercial images; see LICENSE for program terms.

## 使用 / Quick start
1. 解壓 ZIP。已實測 Windows 11 / Python 3.13.14 / Tk 8.6 / Pillow 12.3.0；其他環境未完整驗證。
2. Install Python with Tk and install Pillow using the chosen interpreter: python -m pip install -r requirements.txt (network may be required if Pillow is not already installed).
3. Run run_tool.bat, or python logo_batch_tool.py. If needed, set LOGO_PYTHON to the full path of the chosen Python executable. The launcher does not download dependencies automatically.
4. 選擇圖片資料夾和有效 Logo，調整九宮格位置、尺寸、透明度、偏移，預覽後選擇與來源分離的本機輸出位置。支援單張設定、批次改名、PNG/JPG/WebP 輸出及 .lbp 專案。
5. A batch creates a unique output folder and does not clear existing folders. Re-export only updates a confirmed, identity/hash-matching result of that batch. Invalid logos are failures rather than silent success. The result separates success, skipped and failed files.

## 安全限制 / Safety limits
- 拒絕來源及輸出同一路徑或互為祖先／子孫、UNC、不能安全辨識的路徑與重新解析點；有多重連結的檔案亦拒絕。真正的 junction、hardlink 已測；建立 symlink 因 Windows 權限跳過。
- Refuses unsafe source/output relationships, UNC, ambiguous paths, reparse points and multiply-linked files. A failed write may leave a newly created partial output. Simultaneous malicious changes, unusual ACLs, other filesystems, interrupted writes and non-Windows environments are not fully verified. Keep backups and inspect outputs.
- R02 real Windows/Tk/Pillow: 22 pass, 1 skipped (symlink creation denied); some dialogs simulated. A targeted V3.2.0 entry-point and synthetic batch test was run separately. Not an independent security acceptance.
- Image processing is local; optional online guides, LINE feedback and support links may open your browser. No paid API needed for image processing.
- 本包為 Python 原始碼執行包，沒有 EXE／PyInstaller、舊教學截圖或私人素材。Source package, not a bundled executable.

## 支援 / Feedback
LINE Official: @791gqyyp — https://lin.ee/Vyx52S4
Optional support / 自由支持: https://payment.ecpay.com.tw/QuickCollect/PayData?UV8kunudvpag0i8o5BpVheak%2blji826yhTg%2f3%2bI2iDo%3d
