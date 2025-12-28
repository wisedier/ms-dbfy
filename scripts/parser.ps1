param (
    [Parameter(Mandatory=$true, Position=0)]
    [string]$TargetFolder
)

function Get-WordText {
    param (
        [Parameter(Mandatory=$true)] [string]$FilePath,
        [Parameter(Mandatory=$true)] [object]$App
    )
    try {
        $doc = $App.Documents.Open($FilePath, $false, $true) # Open as ReadOnly
        $text = $doc.Content.Text
        $doc.Close($false) # Close without saving
        return $text
    }
    catch {
        Write-Warning "Failed to parse Word file: $FilePath`n$_"
        return $null
    }
}


function Get-ExcelText {
    param (
        [Parameter(Mandatory=$true)] [string]$FilePath,
        [Parameter(Mandatory=$true)] [object]$App
    )
    $allText = ""
    try {
        $wb = $App.Workbooks.Open($FilePath, 0, $true) # Open as ReadOnly
        
        foreach ($sheet in $wb.Worksheets) {
            if ($sheet.UsedRange.Count -gt 0) {
                $sheetData = $sheet.UsedRange.Value2
                if ($sheetData) {
                    if ($sheetData -is [Array]) {
                        $sheetText = $sheetData | ForEach-Object { 
                            if ($_ -is [Array]) { $_ -join " " } else { $_ } 
                        }
                    } else {
                        $sheetText = $sheetData
                    }
                    $allText += "[Sheet: $($sheet.Name)]`n$($sheetText -join " ")`n"
                }
            }
        }
        $wb.Close($false)
        return $allText
    }
    catch {
        Write-Warning "Failed to parse Excel file: $FilePath`n$_"
        return $null
    }
}

function Get-PPTText {
    param (
        [Parameter(Mandatory=$true)] [string]$FilePath,
        [Parameter(Mandatory=$true)] [object]$App
    )
    $allText = ""
    try {
        $pres = $App.Presentations.Open($FilePath, -1, 0, 0)

        foreach ($slide in $pres.Slides) {
            foreach ($shape in $slide.Shapes) {
                if ($shape.HasTextFrame -and $shape.TextFrame.HasText) {
                    $allText += $shape.TextFrame.TextRange.Text + "`n"
                }
            }
        }
        $pres.Close()
        return $allText
    }
    catch {
        Write-Warning "Failed to parse PPT file: $FilePath`n$_"
        return $null
    }
}

function Export-OfficeDocsToData {
    param (
        [Parameter(Mandatory=$true, Position=0)]
        [string]$TargetFolder
    )

    if (-not (Test-Path $TargetFolder)) {
        Write-Error "Target folder not found: $TargetFolder"
        return
    }

    Write-Host " [Init] Initializing Office applications..." -ForegroundColor Cyan
    
    try {
        $wordApp = New-Object -ComObject Word.Application
        $wordApp.Visible = $false
        
        $excelApp = New-Object -ComObject Excel.Application
        $excelApp.Visible = $false
        
        $pptApp = New-Object -ComObject PowerPoint.Application
    }
    catch {
        Write-Error "MS Office is not installed or COM objects cannot be loaded."
        return
    }

    $results = @()

    try {
        $files = Get-ChildItem -Path $TargetFolder -Recurse -Include *.docx, *.xlsx, *.pptx
        $totalFiles = $files.Count
        Write-Host " [Start] Processing $($totalFiles) files..." -ForegroundColor Cyan

        $counter = 0
        foreach ($file in $files) {
            $counter++
            $extractedText = $null
            $docType = ""
            
            # Progress Bar
            Write-Progress -Activity "Extracting text from documents" -Status "$($file.Name) processing ($counter / $totalFiles)" -PercentComplete (($counter / $totalFiles) * 100)

            switch ($file.Extension.ToLower()) {
                { $_ -in @(".docx", ".doc") } { $docType = "word";  $extractedText = Get-WordText -FilePath $file.FullName -App $wordApp }
                { $_ -in @(".xlsx", ".xls") } { $docType = "excel"; $extractedText = Get-ExcelText -FilePath $file.FullName -App $excelApp }
                { $_ -in @(".pptx", ".ppt") } { $docType = "ppt";   $extractedText = Get-PPTText -FilePath $file.FullName -App $pptApp }
                Default { Write-Warning "Skip: Unsupported file type: $($file.Extension)"; continue }
            }

            if (-not [string]::IsNullOrWhiteSpace($extractedText)) {
                $cleanText = $extractedText -replace "\s+", " " # Compress whitespace
                $results += [PSCustomObject]@{
                    FileName = $file.Name
                    FilePath = $file.FullName
                    Type     = $docType
                    Content  = $cleanText.Trim()
                }
            }
        }
    }
    finally {
        Write-Host " [Exit] Cleaning up Office processes..." -ForegroundColor Cyan
        
        if ($wordApp) { $wordApp.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($wordApp) | Out-Null }
        if ($excelApp) { $excelApp.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($excelApp) | Out-Null }
        if ($pptApp) { $pptApp.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null }
        
        [System.GC]::Collect()
        [System.GC]::WaitForPendingFinalizers()
    }

    return $results
}

$data = Export-OfficeDocsToData -TargetFolder $TargetFolder
if ($data) {
    # Get project root (parent directory of scripts folder)
    $projectRoot = Split-Path -Parent $PSScriptRoot
    $outputPath = Join-Path $projectRoot "data\output.json"
    
    # Ensure data directory exists
    $dataDir = Split-Path -Parent $outputPath
    if (-not (Test-Path $dataDir)) {
        New-Item -ItemType Directory -Path $dataDir -Force | Out-Null
    }
    
    Write-Host "Extraction complete! ($($data.Count) files)" -ForegroundColor Green
    $data | ConvertTo-Json -Depth 2 | Out-File $outputPath -Encoding UTF8
    Write-Host "Output saved to: $outputPath" -ForegroundColor Green
}
