param(
    [Parameter(Mandatory=$true)][ValidateSet('codex','workbuddy')][string]$HostName,
    [string]$Utterance,
    [ValidateSet('doubao','mikan','both')][string]$Pet,
    [string]$BatchJson,
    [ValidateSet('show','hide','status','cancel','exit','chat','forget','sound_on','sound_off','petting','eating','ball','begging','roll','run','trot','sleep')][string]$Command,
    [string]$ConversationId,
    [switch]$ContinueConversation,
    [switch]$ColdPath,
    [string]$Executable=$env:CODEX_PETS_EXE
)
$ErrorActionPreference='Stop'
if($BatchJson){
    if($Command -or $Pet -or $Utterance -or $ContinueConversation){throw 'Batch cannot mix single commands.'}
    $items=@()
    foreach($item in (ConvertFrom-Json -InputObject $BatchJson)){
        if(@($item.PSObject.Properties | Where-Object {$_.Name -notin @('pet','command')}).Count){throw 'Invalid batch fields.'}
        $items+=@{pet=$item.pet;command=$item.command}
    }
    $payload=@{batch=$items}
}elseif($Pet -eq 'both'){
    if(-not $Command -or $Utterance -or $ContinueConversation -or $Command -in @('chat','forget')){throw 'Batch requires a desktop command.'}
    $payload=@{batch=@(@{pet='doubao';command=$Command},@{pet='mikan';command=$Command})}
}elseif($Command){
    if($Utterance){throw 'Use either a structured intent or a legacy utterance.'}
    $intent=@{command=$Command}
    if($Pet){$intent.pet=$Pet}
    if($ConversationId){$intent.conversation=$ConversationId}
    if($ContinueConversation){$intent['continue']=$true}
    $payload=@{intent=$intent}
}else{
    if(-not $Utterance){throw 'A command or utterance is required.'}
    $payload=@{utterance=$Utterance}
}
if(-not $Executable){
    $bundled=Join-Path $PSScriptRoot '../../../CodexPets.exe'
    if(Test-Path -LiteralPath $bundled){$Executable=$bundled}
    else{
        $localConfig=Join-Path $PSScriptRoot '../runtime.local.json'
        if(Test-Path -LiteralPath $localConfig){$Executable=(Get-Content -LiteralPath $localConfig -Raw | ConvertFrom-Json).executable}
    }
}
if(-not $Executable -or -not (Test-Path -LiteralPath $Executable -PathType Leaf)){throw 'Install Codex Pets and configure this skill executable path.'}
if($Command -and $Pet -ne 'both' -and $Command -notin @('chat','forget') -and -not $ColdPath){
    if($ConversationId -and $ConversationId -notmatch '^[0-9a-f]{32}$'){throw 'Invalid conversation token.'}
    $data=$env:CODEX_PETS_DATA
    if(-not $data){$data=Join-Path $env:LOCALAPPDATA $(if($HostName -eq 'codex'){'CodexPets'}else{'CodexPetsWorkBuddy'})}
    $data=[IO.Path]::GetFullPath($data).TrimEnd('\')
    $hash=[Security.Cryptography.SHA256]::Create()
    try{
        $targetPet=$Pet
        if(-not $targetPet -and $ContinueConversation -and $ConversationId){
            $tokenHash=([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($ConversationId)))).Replace('-','').ToLowerInvariant()
            $lease=Join-Path $data "conversations\$HostName\$tokenHash.json"
            if((Test-Path -LiteralPath $lease) -and (Get-Item -LiteralPath $lease).Length -le 1024){
                $targetPet=(Get-Content -LiteralPath $lease -Raw | ConvertFrom-Json).pet
            }
        }
        if($targetPet -in @('doubao','mikan')){
            $namespace=''
            if($env:CODEX_PETS_TEST_NAMESPACE){
                if($env:CODEX_PETS_TEST_NAMESPACE -notmatch '^[0-9a-f]{32}$'){throw 'Invalid test namespace.'}
                $namespace='test_'+$env:CODEX_PETS_TEST_NAMESPACE+'_'
            }
            $identity=$data+'|'+$HostName+'|'+$namespace
            $digest=([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($identity)))).Replace('-','').ToLowerInvariant().Substring(0,24)
            . (Join-Path $PSScriptRoot 'pipe_client.ps1')
            $reply=Send-PetRequest -Name ('CodexPets-'+$digest+'-'+$targetPet) -KeyPath (Join-Path $data 'control.key') -Request @{request=$payload;id=[Guid]::NewGuid().ToString('N')}
            if($null -ne $reply){Write-Output $reply;return}
        }
    }finally{$hash.Dispose()}
}
$tempRoot=Join-Path ([IO.Path]::GetTempPath()) ('codex-pets-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tempRoot | Out-Null
try{
    $request=Join-Path $tempRoot 'request.json';$result=Join-Path $tempRoot 'result.json'
    $payload | ConvertTo-Json -Compress -Depth 5 | Set-Content -LiteralPath $request -Encoding UTF8
    # Request text stays in a data file, never in executable command text.
    $arguments=@('--host',$HostName,'--control-request',('"'+$request+'"'),'--control-result',('"'+$result+'"'),'--quiet')
    $process=Start-Process -FilePath $Executable -ArgumentList $arguments -PassThru -WindowStyle Hidden
    if(-not $process.WaitForExit(35000)){$process.Kill();throw 'Pet control timed out.'}
    if(-not (Test-Path -LiteralPath $result)){throw 'No acknowledgement from pet control.'}
    Get-Content -LiteralPath $result -Raw
}finally{
    foreach($file in @('request.json','result.json')){
        $target=Join-Path $tempRoot $file
        if(Test-Path -LiteralPath $target){Remove-Item -LiteralPath $target -Force}
    }
    Remove-Item -LiteralPath $tempRoot -Force
}
