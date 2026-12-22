param([string]$Workbook,[string]$OutputDirectory)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$excel=New-Object -ComObject Excel.Application
$excel.Visible=$true
$excel.DisplayAlerts=$false
try {
 $book=$excel.Workbooks.Open($Workbook,0,$true)
 $captures=@(
  @('Q1 Model','B6:G20','excel_q1.png'),
  @('Q2 Graph','B5:E14','excel_q2.png'),
  @('Q3 KKT','B10:H16','excel_q3.png'),
  @('Q4 SLP','B5:J16','excel_q4.png'),
  @('Q5 Penalty','A4:H10','excel_q5.png'),
  @('Q5 Penalty','I4:M10','excel_q5_residuals.png')
 )
 foreach ($capture in $captures) {
  $sheet=$book.Worksheets.Item($capture[0])
  $sheet.Activate()
  $sheet.Range($capture[1]).CopyPicture(1,2)
  Start-Sleep -Milliseconds 700
  $image=[System.Windows.Forms.Clipboard]::GetImage()
  if ($null -eq $image) { throw "No clipboard image for $($capture[0])" }
  $image.Save((Join-Path $OutputDirectory $capture[2]),[System.Drawing.Imaging.ImageFormat]::Png)
  $image.Dispose()
 }
 $book.Close($false)
} finally { $excel.Quit(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel) | Out-Null }
