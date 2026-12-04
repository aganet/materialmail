#!/bin/bash
# Point the dev SnappyMail at GreenMail and select a theme (default: MaterialMail).
set -euo pipefail
theme=${1:-MaterialMail@custom}
# 0: list only, 1: message beside the list, 2: message below it
layout=${2:-0}
docker exec materialmail-snappymail sh -c '
  cd /var/lib/snappymail/_data_/_default_
  php -r "
    \$f = \"domains/default.json\"; \$d = json_decode(file_get_contents(\$f), true);
    \$d[\"IMAP\"][\"host\"] = \"greenmail\"; \$d[\"IMAP\"][\"port\"] = 3143; \$d[\"IMAP\"][\"type\"] = 0; \$d[\"IMAP\"][\"shortLogin\"] = true; \$d[\"SMTP\"][\"shortLogin\"] = true;
    \$d[\"SMTP\"][\"host\"] = \"greenmail\"; \$d[\"SMTP\"][\"port\"] = 3025; \$d[\"SMTP\"][\"type\"] = 0; \$d[\"SMTP\"][\"useAuth\"] = true;
    file_put_contents(\$f, json_encode(\$d, JSON_PRETTY_PRINT));
  "
  sed -i "s/^theme = .*/theme = \"'"$theme"'\"/; s/^view_layout = .*/view_layout = '"$layout"'/; s/^popup_identity = .*/popup_identity = Off/" configs/application.ini
  chown -R www-data:www-data domains configs
  rm -rf cache/* 2>/dev/null || true
'
echo "dev SnappyMail: http://127.0.0.1:8899  (alex@example.test / secret, work@work.test / secret), theme $theme"
