param(
  [string]$BaseUrl = "http://127.0.0.1:3028",
  [int]$SpecsPerBatch = 7,
  [int]$StartSpec = 0,
  [string]$EvidenceRoot = "../audit-artifacts/playwright-supervisor"
)

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$evidence = Join-Path $root $EvidenceRoot
New-Item -ItemType Directory -Force -Path $evidence | Out-Null

# A lock prevents overlapping supervisors from double-counting the same specs.
$lock = Join-Path $evidence "supervisor.lock"
if (Test-Path $lock) {
  $prior = Get-Content $lock -Raw | ConvertFrom-Json -ErrorAction SilentlyContinue
  $priorProcess = if ($prior -and $prior.pid) { Get-Process -Id $prior.pid -ErrorAction SilentlyContinue } else { $null }
  if ($priorProcess -and (!$prior.started_at -or $priorProcess.StartTime -ge [datetime]$prior.started_at)) {
    throw "A durable Playwright supervisor is active (PID $($prior.pid)): $lock"
  }
  # No matching live process exists: retain all artifacts and recover only the stale lock.
  Remove-Item -LiteralPath $lock -Force
}
@{ pid=$PID; started_at=(Get-Date).ToString("o"); base_url=$BaseUrl; start_spec=$StartSpec } | ConvertTo-Json | Set-Content $lock

try {
  $env:E2E_BASE_URL = $BaseUrl
  $specs = @(Get-ChildItem (Join-Path $root "e2e") -Filter "*.spec.ts" | Sort-Object Name | ForEach-Object { "e2e/$($_.Name)" })
  $manifestPath = Join-Path $evidence "manifest.json"
  $manifest = [ordered]@{ started_at=(Get-Date).ToString("o"); base_url=$BaseUrl; specs=$specs; batches=@() }

  if ($StartSpec -lt 0 -or $StartSpec -gt $specs.Count) { throw "StartSpec must be within the spec inventory" }
  for ($offset = $StartSpec; $offset -lt $specs.Count; $offset += $SpecsPerBatch) {
    $number = [int]($offset / $SpecsPerBatch) + 1
    $batchSpecs = @($specs[$offset..([Math]::Min($offset + $SpecsPerBatch - 1, $specs.Count - 1))])
    $prefix = "batch-{0:d2}" -f $number
    $log = Join-Path $evidence "$prefix.log"
    $junit = Join-Path $evidence "$prefix.junit.xml"
    $json = Join-Path $evidence "$prefix.json"
    $entry = [ordered]@{ id=$prefix; specs=$batchSpecs; started_at=(Get-Date).ToString("o"); pid=$PID; log=$log; junit=$junit; json=$json }
    $manifest.batches += $entry
    $manifest | ConvertTo-Json -Depth 8 | Set-Content $manifestPath

    $env:PLAYWRIGHT_JUNIT_OUTPUT_NAME = $junit
    $env:PLAYWRIGHT_JSON_OUTPUT_NAME = $json
    & npx playwright test @batchSpecs --workers=1 --reporter=line,junit,json *>&1 | Tee-Object -FilePath $log
    $entry.exit_code = $LASTEXITCODE
    $entry.completed_at = (Get-Date).ToString("o")
    $manifest | ConvertTo-Json -Depth 8 | Set-Content $manifestPath
  }
  $manifest.completed_at = (Get-Date).ToString("o")
  $manifest | ConvertTo-Json -Depth 8 | Set-Content $manifestPath
} finally {
  Remove-Item -LiteralPath $lock -Force -ErrorAction SilentlyContinue
}
