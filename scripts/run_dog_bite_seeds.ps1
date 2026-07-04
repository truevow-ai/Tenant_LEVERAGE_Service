$env:PGPASSWORD = "Intakely@786"
$DB = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"
$SeedsDir = "database\seeds"
$LogFile = "logs\dog_bite_seed_run.txt"

$States = @(
    "ak","al","ar","az","ca","co","ct","de","fl","ga","hi","ia","il","in",
    "ks","ky","la","ma","md","me","mi","mn","mo","ms","mt","nc","nd","ne",
    "nh","nj","nm","nv","ny","oh","ok","or","pa","ri","sc","sd","tn","tx",
    "ut","va","vt","wa","wi","wv","wy"
)

"" | Out-File $LogFile
"Dog Bite Seed Run - $(Get-Date)" | Add-Content $LogFile
"========================================" | Add-Content $LogFile

$passed = 0
$failed = 0

foreach ($st in $States) {
    $file = "$SeedsDir\seed_${st}_dog_bite_rules.sql"
    if (-Not (Test-Path $file)) {
        "SKIP (no file): $file" | Add-Content $LogFile
        continue
    }
    $absPath = (Resolve-Path $file).Path
    $out = psql $DB -f $absPath 2>&1
    if ($LASTEXITCODE -eq 0) {
        "OK  [$st]: $absPath" | Add-Content $LogFile
        $passed++
    } else {
        "FAIL[$st]: $absPath" | Add-Content $LogFile
        $out | Add-Content $LogFile
        $failed++
    }
}

"" | Add-Content $LogFile
"========================================" | Add-Content $LogFile
"PASSED: $passed  FAILED: $failed" | Add-Content $LogFile

Write-Host "Done. Passed=$passed Failed=$failed  See $LogFile"
