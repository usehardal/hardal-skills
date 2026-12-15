#!/usr/bin/env bash
set -u

usage() {
  cat <<'USAGE'
Usage: check_setup.sh COLLECTION_HOST [options]

By default, checks public DNS and HTTPS on COLLECTION_HOST.
  --expected-cname TARGET      Compare against the Target from Hardal Setup
  --check-tracker              Check the /tracker.js response
  --site-url HTTPS_URL         Show CSP response headers for the deployed page
  --probe-agent-events         Send one synthetic POST to the collection host
  --tenant-id UUID             Required with --probe-agent-events
  --source-id UUID             Required with --probe-agent-events
  --agent-path PATH            /agent-events (default) or /agent-events/
  -h, --help                   Show this help

Exit status: 0 no failed checks (review WARN and SKIP), 1 check failed,
2 invalid arguments or missing prerequisite.
USAGE
}

usage_error() { printf 'Error: %s\n' "$1" >&2; usage >&2; exit 2; }
pass() { printf 'PASS  %s\n' "$1"; }
warn() { printf 'WARN  %s\n' "$1"; }
skip() { printf 'SKIP  %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1"; failed=1; }

dns_name() {
  local label='[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?'
  local pattern="^${label}(\\.${label})+$"
  [[ ${#1} -le 253 && $1 =~ $pattern && ${1##*.} =~ [a-zA-Z] ]]
}

normalize_dns() {
  printf '%s' "${1%.}" | LC_ALL=C tr '[:upper:]' '[:lower:]'
}

uuid() {
  local pattern='^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
  [[ $1 =~ $pattern && $1 != '00000000-0000-0000-0000-000000000000' ]]
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  '') usage_error 'Provide the collection Host from Hardal Setup.' ;;
esac
host=${1#https://}
host=$(normalize_dns "${host%/}")
dns_name "$host" || usage_error 'Collection Host must be a DNS hostname.'
shift

target=''
site_url=''
tenant=''
source=''
agent_path='/agent-events'
probe=0
check_tracker=0
agent_path_set=0
while (( $# )); do
  case "$1" in
    --expected-cname|--site-url|--tenant-id|--source-id|--agent-path)
      [[ -n ${2:-} && $2 != --* ]] || usage_error "Missing value for $1."
      case "$1" in
        --expected-cname)
          target=$(normalize_dns "$2")
          dns_name "$target" || usage_error 'Expected CNAME must be a DNS hostname.'
          ;;
        --site-url) site_url=$2 ;;
        --tenant-id) tenant=$2 ;;
        --source-id) source=$2 ;;
        --agent-path) agent_path=$2; agent_path_set=1 ;;
      esac
      shift 2
      ;;
    --probe-agent-events) probe=1; shift ;;
    --check-tracker) check_tracker=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage_error "Unknown argument: $1" ;;
  esac
done

if [[ -n $site_url ]]; then
  site_pattern='^https://([^/?#]+)([/?][^[:space:]#]*)?$'
  [[ $site_url =~ $site_pattern ]] && dns_name "${BASH_REMATCH[1]}" ||
    usage_error 'Site URL must use HTTPS and a DNS hostname, without credentials, a port, or a fragment.'
fi
if (( probe )); then
  uuid "$tenant" && uuid "$source" || usage_error 'The probe requires Tenant ID and Source ID UUIDs.'
  [[ $(normalize_dns "$tenant") != "$(normalize_dns "$source")" ]] ||
    usage_error 'Tenant ID and Source ID must be different.'
  case "$agent_path" in
    /agent-events|/agent-events/) ;;
    *) usage_error 'Agent path must be /agent-events or /agent-events/.' ;;
  esac
elif [[ -n $tenant || -n $source ]] || (( agent_path_set )); then
  usage_error 'Agent endpoint arguments require --probe-agent-events.'
fi
command -v curl >/dev/null 2>&1 || usage_error 'curl is required.'
if [[ -n $target ]] && ! command -v dig >/dev/null 2>&1; then
  usage_error 'dig is required to verify the expected CNAME.'
fi

tmp_dir=''
if [[ -n $site_url ]] || (( probe )); then
  tmp_dir=$(mktemp -d "${TMPDIR:-/tmp}/hardal-setup.XXXXXX") ||
    usage_error 'Could not create a directory for response headers.'
  trap 'rm -rf -- "$tmp_dir"' EXIT
fi

failed=0

check_dns() {
  local response status cname
  if ! command -v dig >/dev/null 2>&1; then
    skip 'dig unavailable. Check the CNAME in the DNS provider or Hardal Setup.'
    return
  fi

  if ! response=$(dig +time=3 +tries=1 +noall +comments +answer "${host}." CNAME 2>/dev/null); then
    fail "DNS query for $host did not complete."
    return
  fi
  status=$(printf '%s\n' "$response" | sed -n 's/.*status: \([A-Z]*\),.*/\1/p')
  if [[ $status != NOERROR ]]; then
    fail "DNS query for $host returned ${status:-no resolver status}."
    return
  fi
  cname=$(printf '%s\n' "$response" | awk -v owner="${host}." '
    tolower($1) == owner && toupper($4) == "CNAME" {
      sub(/\.$/, "", $5)
      print tolower($5)
      exit
    }
  ')
  if [[ -n $target ]]; then
    if [[ $cname == "$target" ]]; then
      pass "CNAME $host points to the expected target $target."
    else
      fail "CNAME $host expected $target. Observed: ${cname:-no visible CNAME}."
    fi
  elif [[ -n $cname ]]; then
    warn "Observed CNAME $host → $cname. Use --expected-cname to verify the target."
  else
    warn "No visible CNAME for $host. Check the Setup target, proxy status, and DNS flattening."
  fi
}

https_request() {
  curl --disable --silent --globoff --proto '=https' --proto-redir '=https' \
    --connect-timeout 5 --max-time 10 --output /dev/null "$@"
}

transport_error() {
  local check=$1 code=$2 detail
  case "$code" in
    6) detail='hostname resolution failed' ;;
    7) detail='connection failed' ;;
    28) detail='request timed out' ;;
    35|51|60|77) detail='TLS or certificate verification failed' ;;
    *) detail='request did not complete' ;;
  esac
  fail "$check: $detail (curl exit $code)."
}

check_host() {
  local path='/' result status content_type
  (( check_tracker )) && path='/tracker.js'
  result=$(https_request --write-out '%{http_code} %{content_type}' "https://$host$path") ||
    { transport_error "HTTPS $host$path" "$?"; return; }
  status=${result%% *}
  content_type=${result#* }
  if (( check_tracker )); then
    if [[ $status != 200 ]]; then
      fail "Tracker URL returned HTTP $status. Check the collection Host and dashboard snippet."
    elif [[ -z $content_type || $content_type == text/html* ]]; then
      fail "Tracker URL returned HTTP 200 with content type ${content_type:-unavailable}. Check the script response in the browser."
    else
      pass "Tracker URL returned HTTP 200 ($content_type). Verify execution and collection in the browser."
    fi
  else
    pass "HTTPS responded on $host (HTTP $status). Verify the selected integration separately."
  fi
}

read_headers() {
  local file=$1 pattern=$2
  awk -v pattern="$pattern" '
    /^HTTP\// { matching = "" }
    tolower($0) ~ pattern {
      sub(/\r$/, "")
      matching = matching (matching == "" ? "" : "\n") $0
    }
    END { if (matching != "") print matching }
  ' "$file"
}

check_site_csp() {
  local status headers
  status=$(https_request --location --max-redirs 5 --dump-header "$tmp_dir/site" \
    --write-out '%{http_code}' "$site_url") ||
    { transport_error 'Site CSP unavailable' "$?"; return; }
  if [[ $status != 2[0-9][0-9] ]]; then
    fail "Site CSP unavailable: final HTTP $status. Check the deployed page URL."
    return
  fi
  headers=$(read_headers "$tmp_dir/site" '^content-security-policy(-report-only)?:')
  if [[ -n $headers ]]; then
    printf '%s\n' "$headers"
    warn 'CSP headers observed. Confirm effective script and connection rules in the browser.'
  else
    pass 'No CSP response headers on the final document. Check for a CSP meta element and verify in the browser.'
  fi
}

check_agent_endpoint() {
  local status timestamp body header reason
  timestamp=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  printf -v body '{"path":"/hardal-setup-check","ip":"203.0.113.10","userAgent":"Mozilla/5.0 hardal-setup-check","eventTime":"%s","sourceId":"%s"}' \
    "$timestamp" "$source"
  status=$(https_request --dump-header "$tmp_dir/agent" --write-out '%{http_code}' \
    --header 'Content-Type: application/json' --header "tenant-id: $tenant" \
    --data-binary "$body" "https://$host$agent_path") ||
    { transport_error "Agent Events probe $agent_path" "$?"; return; }
  case "$status" in
    204)
      header=$(read_headers "$tmp_dir/agent" '^x-agent-event-rejection-reason:')
      reason=$(printf '%s\n' "$header" | awk -F: '{sub(/^[[:space:]]+/, "", $2); sub(/[[:space:]]+$/, "", $2); print $2}')
      case "$reason" in
        user-agent-mismatch) pass 'Probe reached the endpoint and was filtered as expected (204 user-agent-mismatch).' ;;
        verification-unavailable) warn 'Probe received 204 verification-unavailable. Bot verification could not complete.' ;;
        ip-mismatch) warn 'Probe received 204 ip-mismatch. Check the selected endpoint and request metadata.' ;;
        *) warn 'Probe received 204 without the expected user-agent-mismatch reason.' ;;
      esac
      ;;
    202) fail 'The endpoint accepted the synthetic probe (202). Stop probing and inspect the source.' ;;
    400) fail 'The endpoint rejected the request (400). Check the IDs and request shape in Hardal Setup.' ;;
    3[0-9][0-9]) fail "Probe was redirected (HTTP $status). Use the path generated in Setup." ;;
    *) fail "Agent Events probe returned HTTP $status." ;;
  esac
}

check_dns
check_host
if [[ -n $site_url ]]; then
  check_site_csp
fi
if (( probe )); then
  if (( failed )); then
    skip 'Agent Events probe withheld while prerequisite checks are failing.'
  else
    check_agent_endpoint
  fi
fi

exit "$failed"
