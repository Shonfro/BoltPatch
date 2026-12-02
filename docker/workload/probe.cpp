struct Probe {
  int value;
  Probe() : value(7) {}
};
Probe global_probe;
template<class... T> int first(T... xs) { return xs...[0]; }
int get() { return first(13, 42); }
