# AIOps Kind Demo (Option 2)

This folder gives you a ready-to-extend scaffold for the “option 2” idea we discussed: a local AIOps playground that uses a Node.js log-emitting microservice, Kind (local Kubernetes), Prometheus/Grafana for monitoring, an ELK stack for logging, and a lightweight AI agent that reasons over Elasticsearch data.

## Folder Layout

| Path | Purpose |
| --- | --- |
| `apps/log-service` | Sample Node.js microservice that emits structured logs and exposes `/synthetic-traffic` + `/ingest` so you can drive load. |
| `ci/Jenkinsfile` | Jenkins pipeline skeleton: build container → scan with Trivy → deploy into Kind. |
| `k8s/log-service.yaml` | Namespace, Deployment, and Service manifests for the microservice. |
| `monitoring/prometheus` | Prometheus config + starter alert rules. |
| `monitoring/grafana` | Datasource + dashboard provisioning for Grafana. |
| `logging/elk` | Docker Compose + Logstash pipeline + Filebeat sample to collect structured logs. |
| `agent/log_insight_agent.py` | Minimal Python agent that queries Elasticsearch and produces a Markdown report. |

## Step-by-Step Getting Started

1. **Prerequisites**
   - Docker + Kind installed locally.
   - kubectl, Trivy, Jenkins (or Jenkins agent) available.
   - Node.js 20+ if you want to run the service without containers.

2. **Bootstrap Kind cluster**
   ```powershell
   kind create cluster --name aiops-demo
   ```

3. **Build and load the microservice image**
   ```powershell
   cd apps/log-service
   npm install
   docker build -t log-stream-service:latest .
   kind load docker-image log-stream-service:latest --name aiops-demo
   ```

4. **Deploy to Kind**
   ```powershell
   kubectl apply -f k8s/log-service.yaml
   kubectl -n aiops-demo port-forward svc/log-service 8080:80
   ```

5. **Drive log traffic**
   ```bash
   curl -XPOST http://localhost:8080/ingest -H "Content-Type: application/json" \
     -d '{"service":"checkout","level":"error","message":"payment timeout"}'
   ```

6. **Observability stack**
   - Start Prometheus/Grafana however you prefer (e.g., docker-compose or Helm). Drop `monitoring/prometheus/prometheus.yml` and `monitoring/grafana/...` into the containers or ConfigMaps.
   - Configure Grafana to mount the provisioning files so the dashboard appears automatically.

7. **Logging stack**
   ```powershell
   cd logging/elk
   docker compose up -d
   ```
   - Run Filebeat/Fluent Bit on your host or inside the Kind node to ship `/var/log/containers/log-service*.log` to Logstash (`5044`).

8. **AI Agent**
   ```powershell
   cd agent
   pip install -r ../requirements.txt  # create if needed
   ELASTIC_URL=http://localhost:9200 python log_insight_agent.py
   ```
   The script walks through Initialization → Log Retrieval → Context Building → Report, matching the process you described.

## How This Maps to the Proposal

- **CI/CD:** The Jenkinsfile includes build, security scan, and Kind deploy stages. You can extend it with unit tests, SBOM, approval gates, etc.
- **Monitoring:** Prometheus config scrapes Kubernetes nodes and the service; Grafana dashboard visualizes latency, throughput, and error rate with annotations for incidents.
- **Logging:** ELK stack collects structured JSON logs from the service via Logstash and makes them queryable in Kibana.
- **AI Agent:** `log_insight_agent.py` is the first milestone. It queries Elasticsearch, creates contextual findings, and outputs Markdown. You can plug the results into Slack/email or ask the agent to trigger the mitigation checklist you outlined.
- **Extensibility:** Add more microservices, exporters, or advanced ML (e.g., anomaly detection before the summary step). Because everything is local, you can iterate quickly before mirroring it to a cloud environment.

## Next Milestones

1. Flesh out the Jenkins pipeline with automated tests and Terraform that provisions the Kind cluster (or EKS if you later move to AWS).
2. Add synthetic metrics/exporters (e.g., instrument the Node app with Prometheus client to expose request histograms).
3. Ship container logs via Filebeat DaemonSet in Kind for a realistic flow.
4. Replace the Python agent logic with a LangChain/CrewAI workflow so you can codify the multi-step reasoning/mitigation process described in your plan.
5. Document demo scenarios (deployment failure, spike in error logs, auto-generated insight) for presentations or grading.
