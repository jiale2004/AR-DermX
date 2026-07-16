import assert from "node:assert/strict";
import test from "node:test";

globalThis.window = {
  location: { protocol: "http:", hostname: "localhost" },
};
globalThis.localStorage = {
  getItem: () => null,
  setItem: () => {},
  removeItem: () => {},
};

const { api } = await import("../src/lib/api.js");

function successfulResponse() {
  return {
    ok: true,
    status: 200,
    text: async () => "{}",
  };
}

test("home demo scan never sends an authorization header", async () => {
  const requests = [];
  globalThis.fetch = async (url, options) => {
    requests.push({ url, options });
    return successfulResponse();
  };

  await api.verifyDemoScan(new Blob(["sample"], { type: "image/png" }));

  assert.equal(requests.length, 1);
  assert.equal(requests[0].url, "http://localhost:8000/api/v1/scans/verify");
  assert.equal(requests[0].options.method, "POST");
  assert.equal("Authorization" in requests[0].options.headers, false);
  assert.ok(requests[0].options.body instanceof FormData);
});

test("authenticated user uploads still send their bearer token", async () => {
  const requests = [];
  globalThis.fetch = async (url, options) => {
    requests.push({ url, options });
    return successfulResponse();
  };

  await api.verifyScan(
    "signed-in-token",
    new Blob(["user upload"], { type: "image/png" }),
  );

  assert.equal(requests.length, 1);
  assert.equal(requests[0].options.headers.Authorization, "Bearer signed-in-token");
});
