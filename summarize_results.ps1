param(
  [string]$Root = "D:\ace\falcon\results\E1",
  [string]$Out  = "D:\ace\falcon\results\E1_summary.csv"
)
$metrics = @("accuracy","balanced_acc","f1","recon","psnr","semantic_utility")
$files = @()
$files += Get-ChildItem $Root -Filter "*agg.csv" -File
$files += Get-ChildItem $Root -Directory | ForEach-Object { Get-ChildItem $_.FullName -Filter "*agg.csv" -File }

$rows = foreach ($f in $files) {
  $data = Import-Csv $f.FullName
  $name = $f.BaseName -replace "_agg$",""
  $o = [ordered]@{ method = $name }
  foreach ($m in $metrics) {
    $vals = $data | ForEach-Object { [double]$_.$m }
    $stds = $data | ForEach-Object { [double]$_.("$m`_std") }
    $o[$m] = [math]::Round(($vals | Measure-Object -Average).Average, 3)
    $o["$m`_std"] = [math]::Round(($stds | Measure-Object -Average).Average, 3)
  }
  [pscustomobject]$o
}
$rows | Sort-Object method | Export-Csv $Out -NoTypeInformation -Encoding UTF8
$rows | Sort-Object method | Format-Table method, accuracy, balanced_acc, f1, recon, psnr, semantic_utility -AutoSize
"saved: $Out"
