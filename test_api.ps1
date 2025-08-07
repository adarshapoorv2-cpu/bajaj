# PowerShell script to test the API endpoints

# Configuration
$baseUrl = "http://localhost:8001"
$apiToken = "hackrx-demo-token"
$filePath = "BAJHLIP23020V012223.pdf"

# Headers for API calls
$headers = @{
    "Authorization" = "Bearer $apiToken"
}

# Test health endpoint
Write-Host "Testing health endpoint..."
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
    Write-Host "✅ Health check successful" -ForegroundColor Green
} catch {
    Write-Host "❌ Health check failed: $_" -ForegroundColor Red
    exit
}

# Upload file
Write-Host "`nUploading file $filePath..."
try {
    $fileBin = [System.IO.File]::ReadAllBytes($filePath)
    $boundary = [System.Guid]::NewGuid().ToString()
    $LF = "`r`n"
    
    $bodyLines = (
        "--$boundary",
        "Content-Disposition: form-data; name=`"files`"; filename=`"$([System.IO.Path]::GetFileName($filePath))`"",
        "Content-Type: application/pdf$LF",
        [System.Text.Encoding]::GetEncoding('iso-8859-1').GetString($fileBin),
        "--$boundary--$LF"
    ) -join $LF
    
    $headers["Content-Type"] = "multipart/form-data; boundary=$boundary"
    
    $uploadResult = Invoke-RestMethod -Uri "$baseUrl/api/v1/upload" -Method Post -Headers $headers -Body $bodyLines
    Write-Host "✅ File upload successful" -ForegroundColor Green
} catch {
    Write-Host "❌ File upload failed: $_" -ForegroundColor Red
    Write-Host "Error details: $($_.Exception.Message)" -ForegroundColor Red
    exit
}

# Test query
$query = "46M, knee surgery, Pune, 3-month policy"
Write-Host "`nTesting query: $query"

# Get the uploaded file name from the upload response if available
$documentRef = if ($uploadResult.uploaded_files) { 
    $uploadResult.uploaded_files[0] 
} else { 
    $filePath 
}

$body = @{
    documents = @($documentRef)
    questions = @($query)
} | ConvertTo-Json

try {
    # Restore the default content-type header for JSON request
    $headers["Content-Type"] = "application/json"
    
    $queryResult = Invoke-RestMethod -Uri "$baseUrl/api/v1/hackrx/run" -Method Post -Headers $headers -Body $body
    Write-Host "✅ Query successful" -ForegroundColor Green
    Write-Host "`nResponse:"
    $queryResult | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ Query failed: $_" -ForegroundColor Red
    Write-Host "Error details: $($_.Exception.Response.Content)" -ForegroundColor Red
}
