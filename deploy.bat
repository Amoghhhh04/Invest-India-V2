@echo off
npx wrangler whoami >nul 2>&1
if errorlevel 1 (
  echo Logging in to Cloudflare...
  npx wrangler login
)
npx wrangler deploy
