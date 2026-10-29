$ErrorActionPreference = "Stop"
$EatHome = Resolve-Path (Join-Path $PSScriptRoot "..\..\eat-antigravity")
& "$EatHome\scripts\run_py.cmd" "..\gemini-workspace\eat\eval.py" @args
exit $LASTEXITCODE
