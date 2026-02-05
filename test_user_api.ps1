# Get JWT token
Write-Host "Getting JWT token..." -ForegroundColor Green
$tokenResponse = curl -s -X POST "http://127.0.0.1:8000/api/token/" `
    -H "Content-Type: application/json" `
    -d "{`"username`":`"admin`",`"password`":`"admin123`"}" `
    | ConvertFrom-Json

$token = $tokenResponse.access
Write-Host "Token obtained" -ForegroundColor Green
Write-Host ""

# Test 1: GET /api/users/
Write-Host "Test 1: GET /api/users/" -ForegroundColor Blue
$result = curl -s -X GET "http://127.0.0.1:8000/api/users/" `
    -H "Authorization: Bearer $token" `
    -H "Content-Type: application/json"
Write-Host $result
Write-Host ""

# Test 2: GET /api/users/1/
Write-Host "Test 2: GET /api/users/1/" -ForegroundColor Blue
$user = curl -s -X GET "http://127.0.0.1:8000/api/users/1/" `
    -H "Authorization: Bearer $token" `
    -H "Content-Type: application/json"
Write-Host $user
Write-Host ""
