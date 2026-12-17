
#!/bin/sh

IMAGE="${1:-refund:1.1}"

FAILED=0

check() {
  out=$(docker run --rm "$IMAGE" $1 2>/dev/null)

  if [ "$out" = "$2" ]; then
    echo "PASS: $1"
  else
    echo "FAIL: $1"
    echo "Got: $out"
    echo "Expected: $2"
    FAILED=1
  fi
}

check_fails() {
  if docker run --rm "$IMAGE" $1 >/dev/null 2>&1; then
    echo "FAIL: '$1' should have failed"
    FAILED=1
  else
    echo "PASS: '$1' rejected"
  fi
}

# Checking refund calculations.

check "200 50 10" "REFUND SUMMARY:
Original Price: 200.00 EUR
Refund Percentage: 50.00%
Fees: 10.00 EUR
Refund Amount: 90.00 EUR
Remaining Cost: 110.00 EUR"

check "100 100 0" "REFUND SUMMARY:
Original Price: 100.00 EUR
Refund Percentage: 100.00%
Fees: 0.00 EUR
Refund Amount: 100.00 EUR
Remaining Cost: 0.00 EUR"

check "100 0 0" "REFUND SUMMARY:
Original Price: 100.00 EUR
Refund Percentage: 0.00%
Fees: 0.00 EUR
Refund Amount: 0.00 EUR
Remaining Cost: 100.00 EUR"

check "100 20 50" "REFUND SUMMARY:
Original Price: 100.00 EUR
Refund Percentage: 20.00%
Fees: 50.00 EUR
Refund Amount: 0.00 EUR
Remaining Cost: 100.00 EUR"

# Test 1: The original price is not a valid number.
check_fails "abc 50 10"

# Test 2: The refund percentage is not a valid number.
check_fails "200 abc 10"

# Test 3: The fees are not a valid number.
check_fails "200 50 abc"

# Test 4: The original price cannot be negative.
check_fails "-100 50 10"

# Test 5: The refund percentage cannot be negative.
check_fails "200 -50 10"

# Test 6: The fees cannot be negative.
check_fails "200 50 -10"

# Test 7: The refund percentage cannot be greater than 100%.
check_fails "200 150 10"

if [ "$FAILED" -eq 0 ]; then
  echo "All tests passed"
else
  echo "Some tests failed"
fi

exit $FAILED
