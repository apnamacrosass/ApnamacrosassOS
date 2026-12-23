// A small calculator: + - * / % ( ) with normal precedence. It never runs the text as code.
export function calc(text) {
  const tokens = text.replaceAll("×", "*").replaceAll("÷", "/").replaceAll("−", "-").match(/\d+\.?\d*|\.\d+|[^\s]/g) ?? [];
  let at = 0;
  const bad = () => { throw new Error("invalid"); };
  function atom() {
    const token = tokens[at++];
    let value;
    if (token === "-") return -atom();
    if (token === "(") { value = sum(); if (tokens[at++] !== ")") bad(); }
    else value = /^[\d.]+$/.test(token ?? "") ? Number(token) : bad();
    while (tokens[at] === "%") { at++; value /= 100; }
    return value;
  }
  function product() {
    let value = atom();
    while (tokens[at] === "*" || tokens[at] === "/") value = tokens[at++] === "*" ? value * atom() : value / atom();
    return value;
  }
  function sum() {
    let value = product();
    while (tokens[at] === "+" || tokens[at] === "-") value = tokens[at++] === "+" ? value + product() : value - product();
    return value;
  }
  const value = sum();
  if (at !== tokens.length || !Number.isFinite(value)) bad();
  return String(Number(value.toPrecision(12)));
}
