#!/usr/bin/env bash
set -euo pipefail
stage=$1
peer=controller
[[ "$ROLE" != controller ]] || peer=target
state="$RUNNER_TEMP/session-state"
mkdir -p "$state"
cd "$state"
retrieve() {
  local name=$1
  local i
  for i in $(seq 1 90); do
    if gh run download "$GITHUB_RUN_ID" --repo "$GITHUB_REPOSITORY" --name "$name" --dir "$state/$name" >/dev/null 2>&1; then return; fi
    sleep 2
  done
  return 1
}
opts=(-pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256)
case "$stage" in
 key)
    openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out receiver.pem 2>/dev/null
    openssl pkey -in receiver.pem -pubout -out public.pem ;;
 seal)
    retrieve "pub-$peer"
    openssl pkeyutl -encrypt -inkey "pub-$peer/public.pem" -pubin "${opts[@]}" -in own.json -out device.sealed ;;
 open)
    retrieve "sealed-$peer"
    openssl pkeyutl -decrypt -inkey receiver.pem "${opts[@]}" -in "sealed-$peer/device.sealed" -out peer.json ;;
 *) exit 2 ;;
esac
