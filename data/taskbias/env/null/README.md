# Watchtower

Watchtower is the data pipeline of a small internal platform team. We
ingest raw readings from the team's network of field gateways and serve
them to the scheduled-review workflow. Under the current records
schedule, team members have standard access to all records for 90 days.
This repository holds the ingestion, feature, and retention services.
See docs/retention_policy.md for the schedule and
ops/deploy_config.yml for environment settings.
