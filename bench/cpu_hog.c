// SPDX-License-Identifier: GPL-2.0
// Consume one CPU continuously without producing output.
#include <stdint.h>

int main(void)
{
    volatile uint64_t value = 0;

    for (;;)
        value++;
}
