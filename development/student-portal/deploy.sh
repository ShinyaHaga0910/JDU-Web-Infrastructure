#!/usr/bin/env bash
set -euo pipefail
export AWS_PAGER=
site_dir=$1
: "${PORTAL_BUCKET:?}" "${DISTRIBUTION_ID:?}" "${PORTAL_URL:?}"
expected=$(sed -n 's/^<meta name="source-revision" content="\([a-f0-9]\{40\}\)">$/\1/p' "$site_dir/index.html")
[[ "$expected" =~ ^[a-f0-9]{40}$ ]]
aws s3 sync "$site_dir/assets" "s3://$PORTAL_BUCKET/assets" \
  --cache-control 'public,max-age=60,s-maxage=300' --only-show-errors
aws s3 sync "$site_dir" "s3://$PORTAL_BUCKET" \
  --cache-control 'public,max-age=60,s-maxage=300' --delete --only-show-errors
invalidation=$(aws cloudfront create-invalidation --distribution-id "$DISTRIBUTION_ID" \
  --paths '/*' --query 'Invalidation.Id' --output text)
aws cloudfront wait invalidation-completed --distribution-id "$DISTRIBUTION_ID" --id "$invalidation"
for path in / /uz-p0.html /ru-m0.html; do
  page=$(curl --fail --silent --show-error --retry 3 "$PORTAL_URL$path")
  grep -Fq "<meta name=\"source-revision\" content=\"$expected\">" <<< "$page"
done
printf 'Published %s at %s\n' "$expected" "$PORTAL_URL"

