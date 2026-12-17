
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {

    double originalPrice;
    double refundPercentage;
    double fees;
    double refundAmount;
    double remainingCost;

    // Checking the number of arguments
    if (argc != 4) {
        printf("Usage: ./refund <original_price> <refund_percentage> <fees>\n");
        return 1;
    }

    // Converting arguments into numbers
    char *end;

    originalPrice = strtod(argv[1], &end);
    if (end == argv[1] || *end != '\0') {
        printf("Error: Invalid original price.\n");
        return 1;
    }

    refundPercentage = strtod(argv[2], &end);
    if (end == argv[2] || *end != '\0') {
        printf("Error: Invalid refund percentage.\n");
        return 1;
    }

    fees = strtod(argv[3], &end);
    if (end == argv[3] || *end != '\0') {
        printf("Error: Invalid fees.\n");
        return 1;
    }

    // Validating values
    if (originalPrice < 0 || refundPercentage < 0 ||
        refundPercentage > 100 || fees < 0) {
        printf("Error: Values can't be negative.\n");
        return 1;
    }

    // Calculating refund
    refundAmount = originalPrice * refundPercentage / 100;

    // Subtracting fees
    refundAmount = refundAmount - fees;

    if (refundAmount < 0) {
        refundAmount = 0;
    }

    // Calculating remaining cost
    remainingCost = originalPrice - refundAmount;

    // Displaying results
    printf("REFUND SUMMARY:\n");
    printf("Original Price: %.2f EUR\n", originalPrice);
    printf("Refund Percentage: %.2f%%\n", refundPercentage);
    printf("Fees: %.2f EUR\n", fees);
    printf("Refund Amount: %.2f EUR\n", refundAmount);
    printf("Remaining Cost: %.2f EUR\n", remainingCost);

    return 0;
}
