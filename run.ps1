$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    Push-Location web
    try {
        npm.cmd ci --no-audit --no-fund
        if ($LASTEXITCODE) { throw "npm ci failed" }
        npm.cmd run build
        if ($LASTEXITCODE) { throw "Console build failed" }
    } finally { Pop-Location }
    docker compose -p retract up -d --build console
    if ($LASTEXITCODE) { throw "Compose failed" }
    for ($attempt=0; $attempt -lt 45; $attempt++) {
        try {
            $reply = Invoke-RestMethod -Uri 'http://localhost:8787/api/session' -TimeoutSec 3
            if ($reply.csrf) {
                Write-Output "Replay ready at http://localhost:8787/"
                return
            }
        } catch { Start-Sleep -Seconds 1 }
    }
    throw "Console did not become ready"
} finally { Pop-Location }
