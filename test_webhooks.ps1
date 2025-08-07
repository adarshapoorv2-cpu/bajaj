# PowerShell script to test webhook functionality

# Configuration
$baseUrl = "http://localhost:8001"
$apiToken = "hackrx-demo-token"

# Headers for API calls
$headers = @{
    "Authorization" = "Bearer $apiToken"
    "Content-Type" = "application/json"
}

# Test webhook registration
Write-Host "`n1. Testing webhook registration..."
try {
    # Get a new webhook URL from webhook.site (this will open your browser)
    Start-Process "https://webhook.site"
    Write-Host "https://webhook.site/d2083960-a469-4992-8c3f-4083bcf8ff17" -ForegroundColor Yellow
    $webhookUrl = Read-Host
    
    $webhookData = @{
        url = $webhookUrl
        events = @("document_uploaded", "query_processed")
        description = "Test webhook for notifications"
    } | ConvertTo-Json

    $registerResult = Invoke-RestMethod -Uri "$baseUrl/api/v1/webhooks/register" -Method Post -Headers $headers -Body $webhookData
    Write-Host "✅ Webhook registration successful" -ForegroundColor Green
    Write-Host "Webhook ID: $($registerResult.webhook_id)" -ForegroundColor Cyan
    $webhookId = $registerResult.webhook_id
} catch {
    Write-Host "❌ Webhook registration failed: $_" -ForegroundColor Red
    Write-Host "Error details: $($_.Exception.Response.Content)" -ForegroundColor Red
    exit
}

# List registered webhooks
Write-Host "`n2. Listing registered webhooks..."
try {
    $webhooks = Invoke-RestMethod -Uri "$baseUrl/api/v1/webhooks" -Method Get -Headers $headers
    Write-Host "✅ Webhooks retrieved successfully" -ForegroundColor Green
    Write-Host "Registered webhooks:" -ForegroundColor Cyan
    $webhooks.webhooks | ConvertTo-Json -Depth 5
} catch {
    Write-Host "❌ Failed to list webhooks: $_" -ForegroundColor Red
    exit
}

# Test webhook
Write-Host "`n3. Testing webhook..."
try {
    $testResult = Invoke-RestMethod -Uri "$baseUrl/api/v1/webhooks/$webhookId/test" -Method Post -Headers $headers
    Write-Host "✅ Test webhook sent successfully" -ForegroundColor Green
    Write-Host "Response status code: $($testResult.status_code)" -ForegroundColor Cyan
} catch {
    Write-Host "❌ Webhook test failed: $_" -ForegroundColor Red
    Write-Host "Error details: $($_.Exception.Response.Content)" -ForegroundColor Red
}

# Optional: Delete webhook
$deleteWebhook = Read-Host "`nDo you want to delete the webhook? (y/n)"
if ($deleteWebhook -eq "y") {
    try {
        $deleteResult = Invoke-RestMethod -Uri "$baseUrl/api/v1/webhooks/$webhookId" -Method Delete -Headers $headers
        Write-Host "✅ Webhook deleted successfully" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to delete webhook: $_" -ForegroundColor Red
    }
}
