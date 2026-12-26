<#
.SYNOPSIS
  Creates the Azure DNS zone and records that point liam.org at GitHub Pages.

.DESCRIPTION
  This script has NOT been run. It needs you to:
    * own (or register) the liam.org domain;
    * be logged in with `az login` to a subscription where you can create resources;
    * after it runs, set the name servers it prints at your domain registrar.

.EXAMPLE
  ./deploy/azure-dns.ps1 -GitHubUser yourname -WhatIf
  ./deploy/azure-dns.ps1 -GitHubUser yourname
#>
[CmdletBinding(SupportsShouldProcess)]
param(
  [Parameter(Mandatory)] [string] $GitHubUser,
  [string] $Zone = "liam.org",
  [string] $ResourceGroup = "rg-liam-org",
  [string] $Location = "uksouth"
)
$ErrorActionPreference = "Stop"

# GitHub Pages apex IPs: https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site
$PagesIPv4 = "185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"
$PagesIPv6 = "2606:50c0:8000::153", "2606:50c0:8001::153", "2606:50c0:8002::153", "2606:50c0:8003::153"

function Invoke-Az { param([string[]] $AzArgs)
  $cmd = "az $($AzArgs -join ' ')"
  if ($WhatIfPreference) { Write-Host "What if: $cmd"; return }
  & az @AzArgs
  if ($LASTEXITCODE) { throw "failed: $cmd" }
}

Invoke-Az @("group", "create", "-n", $ResourceGroup, "-l", $Location, "-o", "none")
Invoke-Az @("network", "dns", "zone", "create", "-g", $ResourceGroup, "-n", $Zone, "-o", "none")

foreach ($ip in $PagesIPv4) {
  Invoke-Az @("network", "dns", "record-set", "a", "add-record", "-g", $ResourceGroup, "-z", $Zone, "-n", "@", "-a", $ip, "-o", "none")
}
foreach ($ip in $PagesIPv6) {
  Invoke-Az @("network", "dns", "record-set", "aaaa", "add-record", "-g", $ResourceGroup, "-z", $Zone, "-n", "@", "-a", $ip, "-o", "none")
}
Invoke-Az @("network", "dns", "record-set", "cname", "set-record", "-g", $ResourceGroup, "-z", $Zone, "-n", "www", "-c", "$GitHubUser.github.io", "-o", "none")

if (-not $WhatIfPreference) {
  Write-Host "Set these name servers at your registrar for ${Zone}:"
  az network dns zone show -g $ResourceGroup -n $Zone --query nameServers -o tsv
}
