#!/bin/sh
mkdir -p /tmp/orthanc_lab
echo "$(date +%H:%M:%S) | NOTIFIED clinic=[$1] record=[$2]" >> /tmp/orthanc_lab/notify.log
