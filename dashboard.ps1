Set-Location -LiteralPath $PSScriptRoot
$pythonPath = "$HOME\AppData\Roaming\uv\python\cpython-3.11-windows-x86_64-none\python.exe"
if (Test-Path -LiteralPath '.packages') {
    $env:PYTHONPATH = "$PSScriptRoot\.packages"
} else {
    $pythonPath = 'python'
}
& $pythonPath -m streamlit run app.py --global.developmentMode false --server.address 127.0.0.1 --server.port 8517 --server.fileWatcherType none
