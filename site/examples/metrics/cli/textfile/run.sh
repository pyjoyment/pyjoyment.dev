# The backup, as a job of cron runs it, and its metrics
uv run backup.py /srv/shop/uploads /var/backups/uploads.tar.gz /var/lib/node_exporter/backup.prom
cat /var/lib/node_exporter/backup.prom

# node_exporter with the directory of the files
node_exporter --collector.textfile.directory=/var/lib/node_exporter

# The query of an alert of Prometheus, of no backup for more than a day
#
#   time() - backup_last_success_timestamp_seconds > 26 * 3600
