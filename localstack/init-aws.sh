#!/bin/bash
set -e

echo "========================================"
echo "  Seeding LocalStack with test data"
echo "========================================"

export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1
ENDPOINT="http://localhost:4566"
AWS="aws --endpoint-url=$ENDPOINT --region us-east-1"

# ─────────────────────────────────────────
# S3 BUCKETS
# ─────────────────────────────────────────
echo ""
echo "📦 Creating S3 buckets..."

# 1. Secure, encrypted, private (PASS all S3 checks)
$AWS s3 mb s3://secure-app-bucket-prod
$AWS s3api put-bucket-encryption \
  --bucket secure-app-bucket-prod \
  --server-side-encryption-configuration '{
    "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]
  }'

# 2. Encrypted, private (PASS)
$AWS s3 mb s3://company-logs-archive
$AWS s3api put-bucket-encryption \
  --bucket company-logs-archive \
  --server-side-encryption-configuration '{
    "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]
  }'

# 3. Public, no encryption (FAIL: public access + no encryption)
$AWS s3 mb s3://public-assets-website
$AWS s3api put-bucket-acl --bucket public-assets-website --acl public-read

# 4. Private but no encryption (FAIL: no encryption)
$AWS s3 mb s3://internal-data-backup

echo "✅ S3 buckets created"

# ─────────────────────────────────────────
# VPC + SECURITY GROUPS
# ─────────────────────────────────────────
echo ""
echo "🔒 Creating VPC and security groups..."

VPC_ID=$($AWS ec2 create-vpc --cidr-block 10.0.0.0/16 --query 'Vpc.VpcId' --output text)
SUBNET_ID=$($AWS ec2 create-subnet \
  --vpc-id $VPC_ID \
  --cidr-block 10.0.1.0/24 \
  --query 'Subnet.SubnetId' --output text)

# Strict SG — only HTTPS from internal (PASS)
SG_STRICT=$($AWS ec2 create-security-group \
  --group-name "sg-strict-production" \
  --description "Strict production SG - internal HTTPS only" \
  --vpc-id $VPC_ID \
  --query 'GroupId' --output text)

$AWS ec2 authorize-security-group-ingress \
  --group-id $SG_STRICT \
  --protocol tcp --port 443 --cidr 10.0.0.0/8

# Open SG — SSH + RDP to 0.0.0.0/0 (FAIL CIS 5.2)
SG_OPEN=$($AWS ec2 create-security-group \
  --group-name "sg-open-ssh-rdp" \
  --description "Insecure - open SSH and RDP to world" \
  --vpc-id $VPC_ID \
  --query 'GroupId' --output text)

$AWS ec2 authorize-security-group-ingress \
  --group-id $SG_OPEN --protocol tcp --port 22 --cidr 0.0.0.0/0
$AWS ec2 authorize-security-group-ingress \
  --group-id $SG_OPEN --protocol tcp --port 3389 --cidr 0.0.0.0/0

echo "✅ Security groups created: $SG_STRICT (strict), $SG_OPEN (open)"

# ─────────────────────────────────────────
# EC2 INSTANCES
# ─────────────────────────────────────────
echo ""
echo "💻 Launching EC2 instances..."

$AWS ec2 run-instances \
  --image-id ami-0c02fb55956c7d316 \
  --instance-type t2.micro \
  --subnet-id $SUBNET_ID \
  --security-group-ids $SG_STRICT \
  --count 1 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=prod-web-server}]' \
  --query 'Instances[0].InstanceId' --output text

$AWS ec2 run-instances \
  --image-id ami-0c02fb55956c7d316 \
  --instance-type t3.small \
  --subnet-id $SUBNET_ID \
  --security-group-ids $SG_OPEN \
  --count 1 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=dev-bastion-host}]' \
  --query 'Instances[0].InstanceId' --output text

$AWS ec2 run-instances \
  --image-id ami-0c02fb55956c7d316 \
  --instance-type t2.medium \
  --subnet-id $SUBNET_ID \
  --security-group-ids $SG_STRICT \
  --count 1 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=api-backend-server}]' \
  --query 'Instances[0].InstanceId' --output text

echo "✅ EC2 instances launched"

# ─────────────────────────────────────────
# CLOUDTRAIL
# ─────────────────────────────────────────
echo ""
echo "☁️  Configuring CloudTrail..."

$AWS s3 mb s3://cloudtrail-logs-bucket 2>/dev/null || true

$AWS cloudtrail create-trail \
  --name main-audit-trail \
  --s3-bucket-name cloudtrail-logs-bucket \
  --is-multi-region-trail 2>/dev/null || true

$AWS cloudtrail start-logging --name main-audit-trail 2>/dev/null || true

echo "✅ CloudTrail configured"

# ─────────────────────────────────────────
# IAM PASSWORD POLICY
# ─────────────────────────────────────────
echo ""
echo "🔑 Setting IAM password policy..."

$AWS iam update-account-password-policy \
  --minimum-password-length 14 \
  --require-symbols \
  --require-numbers \
  --require-uppercase-characters \
  --require-lowercase-characters \
  --allow-users-to-change-password \
  --max-password-age 90 \
  --password-reuse-prevention 24 2>/dev/null || echo "⚠️  IAM password policy skipped (LocalStack limitation)"

echo ""
echo "========================================"
echo "  ✅ LocalStack seeding complete!"
echo "========================================"
