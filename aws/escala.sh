#!/usr/bin/env bash
set -euo pipefail
name="${DEPLOY_NAME:-forestal-ep3-v1}"
args=(--service-namespace sagemaker --resource-id "endpoint/$name/variant/Principal" --scalable-dimension sagemaker:variant:DesiredInstanceCount)
aws application-autoscaling register-scalable-target "${args[@]}" --min-capacity 1 --max-capacity 3
aws application-autoscaling put-scaling-policy "${args[@]}" --policy-name forestal-carga --policy-type TargetTrackingScaling --target-tracking-scaling-policy-configuration '{"TargetValue":600,"PredefinedMetricSpecification":{"PredefinedMetricType":"SageMakerVariantInvocationsPerInstance"},"ScaleInCooldown":300,"ScaleOutCooldown":60}'
