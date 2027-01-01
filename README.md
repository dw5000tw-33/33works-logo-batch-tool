# 33 Works Logo 批次加圖工具 V3.2.0

[繁體中文](README.md) | [English](README_EN.md)

免費供個人及商業用途製作圖片的本機 Logo／浮水印批次工具。支援九宮格定位、逐張調整、透明度、批次改名及專案保存。

[Download V3.2.0 / 下載正式版](https://raw.githubusercontent.com/dw5000tw-33/33works-logo-batch-tool/main/downloads/33Works-Logo-Batch-Tool-V3.2.0.zip)

ZIP: 268,271 bytes; SHA-256: `78bafbb943e6b9ba37ca2f6142626ed8bb638a9f032a2061421a14e5efdefcd4`

[舊版 V3.1.0 保留下載](https://raw.githubusercontent.com/dw5000tw-33/33works-logo-batch-tool/main/downloads/33_Works_Logo_Batch_Tool_V3.1.0.zip) | [V3.2.0 原始碼及使用說明](source/README.md) | [授權](LICENSE) | [版本紀錄](CHANGELOG.md)

## 安裝與使用
- 解壓 ZIP，安裝具備 Tk 的 Python，執行 `python -m pip install -r requirements.txt`。
- 啟動 `run_tool.bat` 或 `python logo_batch_tool.py`。預設 Python 不符合時，可設定 LOGO_PYTHON。啟動器不會自行下載依賴。
- 選取圖片與 Logo，設定位置、透明度和尺寸，確認預覽後輸出至與來源分離的本機資料夾。
- 新批次使用唯一的輸出資料夾；無效 Logo 不會當作成功；單張重做須符合批次檔案驗證。來源與既有資料夾應保留備份。遇到連結、UNC、重疊和無法安全辨識的路徑會拒絕。
- Windows 11 / Python 3.13.14 / Tk 8.6 / Pillow 12.3.0 實測。其他 OS 未驗證；實體 symlink 建立因權限跳過。中斷、惡意並行修改等限制請見使用說明，不宣稱獨立安全驗收。

## 授權及回饋
免費製作個人及商業用途圖片。程式本體中我們有完整權利的部分不另授權重新散布、改作或轉售，保留既有授權權利及第三方授權。Pillow 另行安裝。
LINE：[@791gqyyp](https://lin.ee/Vyx52S4)；[自由支持](https://payment.ecpay.com.tw/QuickCollect/PayData?UV8kunudvpag0i8o5BpVheak%2blji826yhTg%2f3%2bI2iDo%3d)。
