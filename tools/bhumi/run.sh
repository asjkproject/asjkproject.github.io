#!/bin/bash
# Bhumi Nazar: roz ka data. GitHub Actions ise chalata hai.
set -e
T=$(mktemp -d); H=egazette.gov.in; SYS=/etc/ssl/certs/ca-certificates.crt
# Site apna poora certificate nahi bhejti. Beech ke certificate khud laate hain aur asli root tak jaanchte hain.
openssl s_client -connect $H:443 -servername $H </dev/null 2>/dev/null | openssl x509 -out $T/0.pem
: > $T/mid.pem; ok=""
for n in 0 1 2 3; do
  if openssl verify -CAfile $SYS -untrusted $T/mid.pem $T/0.pem >/dev/null 2>&1; then ok=1; break; fi
  U=$(openssl x509 -in $T/$n.pem -noout -text | grep -o 'CA Issuers - URI:.*' | head -1 | cut -d: -f2-)
  [ -n "$U" ] || break
  m=$((n+1)); curl -sSfL "$U" -o $T/c
  openssl x509 -inform der -in $T/c -out $T/$m.pem 2>/dev/null || openssl x509 -in $T/c -out $T/$m.pem 2>/dev/null || openssl pkcs7 -inform der -in $T/c -print_certs | openssl x509 -out $T/$m.pem
  cat $T/$m.pem >> $T/mid.pem
done
if [ -z "$ok" ] && ! openssl verify -CAfile $SYS -untrusted $T/mid.pem $T/0.pem; then echo "Certificate sahi nahi mila, ruk gaya"; exit 1; fi
echo "Certificate theek hai"
cat $SYS $T/mid.pem > $T/ca.pem; export SSL_CERT_FILE=$T/ca.pem
if [ -f tools/bhumi/seed.tgz ]; then tar xzf tools/bhumi/seed.tgz; git rm -q tools/bhumi/seed.tgz; fi
PYTHONDONTWRITEBYTECODE=1 python3 tools/bhumi/update.py khasraalert/data
git config user.name "bhumi-nazar-bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add khasraalert bhuminazar
if git diff --cached --quiet; then echo "Kuch naya nahi"; exit 0; fi
git commit -qm "Bhumi Nazar data $(TZ=Asia/Kolkata date +%F)"
git pull -q --rebase; git push -q
gh api -X POST "repos/$GITHUB_REPOSITORY/pages/builds" || true
