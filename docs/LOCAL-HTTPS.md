# 本機 HTTPS 與 Windows 信任

## 2026-11-30 查核

CA 由本機 patentscope-local/tools/deploy-local.ps1 透過 OpenSSL 建立，再簽發 localhost 憑證。公開憑證位於 C:/Users/xnikz/patentscope-local/secrets/ca.pem，私鑰及備份均留在使用者資料夾。

| 項目 | 結果 |
| --- | --- |
| CA 主旨及簽發者 | CN=PatentScope Local CA，自簽 |
| CA SHA-256 憑證指紋 | 1D:9A:0F:98:84:14:BB:65:7E:26:6E:E9:A0:F1:B6:93:0E:5A:5C:4C:A6:4B:32:12:35:A4:85:A2:BB:72:26:25 |
| CA 有效期，臺灣時間 | 2026-11-28 17:15:31 至 2036-11-25 17:15:31 |
| CA 演算法 | RSA 3072，SHA-256 簽章，CA:TRUE |
| 伺服器指紋 SHA-256 | B0:F8:A8:59:54:F6:28:E5:76:59:C0:5E:B6:19:D3:3D:91:C5:54:9E:85:60:5F:69:FA:CD:FD:E3:7F:99:44:2B |
| 伺服器有效期，臺灣時間 | 2026-11-28 17:15:31 至 2029-03-02 17:15:31 |
| 伺服器用途 | TLS Web Server Authentication，CA:FALSE |
| SAN | localhost、127.0.0.1 |
| OpenSSL 核對 | CA 自簽、伺服器鏈、用途及兩個名稱皆通過 |
| Windows 根憑證庫 | CurrentUser 與 LocalMachine 均未信任此 CA |

SHA-256 指紋由憑證 DER 計算，與 PEM 檔案雜湊不同。Windows 用於定位的 SHA-1 Thumbprint 為 F66DAD69B4B22CD34375DDB3820E37833FF810B8。

## 安全性與限制

ca.key 是未加密私鑰，ACL 只列目前使用者、SYSTEM、Administrators 的完整權限。請限制私鑰及備份存取。Git 沒有提交此私鑰。

CA 有十年有效期，未設定名稱限制。信任它會讓目前帳號接受此 CA 簽發的其他憑證，私鑰持有人因此具有較廣泛的簽發能力。請核對來源與指紋後再決定，日後換證重新驗證。

**Windows／瀏覽器信任驗收尚未通過。** 目前乾淨瀏覽器會出現警告。正式測試使用指定 CA 的 TLS 驗證與精確伺服器金鑰 pin，未修改 Windows 信任設定。處理私人構想前，先核對來源及指紋，避免直接略過未知憑證警告。

## 使用者確認後的 Windows 操作

以下指令僅提供教學，本次 Agent 沒有執行匯入。若要由 Agent 修改信任設定，需另行明確同意。

1. 開啟 PowerShell，核對 CA 指紋、主旨及期限。

~~~powershell
$caPath = 'C:/Users/xnikz/patentscope-local/secrets/ca.pem'
$ca = [System.Security.Cryptography.X509Certificates.X509Certificate2]::new($caPath)
$sha = [System.Security.Cryptography.SHA256]::Create()
try {
    ($sha.ComputeHash($ca.RawData) | ForEach-Object { $_.ToString('X2') }) -join ':'
    $ca | Select-Object Subject, Issuer, NotBefore, NotAfter, Thumbprint
} finally {
    $sha.Dispose()
}
~~~

2. 指紋完全相符且決定信任後，匯出公開 CER，加入目前使用者的根憑證庫。此步會修改信任設定。

~~~powershell
$cerPath = Join-Path $env:TEMP 'patentscope-local-ca.cer'
Export-Certificate -Cert $ca -FilePath $cerPath | Out-Null
Import-Certificate -FilePath $cerPath -CertStoreLocation Cert:\CurrentUser\Root -Confirm
~~~

3. 關閉並重開 Chrome／Edge 與 PWA，開啟 https://localhost:18443，檢查網址、憑證及警告是否消失。其他瀏覽器或 Codex 內建瀏覽器可能有自己的信任設定，需個別驗證。

也可用 Win+R 開啟 certmgr.msc，在「受信任的根憑證授權單位 → 憑證」匯入同一公開 CER。日後移除時，依主旨及上表 Thumbprint 精確辨識。

CurrentUser 根憑證庫及確認參數依 [Microsoft 官方操作文件](https://learn.microsoft.com/en-us/powershell/module/pki/import-certificate?view=windowsserver2025-ps)，查核日 2026-11-30。
