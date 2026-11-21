param([ValidateRange(1, 16)][int]$MaxWorkers = 2)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $repo '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Không tìm thấy .venv\Scripts\python.exe' }
$env:OMP_NUM_THREADS = '1'
$env:LOKY_MAX_CPU_COUNT = '1'
$running = [System.Collections.ArrayList]::new()
$failed = [System.Collections.ArrayList]::new()

function Wait-One {
    param([System.Collections.ArrayList]$Processes, [System.Collections.ArrayList]$Failures)
    $item = $Processes[0]
    $item.Process.WaitForExit()
    if ($item.Process.ExitCode -ne 0) {
        [void]$Failures.Add($item.Name)
        Write-Warning "$($item.Name): exit $($item.Process.ExitCode)"
    } else {
        Write-Host "DONE $($item.Name)"
    }
    $item.Process.Dispose()
    $Processes.RemoveAt(0)
}

foreach ($seed in 200..219) {
    foreach ($sigma in @('0.08', '0.12', '0.18')) {
        foreach ($scenario in @('S0', 'S1', 'S2', 'S3')) {
            while ($running.Count -ge $MaxWorkers) { Wait-One $running $failed }
            $name = "${scenario}_seed${seed}_sigma${sigma}"
            $output = Join-Path $repo "artifacts\results\e4_cells\${name}.out.log"
            $errorLog = Join-Path $repo "artifacts\results\e4_cells\${name}.err.log"
            New-Item -ItemType Directory -Force -Path (Split-Path $output) | Out-Null
            $process = Start-Process -FilePath $python -ArgumentList @(
                'experiments/e4_robustness.py', '--seed', "$seed", '--sigma', $sigma,
                '--scenario', $scenario
            ) -WorkingDirectory $repo -WindowStyle Hidden -PassThru `
              -RedirectStandardOutput $output -RedirectStandardError $errorLog
            [void]$running.Add(@{ Name = $name; Process = $process })
        }
    }
}
while ($running.Count -gt 0) { Wait-One $running $failed }
if ($failed.Count -gt 0) { throw "E4 lỗi ở $($failed.Count) ô: $($failed -join ', ')" }
& $python experiments/e4_robustness.py --aggregate --full
if ($LASTEXITCODE -ne 0) { throw 'E4 chưa đủ 240 ô.' }
