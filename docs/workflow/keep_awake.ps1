# Windows half of keep_awake.py. Only the controlling pipe can renew this
# request. EOF (including loss of the WSL owner) releases the handle.
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;

public static class VortexPower {
    // REASON_CONTEXT with POWER_REQUEST_CONTEXT_SIMPLE_STRING.
    [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode, Size=32)]
    public struct Reason {
        public uint Version, Flags;
        public string Text;
    }
    [StructLayout(LayoutKind.Sequential)]
    public struct Status {
        public byte ACLineStatus, BatteryFlag, BatteryLifePercent, SystemStatusFlag;
        public uint BatteryLifeTime, BatteryFullLifeTime;
    }
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern SafeFileHandle PowerCreateRequest(ref Reason context);
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern bool PowerSetRequest(SafeFileHandle handle, int type);
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern bool PowerClearRequest(SafeFileHandle handle, int type);
    [DllImport("kernel32.dll")]
    public static extern bool GetSystemPowerStatus(out Status status);
    [DllImport("powrprof.dll")]
    public static extern int CallNtPowerInformation(int level, IntPtr input,
        int inputSize, out uint output, int outputSize);
}
'@

$systemRequired = 1  # PowerRequestSystemRequired only. Let the display sleep.
$reason = New-Object VortexPower+Reason
$reason.Flags = 1
$reason.Text = 'Navier-Stokes vortex lab - active WSL project work'
$request = $null

function Close-LabRequest($handle) {
    if ($null -ne $handle) {
        try {
            if (-not [VortexPower]::PowerClearRequest($handle, $systemRequired)) {
                throw 'PowerClearRequest failed'
            }
        } finally {
            $handle.Dispose()
        }
    }
}

# Keep the final deadline on the host. If WSL is paused its monotonic
# clock can stop, and the pipe can stay open even though renewals stop.
$reader = [IO.StreamReader]::new([Console]::OpenStandardInput())
$clock = [Diagnostics.Stopwatch]::StartNew()
$durationMs = 10000
try {
    while ($true) {
        $left = $durationMs - $clock.ElapsedMilliseconds
        if ($left -le 0) { break }
        $line = $reader.ReadLineAsync()
        if (-not $line.Wait([int]$left) -or $null -eq $line.Result) { break }
        if ($line.Result -match '^start ([0-9]{1,5})$') {
            $seconds = [int]$Matches[1]
            if ($seconds -lt 1 -or $seconds -gt 14400) { throw 'Invalid duration' }
            # A manual sleep can cancel a prior request. Acquire a fresh
            # handle before clearing the old one so renewal leaves no gap.
            $new = [VortexPower]::PowerCreateRequest([ref]$reason)
            if ($new.IsInvalid) { throw 'PowerCreateRequest failed' }
            if (-not [VortexPower]::PowerSetRequest($new, $systemRequired)) {
                $new.Dispose()
                throw 'PowerSetRequest failed'
            }
            $prior = $request
            $request = $new
            Close-LabRequest $prior
            $durationMs = 1000 * $seconds
            $clock.Restart()
        } elseif ($null -eq $request -or $line.Result -ne 'status') {
            throw 'Invalid request'
        }
        # SystemExecutionState is a host-wide cross-check, not an owner ID.
        $state = [uint32]0
        $result = [VortexPower]::CallNtPowerInformation(16, [IntPtr]::Zero, 0, [ref]$state, 4)
        if ($result -ne 0 -or ($state -band 1) -eq 0) {
            throw 'Windows did not confirm ES_SYSTEM_REQUIRED'
        }
        $power = New-Object VortexPower+Status
        $source = 'unknown'
        if ([VortexPower]::GetSystemPowerStatus([ref]$power)) {
            if ($power.ACLineStatus -eq 1) { $source = 'AC' }
            if ($power.ACLineStatus -eq 0) { $source = 'battery' }
        }
        $left = [Math]::Ceiling(($durationMs - $clock.ElapsedMilliseconds) / 1000)
        [Console]::WriteLine("active WindowsPID=$PID power=$source system_required=1 remaining_s=$left")
    }
} finally {
    Close-LabRequest $request
}
