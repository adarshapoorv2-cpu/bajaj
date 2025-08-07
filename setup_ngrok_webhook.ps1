# PowerShell script to set up ngrok and test webhooks
# Start ngrok in background and get the public URL

# Configuration
$baseUrl = "http://localhost:8001"
$apiToken = "hackrx-demo-token"

# Headers for API calls
$headers = @{
    "Authorization" = "Bearer $apiToken"
    "Content-Type" = "application/json"
}

Write-Host "`n1. Starting ngrok..."
try {
    # Start ngrok and get the public URL
    $ngrokProcess = Start-Process ngrok -ArgumentList "http", "8001" -PassThru

    # Wait a moment for ngrok to start
    Start-Sleep -Seconds 5

    # Get ngrok public URL
    $ngrokAPI = Invoke-RestMethod -Uri "http://localhost:4040/api/tunnels"
    $publicUrl = $ngrokAPI.tunnels[0].public_url

    Write-Host "✅ Ngrok started successfully" -ForegroundColor Green
    Write-Host "Public URL: $publicUrl" -ForegroundColor Cyan

    # Register webhook with ngrok URL
    Write-Host "`n2. Registering webhook..."
    $webhookData = @{
        url = "$publicUrl/webhook"  # The endpoint that will receive webhook events
        events = @("document_uploaded", "query_processed")
        description = "Ngrok webhook endpoint"
    } | ConvertTo-Json

    $registerResult = Invoke-RestMethod -Uri "$baseUrl/api/v1/webhooks/register" -Method Post -Headers $headers -Body $webhookData
    Write-Host "✅ Webhook registration successful" -ForegroundColor Green
    Write-Host "Webhook ID: $($registerResult.webhook_id)" -ForegroundColor Cyan
    $webhookId = $registerResult.webhook_id

    # Create a simple webhook receiver
    $receiver = {
        param($req, $res)
        $data = [System.IO.StreamReader]::new($req.InputStream).ReadToEnd()
        Write-Host "`nReceived webhook event:" -ForegroundColor Yellow
        Write-Host $data -ForegroundColor Cyan
        $res.StatusCode = 200
    }

    # Set up a simple HTTP listener
    $listener = New-Object System.Net.HttpListener
    $listener.Prefixes.Add("http://localhost:8002/")
    $listener.Start()
    Write-Host "`n3. Webhook receiver started at http://localhost:8002" -ForegroundColor Green

    # Test the webhook
    Write-Host "`n4. Testing webhook..."
    $testResult = Invoke-RestMethod -Uri "$baseUrl/api/v1/webhooks/$webhookId/test" -Method Post -Headers $headers
    Write-Host "✅ Test webhook sent successfully" -ForegroundColor Green

    Write-Host "`nPress Ctrl+C to stop the webhook receiver..."
    while ($listener.IsListening) {
        $context = $listener.GetContext()
        & $receiver $context.Request $context.Response
        $context.Response.Close()
    }

} catch {
    Write-Host "❌ Error: $_" -ForegroundColor Red
} finally {
    if ($listener) {
        $listener.Stop()
        Write-Host "`nWebhook receiver stopped" -ForegroundColor Yellow
    }
    if ($ngrokProcess) {
        Stop-Process -Id $ngrokProcess.Id -Force
        Write-Host "Ngrok stopped" -ForegroundColor Yellow
    }
}
