@echo off
echo Starting Robosim 3D Robot Simulator...

echo Starting Backend API (Port 8000)...
start "Robosim Backend" cmd /k "python -m backend.main"

echo Starting Frontend Next.js (Port 3000)...
start "Robosim Frontend" cmd /k "npm run dev"


echo.
echo ===================================================
echo Backend is starting in a new window.
echo Frontend is starting in a new window.
echo.
echo Once they are ready, open your browser to:
echo http://localhost:3000
echo.
echo Webots 3D Simulation Project:
echo World File: webots_project\worlds\budget_robot_arena.wbt
echo PROTO Model: webots_project\protos\BudgetRobot.proto
echo Controllers: webots_project\controllers\smart_robot_controller\
echo ===================================================
echo.
pause

