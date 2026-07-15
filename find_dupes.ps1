$ids = @('1551882547', '1631049307264', '1540541338287', '1414235077428', '1540555700478', '1578683010236', '1544161515', '1536935338788', '1600585154340', '1549294413', '1576013551627')
$files = Get-ChildItem -Recurse -Include '*.html' 'c:\Users\PC\Desktop\VesperaHotel\app\templates'
foreach($id in $ids) {
    Write-Host "`n=== $id ===" -ForegroundColor Yellow
    foreach($f in $files) {
        $content = Get-Content $f.FullName -Raw
        if ($content -match "photo-$id") {
            $relPath = $f.FullName.Replace('c:\Users\PC\Desktop\VesperaHotel\app\templates\', '')
            Write-Host "  $relPath"
        }
    }
}
