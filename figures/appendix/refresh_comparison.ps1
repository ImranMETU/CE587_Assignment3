param([string]$Workbook,[string]$OutputDirectory)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$excel=New-Object -ComObject Excel.Application
$excel.Visible=$true
$excel.DisplayAlerts=$false
try {
 $book=$excel.Workbooks.Open($Workbook)
 $sheet=$book.Worksheets.Item('Comparison')
 $sheet.Range('B2').Value2='Excel and Python comparison'
 $sheet.Range('B10').Value2='Q4 Python SLP'
 $sheet.Range('B11').Value2='Q5 Excel penalty'
 $sheet.Range('C11').Formula="='Q5 Penalty'!C9"
 $sheet.Range('D11').Formula="=1000*'Q5 Penalty'!D9"
 $sheet.Range('E11').Formula="='Q5 Penalty'!E9"
 $sheet.Range('F11').Formula='=C11-C9'
 $sheet.Range('G11').Formula='=D11-D9'
 $sheet.Range('H11').Formula='=E11-E9'
 $sheet.Range('C11:H11').NumberFormat=$sheet.Range('C8:H8').NumberFormat
 $sheet.Range('B14').Value2='The Python SLP row records the four-update result.'
 $excel.Calculate()
 $book.Save()
 $sheet.Activate()
 $sheet.Range('B5:E11').CopyPicture(1,2)
 Start-Sleep -Milliseconds 900
 $image=[System.Windows.Forms.Clipboard]::GetImage()
 if ($null -eq $image) { throw 'No Excel capture' }
 $image.Save((Join-Path $OutputDirectory 'excel_comparison.png'),[System.Drawing.Imaging.ImageFormat]::Png)
 $image.Dispose()
 $sheet=$book.Worksheets.Item('Q2 Graph'); $sheet.Activate()
 $sheet.Range('B5:E8').CopyPicture(1,2)
 Start-Sleep -Milliseconds 900
 $image=[System.Windows.Forms.Clipboard]::GetImage()
 if ($null -eq $image) { throw 'No Q2 capture' }
 $image.Save((Join-Path $OutputDirectory 'excel_q2.png'),[System.Drawing.Imaging.ImageFormat]::Png)
 $image.Dispose()
 $book.Close($false)
} finally { $excel.Quit(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel) | Out-Null }
