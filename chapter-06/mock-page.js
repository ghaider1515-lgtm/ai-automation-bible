'use strict';
// Small in-memory test double. Does not test typography or browser policies.
class MockNode {
  constructor() { this.children = []; this.textContent = ''; }
  append(child) { this.children.push(child); }
  replaceChildren(...children) { this.children = children; this.textContent = ''; }
}
const controls = new Map();
const document = {
  createElement() { return new MockNode(); },
  getElementById(id) {
    if (!controls.has(id)) controls.set(id, new MockNode());
    return controls.get(id);
  }
};
