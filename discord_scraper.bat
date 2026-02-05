@echo off
echo Discord Member Scraper and Notifier
echo ====================================
echo.
echo Usage:
echo   discord_scraper.bat [command] [options]
echo.
echo Commands:
echo   list-guilds     List guilds accessible by a user token
echo   scrape          Scrape members and send notifications
echo.
echo Examples:
echo   discord_scraper.bat list-guilds --user-token "your_token_here"
echo   discord_scraper.bat scrape --guild-id 123456789 --message "Hello {username}!" --user-token "your_token_here"
echo   discord_scraper.bat scrape --guild-id 123456789 --role-ids 987654321 --target-channel 456789123 --use-threads --message "Check this out {username}!" --user-token "your_token_here"
echo.
echo.

python run_discord_scraper.py %*