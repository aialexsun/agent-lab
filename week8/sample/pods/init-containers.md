---
title: Init Containers
---
Regular init containers run sequentially before app containers in a Pod. Each regular init container must complete successfully before the next one starts. App containers start after all regular init containers have finished successfully.
