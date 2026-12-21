import http from "k6/http";
import { check } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://localhost:8080";

// Requests start at a fixed rate even when the server slows down, so delays
// show up in the results instead of quietly lowering the load.
export const options = {
  scenarios: {
    smoke: {
      executor: "constant-arrival-rate",
      rate: 10,
      timeUnit: "1s",
      duration: "30s",
      preAllocatedVUs: 10,
      maxVUs: 50,
    },
  },
  thresholds: {
    checks: ["rate==1"],
    http_req_failed: ["rate==0"],
    http_req_duration: ["p(95)<200"],
    dropped_iterations: ["count==0"],
  },
};

export default function () {
  for (const path of ["/health", "/ready"]) {
    const response = http.get(`${BASE_URL}${path}`);
    check(response, { [`${path} returns 200`]: (r) => r.status === 200 });
  }
}
