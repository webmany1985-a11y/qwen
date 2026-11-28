#!/usr/bin/env bash
# Generate a persistent Android signing key and store it directly in this GitHub
# repository's Actions secrets. Run only inside a GitHub Codespace for this repo.
set -euo pipefail

command -v gh >/dev/null || { echo "GitHub CLI (gh) is required." >&2; exit 1; }
command -v keytool >/dev/null || {
  echo "Installing Java 17 keytool..."
  sudo apt-get update -qq
  sudo apt-get install -y -qq openjdk-17-jdk-headless
}
gh auth status >/dev/null
repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
[[ "$repo" == "webmany1985-a11y/qwen" ]] || {
  echo "Wrong repository: $repo" >&2
  exit 1
}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
keystore="$tmp/dsh-go-release.p12"
password=$(openssl rand -hex 32)
keytool -genkeypair -noprompt \
  -keystore "$keystore" -storetype PKCS12 \
  -storepass "$password" -keypass "$password" \
  -alias dsh-go-release -keyalg RSA -keysize 3072 -validity 10000 \
  -dname "CN=DSH Go Release, OU=Android, O=DSH Go, C=NL" >/dev/null

base64 -w0 "$keystore" | gh secret set DSH_RELEASE_KEYSTORE_BASE64 --repo "$repo"
printf '%s' "$password" | gh secret set DSH_RELEASE_KEYSTORE_PASSWORD --repo "$repo"
printf '%s' "dsh-go-release" | gh secret set DSH_RELEASE_KEY_ALIAS --repo "$repo"
printf '%s' "$password" | gh secret set DSH_RELEASE_KEY_PASSWORD --repo "$repo"

echo "Signing key created and saved as four repository Actions secrets."
echo "The private keystore was not committed and was removed from this Codespace."
