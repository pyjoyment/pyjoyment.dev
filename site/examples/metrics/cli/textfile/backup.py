# /// script
# dependencies = ["Pyjo-Prometheus", "Pyjoyment"]
# ///

import Pyjo.File
import Pyjo.Metrics
import Pyjo.Prometheus

import sys
import tarfile
import time


if len(sys.argv) != 4:
    sys.exit('Usage: backup.py DIRECTORY ARCHIVE.tar.gz METRICS.prom')
directory, archive, output = (Pyjo.File.new(name) for name in sys.argv[1:])

# Prometheus has nothing to scrape once a job has ended, so node_exporter reads its metrics from a file, which has no
# labels of the library nor of the process
metrics = Pyjo.Metrics.new()
prometheus = Pyjo.Prometheus.new(scope_info=False, target_info=False)
metrics.add_reader(prometheus)

meter = metrics.meter('backup')
duration = meter.create_gauge('backup.duration', unit='s', description='Duration of the last backup.')
size = meter.create_gauge('backup.size', unit='By', description='Size of the last archive.')
finished = meter.create_gauge('backup.last_success.timestamp', unit='s', description='Time of the last backup.')

# A backup that fails ends the script here, and the time of the last one, which stays in the file, gets old
start = time.monotonic()
with tarfile.open(archive, 'w:gz') as tar:
    tar.add(directory, arcname=directory.basename())

duration.set(time.monotonic() - start)
size.set(archive.stat().st_size)
finished.set(time.time())

# Renamed in the end, so that node_exporter, which reads *.prom, never reads a half of the file
output.sibling(f'{output.basename()}.tmp').spew(prometheus.render(), 'UTF-8').move_to(output)
