static volatile unsigned input;
static volatile unsigned error_code;

__attribute__((noinline, cold))
static unsigned handle_error(unsigned value) {
  error_code = value;
  return error_code + 7;
}

__attribute__((noinline))
unsigned foo(unsigned value) {
  if (__builtin_expect(value == 0, 0)) {
    unsigned result = handle_error(value);
    error_code ^= result;
    return result;
  }
  return value * 3 + 1;
}

int main(int argc, char **argv) {
  (void)argv;
  unsigned sum = 0;
  input = argc > 1 ? 0U : 1U;
  for (unsigned i = 0; i < 10000; ++i)
    sum += foo(input);
  return sum == 0;
}
