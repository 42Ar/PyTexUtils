import unittest
import random
import re

from texTable import texTable, format_with_error_simple


class Test(unittest.TestCase):

    def doTestErrorFormat(self, valBounds, errBounds, prec, e_notation, n=100):
        for i in range(n):
            val = random.uniform(*valBounds)
            err = random.uniform(*errBounds)
            roundedVal, roundedErr = format_with_error_simple(val, err, prec, e_notation).split(" +- ")
            #print(roundedVal, "+-", roundedErr, "/", val, "+-", err, "/", prec)
            valExp = int("{:.1e}".format(val).split("e")[1])
            if "e" in roundedErr:
                self.assertGreaterEqual(abs(valExp), e_notation)
                roundedErr, exp = roundedErr.split(" e")
                self.assertEqual(int(exp), valExp)
                digits_after_decimal = prec - 1
                if abs(val) > abs(err):
                    self.assertEqual(len(roundedErr[re.search(r'[^-^0^.]', roundedErr).start():]), prec)
                    roundedErr += "e" + str(exp)
                    roundedVal += "e" + str(exp)
                    self.assertEqual(len(roundedVal.replace("-", "")), len(roundedErr))
            else:
                self.assertGreater(e_notation, abs(valExp))
                if "." in roundedErr:
                    digits_after_decimal = len(roundedErr) - 2
                else:
                    digits_after_decimal = 0
            roundedVal = float(roundedVal)
            roundedErr = float(roundedErr)
            if abs(val) > abs(err):
                self.assertEqual("{:.{}e}".format(roundedErr, prec - 1), "{:.{}e}".format(err, prec - 1))
                self.assertEqual("{:.{}e}".format(roundedVal, digits_after_decimal), "{:.{}e}".format(val, digits_after_decimal))


    def testErrorFormat(self):
        random.seed(42)
        self.assertRaises(ValueError, lambda: format_with_error_simple(5, -1))
        self.assertRaises(ValueError, lambda: format_with_error_simple(5, 0))
        for i in (float("nan"), float("inf"), float("-inf")):
            self.assertRaises(ValueError, lambda: format_with_error_simple(5, i))
            self.assertRaises(ValueError, lambda: format_with_error_simple(float("-inf"), 5))
        self.doTestErrorFormat((-10, 10), (0.01, 5), 1, 3)
        self.doTestErrorFormat((-10, 10), (0.1, 5), 2, 3)
        self.doTestErrorFormat((-10, 10), (1000, 100), 2, 3)
        self.doTestErrorFormat((-10, 10), (1000, 100), 2, 0)
        self.doTestErrorFormat((-1000, 1000), (0.1, 5), 2, 3)
        self.doTestErrorFormat((-1000, 1000), (0.1, 5), 3, 0)
        self.doTestErrorFormat((0.1, 5), (1000, 1000), 3, 0)


        

if __name__ == '__main__':
    unittest.main()