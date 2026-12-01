#!/usr/bin/env bash
set -euo pipefail
name="${DEPLOY_NAME:-forestal-ep3-v1}"
t0=$(date -u -d '30 minutes ago' +%FT%TZ)
t1=$(date -u +%FT%TZ)
aws sagemaker describe-endpoint --endpoint-name "$name" > evidencia/endpoint-aws.json
aws logs tail "/aws/sagemaker/Endpoints/$name" --since 30m > evidencia/cloudwatch.log
aws cloudwatch get-metric-statistics --namespace AWS/SageMaker --metric-name ModelLatency --dimensions Name=EndpointName,Value="$name" Name=VariantName,Value=Principal --start-time "$t0" --end-time "$t1" --period 60 --extended-statistics p50 p95 p99 > evidencia/latencia-aws-us.json
aws application-autoscaling describe-scaling-activities --service-namespace sagemaker --resource-id "endpoint/$name/variant/Principal" > evidencia/escala-aws.json
