# run_all.ps1
# Chạy toàn bộ pipeline từ đầu đến cuối
# Dùng: chuột phải vào file → Run with PowerShell
# Hoặc trong PowerShell: .\run_all.ps1

Write-Host "======================================" -ForegroundColor Cyan
Write-Host " LOD Clustering Project - Full Pipeline" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"

function Run-Step {
    param([string]$Script, [string]$Label)
    Write-Host ">>> $Label" -ForegroundColor Yellow
    python $Script
    if ($LASTEXITCODE -ne 0) {
        Write-Host "FAILED: $Script" -ForegroundColor Red
        exit 1
    }
    Write-Host ""
}

Run-Step "src\step1_generate_data.py"   "Step 1: Tạo dữ liệu RDF"
Run-Step "src\step2_preprocess.py"      "Step 2: Tiền xử lý"
Run-Step "src\step3_clustering.py"      "Step 3: Phân cụm (K-Means + DBSCAN)"
Run-Step "src\step4_evaluation.py"      "Step 4: Thực nghiệm truy vấn"
Run-Step "src\step5_spark_kmeans.py"    "Step 5: PySpark MLlib K-Means vs Scikit-learn"
Run-Step "src\step6_scalability.py"     "Step 6: Scalability (5K → 100K entities)"

Write-Host "======================================" -ForegroundColor Green
Write-Host " Hoàn thành! Kết quả ở thư mục results/" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
