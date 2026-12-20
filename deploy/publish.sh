#!/usr/bin/env bash
# Build the site and copy it to AWS. Usage: deploy/publish.sh [stack-name]
set -euo pipefail
cd "$(dirname "$0")/.."
STACK="${1:-quantum-standards-zoo}"; export AWS_DEFAULT_REGION=us-east-1
out() { aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
BUCKET=$(out BucketName); DIST=$(out DistributionId); URL=$(out SiteUrl)
[ -n "$BUCKET" ] && [ "$BUCKET" != None ] || { echo "Stack $STACK has no bucket output"; exit 1; }
python3 build.py "$URL" --api-form
aws s3 sync dist "s3://$BUCKET" --delete --cache-control "public,max-age=300"
aws cloudfront create-invalidation --distribution-id "$DIST" --paths '/*' >/dev/null
echo "Published to $URL"
