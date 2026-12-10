param([ValidateRange(1024, 65535)][int] $Port = 8002)

$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        throw 'Create the Python virtual environment and install dependencies using README.md.'
    }
    if (-not (Test-Path -LiteralPath 'frontend/dist/index.html' -PathType Leaf)) {
        if (-not (Test-Path -LiteralPath 'frontend/node_modules' -PathType Container)) {
            throw 'Install the frontend dependencies using npm.cmd ci --prefix frontend.'
        }
        npm.cmd --prefix frontend run build
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
    }
    if (-not $env:INFINITY_LIST_BUILDER_SNAPSHOT -and
        -not (Test-Path -LiteralPath '.snapshot/snapshot.json' -PathType Leaf)) {
        & $python -m backend.import_data
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
    }
    Write-Host "InfinityListBuilder is available at http://127.0.0.1:$Port"
    & $python -m uvicorn backend.api:create_app --factory --host 127.0.0.1 --port $Port
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
