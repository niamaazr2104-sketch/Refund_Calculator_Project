#!/bin/sh

URL="http://localhost:8000"

FAILED=0

check() {
  reply=$(curl -s "$URL$2")

  if echo "$reply" | grep -qF -- "$3"; then
    echo "PASS: $1"
  else
    echo "FAIL: $1 -> got '$reply', expected it to contain '$3'"
    FAILED=1
  fi
}

# A "smoke test": the quickest check that the website is alive at all.
check "home page loads"       "/"            "Refund Calculator"

# Normal cases: the calculation must be right.
check "(200 * 50 / 100) - 10"  "/calculate?originalPrice=200&refundPercentage=50&fees=10"  "(200 * 50 / 100) - 10 = 90"


# Edge cases: valid inputs that should work correctly.
check "100% refund" "/refund?price=100&percentage=100&fees=0" "Refund Amount: 100.00 EUR"

check "0% refund" "/refund?price=200&percentage=0&fees=10" "Refund Amount: 0.00 EUR"

check "refund with fees" "/refund?price=200&percentage=50&fees=10" "Refund Amount: 90.00 EUR"

# Error cases: invalid inputs must be rejected.
# Percentage can not exceed 100%.
# Values can not be negative
check "text price is rejected" "/refund?price=abc&percentage=50&fees=10" "\"ok\": false"
check "negative price is rejected" "/refund?price=-100&percentage=50&fees=10" "\"ok\": false"
check "percentage above 100 is rejected" "/refund?price=200&percentage=150&fees=10" "\"ok\": false"
check "negative fees are rejected" "/refund?price=200&percentage=50&fees=-10" "\"ok\": false"


if [ "$FAILED" -eq 0 ]; then
  echo "All website tests passed"
else
  echo "Some website tests failed"
fi

exit $FAILED