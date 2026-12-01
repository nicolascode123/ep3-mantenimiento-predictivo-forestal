#!/usr/bin/env bash
# Ejecutar desde la raíz del repositorio, con AWS CLI v2 y Docker.
set -euo pipefail
: "${ROLE_ARN:?Rol asumible por sagemaker.amazonaws.com}"
export AWS_DEFAULT_REGION="${AWS_DEFAULT_REGION:-us-east-1}"
name="${DEPLOY_NAME:-forestal-ep3-v1}"
repo="${ECR_REPO:-forestal-ep3}"
account=$(aws sts get-caller-identity --query Account --output text)
registry="$account.dkr.ecr.$AWS_DEFAULT_REGION.amazonaws.com"
aws ecr describe-repositories --repository-names "$repo" >/dev/null 2>&1 || aws ecr create-repository --repository-name "$repo" >/dev/null
aws ecr get-login-password | docker login --username AWS --password-stdin "$registry"
docker buildx build --platform linux/amd64 --provenance=false --push -t "$registry/$repo:$name" .
digest=$(aws ecr describe-images --repository-name "$repo" --image-ids imageTag="$name" --query 'imageDetails[0].imageDigest' --output text)
aws sagemaker create-model --model-name "$name" --execution-role-arn "$ROLE_ARN" --primary-container "Image=$registry/$repo@$digest"
aws sagemaker create-endpoint-config --endpoint-config-name "$name" --production-variants "VariantName=Principal,ModelName=$name,InitialInstanceCount=1,InstanceType=ml.m5.large,InitialVariantWeight=1"
aws sagemaker create-endpoint --endpoint-name "$name" --endpoint-config-name "$name"
aws sagemaker wait endpoint-in-service --endpoint-name "$name"
aws sagemaker describe-endpoint --endpoint-name "$name" > evidencia/endpoint-aws.json
