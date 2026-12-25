#!/usr/bin/env bash
set -euo pipefail

repo=usehardal/hardal-skills
[[ "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_EVENT_NAME" == push ]] || exit 1
[[ "$GITHUB_REF" == refs/heads/main && "$GITHUB_REF_PROTECTED" == true ]] || exit 1
[[ "$GITHUB_SHA" =~ ^[0-9a-f]{40}$ && "$(git rev-parse HEAD)" == "$GITHUB_SHA" ]] || exit 1

# Require a merged PR even when a maintainer can bypass branch protection.
merged=$(gh api "repos/$repo/commits/$GITHUB_SHA/pulls" --jq \
  '[.[] | select(.base.ref == "main" and .merged_at != null and .merge_commit_sha == "'"$GITHUB_SHA"'")][0] | select(.) | [.number, .head.sha] | @tsv')
read -r pr reviewed <<< "$merged"
[[ "$pr" =~ ^[0-9]+$ && "$reviewed" =~ ^[0-9a-f]{40}$ ]] || exit 1
# Ignore superseded opinions, comments and approvals on older versions.
opinions=$(gh api graphql -F number="$pr" -f query='
  query($number: Int!) {
    repository(owner: "usehardal", name: "hardal-skills") {
      pullRequest(number: $number) {
        reviewDecision
        latestOpinionatedReviews(last: 100, writersOnly: true) {
          nodes { state commit { oid } }
        }
      }
    }
  }' --jq '.data.repository.pullRequest | .reviewDecision as $decision |
    .latestOpinionatedReviews.nodes[] | select(.state == "APPROVED") | $decision + " " + .commit.oid')
[[ $'\n'"$opinions"$'\n' == *$'\n'"APPROVED $reviewed"$'\n'* ]] || exit 1

tag="skills-$GITHUB_SHA"
# Never reuse a tag, including one created manually at a different revision.
tags=$(gh api "repos/$repo/git/matching-refs/tags/$tag" --jq 'length')
[[ "$tags" == 0 ]] || exit 1
head=$(gh api "repos/$repo/commits/main" --jq '.sha')
if [[ "$head" != "$GITHUB_SHA" ]]; then
  echo "Skipping superseded catalog revision"
  exit 0
fi

# gh stages the asset on a draft before making the release public.
gh release create "$tag" "$RUNNER_TEMP/catalog.json" --repo "$repo" \
  --target "$GITHUB_SHA" --latest --title "Skills $GITHUB_SHA" \
  --notes "Read-only guidance at $GITHUB_SHA."
