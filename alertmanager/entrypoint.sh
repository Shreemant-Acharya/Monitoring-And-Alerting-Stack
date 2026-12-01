#!/bin/sh
# Render the config from the template using environment variables,
# so the Slack webhook never has to be committed to Git.
set -e
sed -e "s|__SLACK_WEBHOOK_URL__|${SLACK_WEBHOOK_URL}|g" \
    -e "s|__SLACK_CHANNEL__|${SLACK_CHANNEL}|g" \
    /etc/alertmanager/alertmanager.yml.tmpl > /tmp/alertmanager.yml
exec /bin/alertmanager --config.file=/tmp/alertmanager.yml --storage.path=/alertmanager
