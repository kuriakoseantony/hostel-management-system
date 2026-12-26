@echo off
cd /d "%~dp0.."
"hostel_env\Scripts\python.exe" manage.py check_sla_escalations >> sla_escalation_log.txt 2>&1
