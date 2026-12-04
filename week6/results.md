# Results

## 1. How does a Deployment perform a rolling update?

A Deployment performs a rolling update by gradually replacing old Pods with new ones, ensuring traffic is handled by a mix of old and new Pods to maintain availability [1]. The update pace is controlled by `maxUnavailable` (default 25%) and `maxSurge` (default 25%) parameters [1]. It supports pausing/resuming rollouts and rolling back to a previous revision if issues arise [1]. The process is triggered by changing the Deployment's Pod template, such as updating container images [2].

- [1] [Managing Workloads > Update strategies](https://kubernetes.io/docs/concepts/workloads/management/#update-strategies) (distance 0.17)
- [2] [Deployments > Updating a Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#updating-a-deployment) (distance 0.19)

## 2. How do I roll back a Deployment to an earlier revision?

To roll back a Deployment to an earlier revision, first check its rollout history using `kubectl rollout history deployment/nginx-deployment` to identify the target revision [3]. Then, use `kubectl rollout undo deployment/nginx-deployment` to revert to the previous revision or specify a particular revision with `--to-revision=2` [2]. This action rolls back only the Pod template, not other changes like scaling [1]. The `--record` flag for tracking change causes is deprecated [3]. Verify the rollback success by checking the Deployment status with `kubectl get deployment` [4].

- [1] [Deployments > Rolling Back a Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment) (distance 0.16)
- [2] [Deployments > Rolling Back a Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment) (distance 0.19)
- [3] [Deployments > Rolling Back a Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment) (distance 0.20)
- [4] [Deployments > Rolling Back a Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment) (distance 0.20)

## 3. What is the difference between a Deployment and a StatefulSet?

A Deployment manages stateless, interchangeable Pods where any Pod can be replaced [2], while a StatefulSet manages stateful Pods with distinct, stable identities and ordered deployment [2]. Deployments do not guarantee stable network IDs or persistent storage [1], whereas StatefulSets ensure stable, unique network identifiers and persistent storage per Pod [2]. StatefulSets also enforce ordered, sequential deployment and scaling, requiring predecessors to be Ready before new Pods are created [3]. Deployments lack these ordered guarantees and are better suited for stateless workloads [1].

- [1] [StatefulSets > Using StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#using-statefulsets) (distance 0.18)
- [2] [Workload Management > Overview](https://kubernetes.io/docs/concepts/workloads/controllers/) (distance 0.22)
- [3] [StatefulSets > Deployment and Scaling Guarantees](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#deployment-and-scaling-guarantees) (distance 0.23)

## 4. When should I use a DaemonSet?

Use a DaemonSet when you need to ensure every node (or a subset) runs a specific Pod, such as for cluster storage daemons, logs collection, or node monitoring [1]. It is ideal for tasks requiring one Pod per node, like running critical node-level services [1]. DaemonSets automatically scale Pods to match node changes and clean up old Pods when nodes are removed [1]. They are also useful for scenarios where Pods must run on all eligible nodes, even if those nodes are temporarily unschedulable [3]. Multiple DaemonSets can handle different hardware configurations with varying resource requests [1].

- [1] [DaemonSet > Overview](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/) (distance 0.22)
- [3] [DaemonSet > How Daemon Pods are scheduled](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/#how-daemon-pods-are-scheduled) (distance 0.25)

## 5. What is the difference between liveness, readiness and startup probes?

Liveness probes check if a container is healthy and restart it if failed [2], while readiness probes determine if a container is ready to accept traffic, removing the pod from services if failed [2]. Startup probes delay other probes until the application starts, ensuring initialization completes before liveness/readiness checks begin [4]. Readiness probes also prevent traffic to pods with unavailable backend services [1]. Liveness probes do not wait for readiness probes to succeed, whereas startup probes are only executed during startup [2].

- [1] [Liveness, Readiness, and Startup Probes > When to use each probe](https://kubernetes.io/docs/concepts/workloads/pods/probes/#when-to-use-each-probe) (distance 0.14)
- [2] [Liveness, Readiness, and Startup Probes > Types of probe](https://kubernetes.io/docs/concepts/workloads/pods/probes/#types-of-probe) (distance 0.14)
- [4] [Liveness, Readiness, and Startup Probes > Types of probe](https://kubernetes.io/docs/concepts/workloads/pods/probes/#types-of-probe) (distance 0.18)

## 6. What happens to the containers when a Pod is terminated?

When a Pod is terminated, the kubelet sends a TERM signal to each container's main process with a grace period, allowing graceful shutdown [2]. Sidecar containers are terminated in reverse order of their definition after main containers complete [1]. If the grace period expires and containers are still running, the kubelet sends a KILL signal to force termination, and the Pod's API object is deleted [3]. Slow termination may trigger forced removal from EndpointSlice objects, preventing the Pod from serving traffic [4].

- [1] [Termination of Pods > Pod shutdown and sidecar containers](https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/#termination-with-sidecars) (distance 0.17)
- [2] [Pod Lifecycle > Termination of Pods](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination) (distance 0.18)
- [3] [Termination of Pods > Pod Termination Flow](https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/#pod-termination-flow) (distance 0.18)
- [4] [Termination of Pods > Pod Termination Flow](https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/#pod-termination-flow) (distance 0.18)

## 7. What time zone does a CronJob use for its schedule?

A CronJob uses the local time zone of the kube-controller-manager if no time zone is specified [1]. You can set the `.spec.timeZone` field to a valid time zone name (e.g., `"Etc/UTC"`) to define the schedule's time zone [1]. The Go standard library's time zone database is used as a fallback if an external database isn't available [1].

- [1] [CronJob > Writing a CronJob spec](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#writing-a-cronjob-spec) (distance 0.15)

## 8. How do I configure an Ingress with TLS certificates?

I don't know based on these documents.


## 9. How much does a managed Kubernetes cluster cost per month?

I don't know based on these documents.


## 10. How do I set up Prometheus to monitor my cluster?

I don't know based on these documents.

