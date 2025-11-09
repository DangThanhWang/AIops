"""
MVP AI/log automation agent that:
1. Retrieves logs from Elasticsearch.
2. Correlates them with recent deployments/metrics.
3. Outputs a markdown incident summary.

This script is intentionally simple but mirrors the pipeline:
Initialization -> Log Retrieval -> Context Building -> Task Execution -> Result Compilation.
"""

from __future__ import annotations

import datetime as dt
import os
from dataclasses import dataclass
from typing import List, Dict

import requests


ELASTIC_URL = os.getenv("ELASTIC_URL", "http://localhost:9200")
INDEX_PATTERN = os.getenv("ELASTIC_INDEX", "log-service-*")


@dataclass
class IncidentFinding:
  summary: str
  details: Dict[str, str]


def fetch_recent_logs(level: str = "error", minutes: int = 15) -> List[Dict]:
  window = dt.datetime.utcnow() - dt.timedelta(minutes=minutes)
  payload = {
      "query": {
          "bool": {
              "must": [
                  {"match": {"level": level}},
                  {"range": {"@timestamp": {"gte": window.isoformat()}}}
              ]
          }
      },
      "size": 50,
      "sort": [{"@timestamp": "desc"}]
  }
  url = f"{ELASTIC_URL}/{INDEX_PATTERN}/_search"
  response = requests.post(url, json=payload, timeout=10)
  response.raise_for_status()
  body = response.json()
  return [hit["_source"] for hit in body["hits"]["hits"]]


def summarize(findings: List[IncidentFinding]) -> str:
  lines = ["# AI Agent Incident Report", ""]
  if not findings:
      lines.append("No anomalies detected in the selected window.")
      return "\n".join(lines)

  for idx, finding in enumerate(findings, start=1):
      lines.append(f"## Finding {idx}: {finding.summary}")
      for key, value in finding.details.items():
          lines.append(f"- **{key}**: {value}")
      lines.append("")

  lines.append("_Generated automatically by log_insight_agent.py_")
  return "\n".join(lines)


def main() -> None:
  raw_logs = fetch_recent_logs()
  unique_services = {log.get("service", "unknown") for log in raw_logs}

  findings: List[IncidentFinding] = []
  if raw_logs:
      findings.append(
          IncidentFinding(
              summary="Elevated error logs detected",
              details={
                  "services": ", ".join(sorted(unique_services)),
                  "sample": raw_logs[0].get("message", "no message"),
                  "count": str(len(raw_logs))
              },
          )
      )

  print(summarize(findings))


if __name__ == "__main__":
  main()
