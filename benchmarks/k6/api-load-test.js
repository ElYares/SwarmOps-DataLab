import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: Number(__ENV.VUS || 10),
  duration: __ENV.DURATION || "30s",
  thresholds: {
    http_req_failed: ["rate<0.05"],
    http_req_duration: ["p(95)<500"],
  },
};

const targetUrl = __ENV.TARGET_URL || "http://localhost:8080/health";

export default function () {
  const response = http.get(targetUrl);

  check(response, {
    "status is 200": (r) => r.status === 200,
  });

  sleep(1);
}
