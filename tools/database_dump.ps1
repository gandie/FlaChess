[CmdletBinding(DefaultParameterSetName = "Export")]
param(
    [Parameter(Mandatory = $true, Position = 0, ParameterSetName = "Export")]
    [string] $Export,

    [Parameter(Mandatory = $true, Position = 0, ParameterSetName = "Import")]
    [ValidateScript({ Test-Path -LiteralPath $_ -PathType Leaf })]
    [string] $Import
)

$commonArguments = @(
    "compose",
    "exec",
    "-T",
    "postgres"
)

if ($PSCmdlet.ParameterSetName -eq "Export") {
    $exportPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath(
        $Export
    )
    $exportDirectory = Split-Path -Parent $exportPath

    if ($exportDirectory -and -not (Test-Path -LiteralPath $exportDirectory)) {
        New-Item -ItemType Directory -Path $exportDirectory -Force | Out-Null
    }

    $pgDumpArguments = $commonArguments + @(
        "pg_dump",
        "-U",
        "fla_chess",
        "-d",
        "fla_chess",
        "--format=plain",
        "--no-owner",
        "--no-privileges"
    )

    & docker @pgDumpArguments | Set-Content -LiteralPath $exportPath -Encoding utf8
}
else {
    $psqlArguments = $commonArguments + @(
        "psql",
        "-U",
        "fla_chess",
        "-d",
        "fla_chess",
        "-v",
        "ON_ERROR_STOP=1"
    )

    Get-Content -LiteralPath $Import -Raw | & docker @psqlArguments
}

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
