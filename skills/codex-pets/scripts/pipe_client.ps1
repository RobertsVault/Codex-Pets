# Windows message-mode pipe client for Python 3.12 HMAC-SHA256 authentication.
# A missing endpoint may use the cold path. Once connected, never retry a command.
function Read-PetMessage($Pipe,[int]$Limit=8192){
    $output=[IO.MemoryStream]::new()
    try{
        do{
            $buffer=[byte[]]::new($Limit+1)
            $read=$Pipe.ReadAsync($buffer,0,$buffer.Length)
            if(-not $read.Wait(12000)){throw 'Pet pipe read timed out.'}
            $count=$read.Result
            if($count -eq 0){throw 'Pet pipe closed.'}
            $output.Write($buffer,0,$count)
            if($output.Length -gt $Limit){throw 'Pet pipe reply too large.'}
        }while(-not $Pipe.IsMessageComplete)
        return ,$output.ToArray()
    }finally{$output.Dispose()}
}
function Write-PetMessage($Pipe,[byte[]]$Bytes){
    $write=$Pipe.WriteAsync($Bytes,0,$Bytes.Length)
    if(-not $write.Wait(2000)){throw 'Pet pipe write timed out.'}
    [void]$write.GetAwaiter().GetResult()
}
function Get-PetMac([byte[]]$Key,[byte[]]$Message){
    $mac=[Security.Cryptography.HMACSHA256]::new($Key)
    try{return ,([Text.Encoding]::ASCII.GetBytes('{sha256}')+$mac.ComputeHash($Message))}
    finally{$mac.Dispose()}
}
function Send-PetRequest([string]$Name,[string]$KeyPath,$Request){
    if(-not (Test-Path -LiteralPath $KeyPath -PathType Leaf)){return $null}
    $key=[IO.File]::ReadAllBytes($KeyPath)
    if($key.Length -ne 32){throw 'Invalid pet control key.'}
    $pipe=[IO.Pipes.NamedPipeClientStream]::new('.', $Name,[IO.Pipes.PipeDirection]::InOut,[IO.Pipes.PipeOptions]::Asynchronous)
    try{
        try{$pipe.Connect(80)}catch [TimeoutException]{return $null}catch [IO.IOException]{return $null}
        $pipe.ReadMode=[IO.Pipes.PipeTransmissionMode]::Message
        $challenge=Read-PetMessage $pipe 256
        $prefix=[Text.Encoding]::ASCII.GetBytes('#CHALLENGE#{sha256}')
        if($challenge.Length -ne ($prefix.Length+40) -or [Convert]::ToBase64String($challenge[0..($prefix.Length-1)]) -ne [Convert]::ToBase64String($prefix)){
            throw 'Unsupported pet pipe authentication.'
        }
        Write-PetMessage $pipe (Get-PetMac $key $challenge[11..($challenge.Length-1)])
        if([Text.Encoding]::ASCII.GetString((Read-PetMessage $pipe 256)) -ne '#WELCOME#'){throw 'Pet authentication rejected.'}
        $random=[byte[]]::new(40);$rng=[Security.Cryptography.RandomNumberGenerator]::Create()
        try{$rng.GetBytes($random)}finally{$rng.Dispose()}
        $message=[Text.Encoding]::ASCII.GetBytes('{sha256}')+$random
        Write-PetMessage $pipe ([Text.Encoding]::ASCII.GetBytes('#CHALLENGE#')+$message)
        $reply=Read-PetMessage $pipe 256
        $expected=Get-PetMac $key $message
        if($reply.Length -ne $expected.Length){throw 'Pet server authentication failed.'}
        $different=0
        for($i=0;$i -lt $reply.Length;$i++){$different=$different -bor ($reply[$i] -bxor $expected[$i])}
        if($different -ne 0){throw 'Pet server authentication failed.'}
        Write-PetMessage $pipe ([Text.Encoding]::ASCII.GetBytes('#WELCOME#'))
        $bytes=[Text.Encoding]::UTF8.GetBytes(($Request | ConvertTo-Json -Compress -Depth 5))
        if($bytes.Length -gt 8192){throw 'Pet request too large.'}
        Write-PetMessage $pipe $bytes
        return [Text.Encoding]::UTF8.GetString((Read-PetMessage $pipe))
    }finally{$pipe.Dispose()}
}
