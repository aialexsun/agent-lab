---
title: Jobs
---
A Job runs work to completion. The Job field .spec.ttlSecondsAfterFinished enables automatic cleanup after the Job finishes. It sets how many seconds after the Job completes or fails it becomes eligible for deletion. For example, 600 sets a ten-minute time to live. Deleting the Job also cleans up its dependent objects, such as Pods.
