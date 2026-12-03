curl -s -o /dev/null http://127.0.0.1:8765/ 2>/dev/null || { cd /home/claude/reel3d; setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 < /dev/null & sleep 1; }
