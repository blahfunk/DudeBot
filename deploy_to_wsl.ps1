# deploy_to_wsl.ps1

# deploy_to_wsl.ps1

$wslDistro = "Ubuntu-26.04"
# Automatically get the absolute home directory of the default WSL user
$wslUser = (wsl -d $wslDistro -e whoami).Trim()
$wslTargetDir = "/home/$wslUser/projects/DudeBot"

# Get current directory in WSL format (e.g., /mnt/c/Users/...)
$winPath = (Get-Location).Path
$wslSourcePath = wsl -d $wslDistro -e wslpath -a $winPath
$wslSourcePath = $wslSourcePath.Trim()

Write-Host "Syncing DudeBot from Windows ($wslSourcePath) to WSL ($($wslDistro):$wslTargetDir)..." -ForegroundColor Cyan

# Ensure target directory exists in WSL
wsl -d $wslDistro -e bash -c "mkdir -p $wslTargetDir"

# Run rsync inside WSL. 
# We exclude *.db to prevent overwriting the live SQLite database in WSL
# We exclude .git/ to save time
$rsyncCommand = "rsync -av --exclude '*.db' --exclude '.git/' '$wslSourcePath/' '$wslTargetDir/'"
wsl -d $wslDistro -e bash -c $rsyncCommand

Write-Host "Building and launching Docker container in WSL..." -ForegroundColor Cyan

# Run docker compose up inside WSL
$dockerCommand = "cd $wslTargetDir && docker compose up -d --build"
wsl -d $wslDistro -e bash -c $dockerCommand

Write-Host "Deployment complete! Showing logs (press Ctrl+C to exit logs):" -ForegroundColor Green
wsl -d $wslDistro -e bash -c "cd $wslTargetDir && docker compose logs -f"
