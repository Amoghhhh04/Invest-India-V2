$ErrorActionPreference = "Stop"
npx wrangler whoami | Out-Null
if ($LASTEXITCODE -ne 0) {
  Write-Host "Logging in to Cloudflare..."
  npx wrangler login
}
npx wrangler deploy
