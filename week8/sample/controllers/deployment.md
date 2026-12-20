---
title: Deployments
---
To roll back a Deployment to an earlier revision, use kubectl rollout undo deployment/<name>. By default this restores the previous revision. To select a specific revision, supply --to-revision=N, for example kubectl rollout undo deployment/web --to-revision=2. Check available revisions with kubectl rollout history deployment/web. A rollback restores the Pod template.
