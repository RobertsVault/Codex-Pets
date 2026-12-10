param([ValidateSet('mikan','doubao','enable-hooks','disable-hooks','panel')][string]$Mode='panel',[ValidateSet('codex','workbuddy')][string]$HostName='codex')
$ErrorActionPreference='Stop'
$python=if($env:CODEX_PETS_PYTHON){$env:CODEX_PETS_PYTHON}else{(Get-Command python.exe -ErrorAction Stop).Source}
& $python -c "import tkinter;from PIL import Image"
if($LASTEXITCODE -ne 0){throw 'Use an isolated Python environment with requirements.txt installed. No software is installed by this launcher.'}
$options=@('--host',$HostName)
if($Mode -eq 'panel'){$options=@('--launcher')}
elseif($Mode -in @('enable-hooks','disable-hooks')){$options+=@('--configure-hooks',$(if($Mode -eq 'enable-hooks'){'enable'}else{'disable'}))}
else{$options+=@('--pet',$Mode)}
& $python (Join-Path $PSScriptRoot 'desktop/app.py') @options
exit $LASTEXITCODE
